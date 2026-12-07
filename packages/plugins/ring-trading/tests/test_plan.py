"""Offline planner boundaries. The separate test-fork target executes real deployed code."""
import argparse
import json
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest
from unittest.mock import patch

script = Path(__file__).resolve().parents[1] / "skills/fewtoken-wrap/scripts/plan.py"
spec = spec_from_file_location("fewtoken_plan", script)
planner = module_from_spec(spec)
spec.loader.exec_module(planner)
ORIGIN, WRAPPER, SENDER = [f"0x{x:040x}" for x in (1, 2, 3)]
FACTORY = planner.CHAINS[4326][0].lower()


class PlannerTests(unittest.TestCase):
    def test_precision(self):
        for value in ["0", "-2", "0.0000001", "1e6", "01", "NaN", str(2**256)]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                planner.raw_amount(value, 6)
        self.assertEqual(planner.raw_amount("1.000001", 6), 1000001)
        self.assertEqual(planner.display(1000001, 18), "0.000000000001000001")
        self.assertEqual(planner.display(10, 0), "10")

    def test_invalid_addresses(self):
        for value in ["0x0", "0x" + "0" * 40, "NATIVE", "0x6AE74eC9D067C734060FC5edB66fC6D48682970e"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                planner.address(value)

    def setUp(self):
        # Exercise the planner without the Foundry executable. Real ABI encoding
        # and deployed bytecode are covered by the installed-skill fork target.
        self.encoder = self.enter_patch(planner, "cast")
        def encode(command, *args):
            if command == "to-check-sum-address":
                self.assertEqual(args[0].lower(), FACTORY)
                return planner.CHAINS[4326][0]
            self.assertEqual(command, "calldata")
            signature, *params = args
            selectors = {"approve(address,uint256)": "095ea7b3", "wrap(uint256)": "ea598cb0"}
            words = [int(p, 16) if isinstance(p, str) else p for p in params]
            return "0x" + selectors[signature] + "".join(f"{word:064x}" for word in words)
        self.encoder.side_effect = encode
        patcher = patch.object(planner, "Snapshot", autospec=True)
        self.rpc = patcher.start().return_value
        self.addCleanup(patcher.stop)
        self.rpc.block = {"number": "0x123", "hash": "test-block"}
        self.rpc.addr.side_effect = lambda to, sig, *args: {
            "getWrappedToken(address)": WRAPPER, "token()": ORIGIN, "factory()": FACTORY}[sig]
        self.rpc.uint.side_effect = lambda to, sig, *args: {
            "decimals()": 6 if to == ORIGIN else 18, "balanceOf(address)": 1000000,
            "allowance(address,address)": 2}[sig]
        self.rpc.rpc.return_value = self.rpc.block
        self.rpc.call.return_value = f"0x{1:064x}"

    def enter_patch(self, obj, name):
        patcher = patch.object(obj, name, autospec=True)
        self.addCleanup(patcher.stop)
        return patcher.start()

    def test_cast_rpc_transport(self):
        snapshot = RealSnapshot.__new__(RealSnapshot)
        snapshot.url = "http://127.0.0.1:8545"
        params = ["0x123", False]
        self.encoder.side_effect = None
        self.encoder.return_value = '{"number":"0x123"}'
        self.assertEqual(snapshot.rpc("eth_getBlockByNumber", params), {"number": "0x123"})
        self.encoder.assert_called_once_with(
            "rpc", "--rpc-url", snapshot.url, "--raw", "eth_getBlockByNumber", json.dumps(params))
        for result in ["null", "invalid JSON"]:
            self.encoder.return_value = result
            with self.assertRaises(planner.PlanError):
                snapshot.rpc("eth_getBlockByNumber", params)

    def plan(self, direction="wrap", **values):
        settings = dict(chain=4326, direction=direction, sender=SENDER, amount="1", recipient=None,
                        token=ORIGIN if direction == "wrap" else WRAPPER)
        return planner.plan(argparse.Namespace(**{**settings, **values}))

    def test_nonzero_insufficient_allowance(self):
        result = self.plan()
        self.assertEqual(result["nominalOutput"], "0.000000000001")
        self.assertEqual(result["status"], "approval-required")
        reset, approve, wrap = result["transactions"]
        self.assertEqual([reset["to"], approve["to"], wrap["to"]], [ORIGIN, ORIGIN, WRAPPER])
        approval = "0x095ea7b3" + f"{2:064x}"
        self.assertEqual(reset["data"], approval + "0" * 64)
        self.assertEqual(approve["data"], approval + f"{1000000:064x}")
        self.assertEqual(wrap["data"], "0xea598cb0" + f"{1000000:064x}")

    def test_approval_refused(self):
        self.rpc.call.return_value = f"0x{0:064x}"
        with self.assertRaisesRegex(ValueError, "rejected approval"):
            self.plan()

    def test_unsupported_chain(self):
        with self.assertRaises(KeyError):
            self.plan(chain=100)

    def test_counterfeit_wrapper(self):
        with self.assertRaisesRegex(ValueError, "registered wrapper"):
            self.plan("unwrap", token=SENDER)

    def test_insufficient_backing(self):
        self.rpc.uint.side_effect = lambda to, sig, *args: 0 if to == ORIGIN else (18 if sig == "decimals()" else 100)
        with self.assertRaisesRegex(ValueError, "underlying held"):
            self.plan("unwrap", amount="0." + "0" * 17 + "1")

    def test_rpc_chain_mismatch(self):
        # Exercise Snapshot itself before any factory read.
        with patch.object(RealSnapshot, "rpc", return_value="0x1"):
            with self.assertRaisesRegex(ValueError, "chain ID"):
                RealSnapshot("http://localhost", 4326)

    def test_reorg(self):
        self.rpc.rpc.return_value = {"hash": "another-block"}
        with self.assertRaisesRegex(ValueError, "Block changed"):
            self.plan()


RealSnapshot = planner.Snapshot
if __name__ == "__main__":
    unittest.main(verbosity=2)
