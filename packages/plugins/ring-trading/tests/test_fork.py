"""Exercise the installed skill on a disposable Anvil fork of MegaETH block 33403851."""

import json
import os
from pathlib import Path
import re
import subprocess
import sys
import threading
import time
import unittest
import urllib.request

ROOT = Path(__file__).resolve().parents[4]
ORIGIN = "0x4200000000000000000000000000000000000006"
WRAPPER = "0x65c46c31e340d6c546309733cf50ef4d150094c4"
FACTORY = "0x6ae74ec9d067c734060fc5edb66fc6d48682970e"
ALICE = "0x100000000000000000000000000000000000a001"
BOB = "0x100000000000000000000000000000000000b002"
UNITS = 10**15


def calldata(signature, *args):
    return subprocess.check_output(["cast", "calldata", signature, *map(str, args)], text=True).strip()


class ForkTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        plugin = ROOT / next(p["source"] for p in marketplace["plugins"] if p["name"] == "ring-trading")
        manifest = json.loads((plugin / ".claude-plugin/plugin.json").read_text())
        skill = plugin / next(s for s in manifest["skills"] if s.endswith("/fewtoken-wrap"))
        assert "scripts/plan.py" in (skill / "SKILL.md").read_text()
        cls.script = skill / "scripts/plan.py"
        process = subprocess.Popen(
            ["anvil", "--fork-url", "https://mainnet.megaeth.com/rpc", "--fork-block-number", "33403851",
             "--accounts", "0", "--auto-impersonate", "--host", "127.0.0.1", "--port", "0"],
            stdout=subprocess.PIPE, text=True,
        )
        def drain():
            for _ in process.stdout:
                pass

        def stop():
            process.terminate()
            process.wait(timeout=10)
            process.stdout.close()
        cls.addClassCleanup(stop)
        for line in process.stdout:
            match = re.search(r"Listening on (127\.0\.0\.1:\d+)", line)
            if match:
                cls.url = "http://" + match[1]
                threading.Thread(target=drain, daemon=True).start()
                break
        else:
            raise RuntimeError("Isolated fork failed to start")
        block = cls.rpc("eth_getBlockByNumber", [hex(33403851), False])
        assert block["hash"] == "0x098a2e4e3b95e55430f71547256990d67ddda6661112bbf2257a974d1c1e5ba8"
        for account in (ALICE, BOB):
            cls.rpc("anvil_setBalance", [account, hex(10**19)])
        cls.send({"from": ALICE, "to": ORIGIN, "data": calldata("deposit()"), "value": hex(3 * UNITS)})

    @classmethod
    def rpc(cls, method, params):
        request = urllib.request.Request(cls.url, headers={"Content-Type": "application/json"},
            data=json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode())
        with urllib.request.urlopen(request, timeout=45) as response:
            result = json.load(response)
        if "error" in result:
            raise RuntimeError(result["error"])
        return result["result"]

    @classmethod
    def send(cls, tx):
        txid = cls.rpc("eth_sendTransaction", [{**tx, "gas": "0x1e8480"}])
        for _ in range(200):
            receipt = cls.rpc("eth_getTransactionReceipt", [txid])
            if receipt:
                break
            time.sleep(0.1)
        else:
            raise TimeoutError("Local transaction was not mined")
        assert receipt["status"] == "0x1", receipt

    def balance(self, to, signature, *args):
        return int(self.rpc("eth_call", [{"to": to, "data": calldata(signature, *args)}, "latest"]), 16)

    def state(self, holder):
        return (self.balance(ORIGIN, "balanceOf(address)", ALICE),
                self.balance(ORIGIN, "balanceOf(address)", WRAPPER),
                self.balance(WRAPPER, "balanceOf(address)", holder),
                self.balance(WRAPPER, "totalSupply()"),
                self.balance(ORIGIN, "allowance(address,address)", ALICE, WRAPPER))

    def plan(self, direction, token, sender, recipient=None, amount="0.001", error=None):
        args = [sys.executable, str(self.script), direction, "--chain", "4326", "--token", token,
                "--amount", amount, "--sender", sender]
        if recipient:
            args.extend(["--recipient", recipient])
        p = subprocess.run(args, env={**os.environ, "FEWTOKEN_RPC_URL": self.url},
                           capture_output=True, text=True, timeout=60)
        if error:
            self.assertNotEqual(p.returncode, 0)
            self.assertEqual(p.stdout, "")
            self.assertIn(error, p.stderr)
            return
        self.assertEqual(p.returncode, 0, p.stderr)
        result = json.loads(p.stdout)
        self.assertEqual([result["factory"], result["origin"], result["wrapper"]], [FACTORY, ORIGIN, WRAPPER])
        self.assertEqual(result["amountRaw"], str(UNITS))
        self.assertEqual(result["recipient"], recipient or sender)
        return result

    def test_round_trips(self):
        for holder in (BOB, ALICE):
            recipient = None if holder == ALICE else holder
            start = self.state(holder)
            plan = self.plan("wrap", ORIGIN, ALICE, recipient)
            self.assertEqual(plan["status"], "approval-required")
            approval, wrap = plan["transactions"]
            def expected(sender, to, data):
                return {"chainId": 4326, "from": sender, "to": to, "data": data, "value": "0x0"}
            self.assertEqual(approval, expected(ALICE, ORIGIN, calldata("approve(address,uint256)", WRAPPER, UNITS)))
            signature = "wrapTo(uint256,address)" if recipient else "wrap(uint256)"
            self.assertEqual(wrap, expected(ALICE, WRAPPER, calldata(signature, UNITS, *([holder] if recipient else []))))
            with self.assertRaisesRegex(RuntimeError, "revert"):
                self.rpc("eth_call", [wrap, "latest"])
            self.assertEqual(self.state(holder), start)
            self.send(approval)
            self.assertEqual(self.state(holder)[4], UNITS)
            ready = self.plan("wrap", ORIGIN, ALICE, recipient)
            self.assertEqual(ready["status"], "simulated")
            self.assertEqual(ready["transactions"], [wrap])
            self.send(wrap)
            wrapped = self.state(holder)
            self.assertEqual(wrapped, (start[0]-UNITS, start[1]+UNITS, start[2]+UNITS, start[3]+UNITS, 0))
            unwrap = self.plan("unwrap", WRAPPER, holder, ALICE if recipient else None)
            self.assertEqual(unwrap["status"], "simulated")
            signature = "unwrapTo(uint256,address)" if recipient else "unwrap(uint256)"
            self.assertEqual(unwrap["transactions"], [expected(holder, WRAPPER, calldata(signature, UNITS, *([ALICE] if recipient else [])))])
            self.send(unwrap["transactions"][0])
            self.assertEqual(self.state(holder), start)
            print("sender destination:", holder, "initial", start, "wrapped", wrapped, "redeemed", self.state(holder))

    def test_rejections(self):
        before = self.state(BOB)
        with self.assertRaisesRegex(RuntimeError, "revert"):
            tx = {"from": BOB, "to": WRAPPER, "data": calldata("unwrap(uint256)", UNITS)}
            self.rpc("eth_call", [tx, "latest"])
        self.assertEqual(self.state(BOB), before)
        self.plan("wrap", ORIGIN, BOB, error="Insufficient sender balance")
        self.plan("unwrap", WRAPPER, BOB, error="Insufficient sender balance")
        self.plan("wrap", ORIGIN, ALICE, amount="0.0000000000000000001", error="precision")
        self.plan("wrap", FACTORY, ALICE, error="registered token")


if __name__ == "__main__":
    unittest.main(verbosity=2)
