"""Build unsigned FewToken calls from one verified block. Requires Foundry cast."""

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.request

# Ring docs c1d9dbf, contracts/v2/deployments.md. Never take a factory from input.
CHAINS = {
    1: ("0x7D86394139bf1122E82FDF45Bb4e3b038A4464DD", "https://ethereum-rpc.publicnode.com"),
    56: ("0xEeE400Eabfba8F60f4e6B351D8577394BeB972CD", "https://bsc-rpc.publicnode.com"),
    999: ("0x6B65ed7315274eB9EF06A48132EB04D808700b86", "https://rpc.hyperliquid.xyz/evm"),
    4326: ("0x6AE74eC9D067C734060FC5edB66fC6D48682970E", "https://mainnet.megaeth.com/rpc"),
}
MAX_UINT = 2**256 - 1


class PlanError(ValueError):
    """A validation message safe to show to the caller."""


def cast(*args):
    result = subprocess.run(["cast", *map(str, args)], capture_output=True, text=True,
                            check=True, timeout=10)
    return result.stdout.strip()


def address(value):
    if not re.fullmatch(r"0x[0-9a-fA-F]{40}", value) or int(value, 16) == 0:
        raise PlanError("Expected a nonzero ERC-20 or account address")
    digits = value[2:]
    if digits != digits.lower() and digits != digits.upper() and cast("to-check-sum-address", value) != value:
        raise PlanError("Invalid mixed-case address checksum")
    return value.lower()


def raw_amount(value, decimals):
    if len(value) > 340 or not re.fullmatch(r"(0|[1-9][0-9]*)(\.[0-9]+)?", value):
        raise PlanError("Use a positive decimal string without exponent notation")
    whole, _, fraction = value.partition(".")
    if len(fraction) > decimals:
        raise PlanError("Amount exceeds input token precision")
    units = int(whole + fraction.ljust(decimals, "0"))
    if not 0 < units <= MAX_UINT:
        raise PlanError("Amount outside positive uint256 range")
    return units


def display(units, decimals):
    digits = str(units).zfill(decimals + 1)
    if not decimals:
        return digits
    return (digits[:-decimals] + "." + digits[-decimals:]).rstrip("0").rstrip(".")


class Snapshot:
    def __init__(self, url, chain):
        self.url = url
        if int(self.rpc("eth_chainId", []), 16) != chain:
            raise PlanError("RPC chain ID mismatch")
        self.block = self.rpc("eth_getBlockByNumber", ["latest", False])

    def rpc(self, method, params):
        request = urllib.request.Request(self.url, headers={"Content-Type": "application/json"},
                                         data=json.dumps({"jsonrpc": "2.0", "id": 1, "method": method,
                                                          "params": params}).encode())
        with urllib.request.urlopen(request, timeout=20) as response:
            payload = json.load(response)
        if "result" not in payload or payload["result"] is None:
            raise PlanError(f"{method} failed or reverted")
        return payload["result"]

    def require_code(self, target):
        code = self.rpc("eth_getCode", [target, self.block["number"]])
        if not re.fullmatch(r"0x(?:[0-9A-Fa-f]{2})+", code):
            raise PlanError("Contract code missing")

    def call(self, target, signature, *args, sender=None):
        tx = {"to": target, "data": cast("calldata", signature, *args)}
        if sender:
            tx["from"] = sender
        return self.rpc("eth_call", [tx, self.block["number"]])

    def uint(self, target, signature, *args):
        result = self.call(target, signature, *args)
        if not re.fullmatch(r"0x[0-9a-fA-F]{64}", result):
            raise PlanError("Invalid ABI result for " + signature)
        return int(result, 16)

    def addr(self, target, signature, *args):
        value = self.uint(target, signature, *args)
        if not 0 < value < 2**160:
            raise PlanError("Missing or invalid registered token")
        return f"0x{value:040x}"


def plan(args):
    factory, public_rpc = CHAINS[args.chain]
    factory = address(factory)
    token = address(args.token)
    sender = address(args.sender)
    recipient = address(args.recipient or sender)
    rpc = Snapshot(os.environ.get("FEWTOKEN_RPC_URL", public_rpc), args.chain)
    rpc.require_code(factory)
    rpc.require_code(token)
    wrap = args.direction == "wrap"
    origin = token if wrap else rpc.addr(token, "token()")
    wrapper = rpc.addr(factory, "getWrappedToken(address)", origin)
    if not wrap and token != wrapper:
        raise PlanError("Input is not the factory-registered wrapper")
    for target in {origin, wrapper} - {token}:
        rpc.require_code(target)
    if rpc.addr(wrapper, "token()") != origin or rpc.addr(wrapper, "factory()") != factory:
        raise PlanError("Wrapper reports a different underlying or factory")
    if recipient in (wrapper, origin, factory):
        raise PlanError("Choose a recipient distinct from the token contracts and factory")

    output = wrapper if wrap else origin
    decimals = rpc.uint(token, "decimals()")
    out_decimals = rpc.uint(output, "decimals()")
    if max(decimals, out_decimals) > 255:
        raise PlanError("Invalid ERC-20 decimals")
    units = raw_amount(args.amount, decimals)
    if rpc.uint(token, "balanceOf(address)", sender) < units:
        raise PlanError("Insufficient sender balance")
    if not wrap and rpc.uint(origin, "balanceOf(address)", wrapper) < units:
        raise PlanError("Insufficient underlying held by wrapper")

    transactions = []

    def add(target, signature, *params):
        transactions.append({"chainId": args.chain, "from": sender, "to": target, "value": "0x0",
                             "data": cast("calldata", signature, *params)})

    allowance = rpc.uint(origin, "allowance(address,address)", sender, wrapper) if wrap else None
    needs_approval = wrap and allowance < units
    if needs_approval:
        if units == MAX_UINT:
            raise PlanError("Exact amount would grant unlimited approval")
        # Some ERC-20s require clearing an existing allowance. Check the first
        # approval independently and re-plan after its receipt.
        first = rpc.call(origin, "approve(address,uint256)", wrapper, 0 if allowance else units, sender=sender)
        if first not in ("0x", f"0x{1:064x}"):
            raise PlanError("Underlying token rejected approval")
        if allowance:
            add(origin, "approve(address,uint256)", wrapper, 0)
        add(origin, "approve(address,uint256)", wrapper, units)
    if sender == recipient:
        add(wrapper, args.direction + "(uint256)", units)
    else:
        add(wrapper, args.direction + "To(uint256,address)", units, recipient)
    if not needs_approval:
        result = rpc.rpc("eth_call", [{"from": sender, "to": wrapper, "data": transactions[-1]["data"]},
                                      rpc.block["number"]])
        if result.lower() != f"0x{units:064x}":
            raise PlanError("Wrapper simulation returned unexpected raw amount")
    if rpc.rpc("eth_getBlockByNumber", [rpc.block["number"], False])["hash"] != rpc.block["hash"]:
        raise PlanError("Block changed during planning")
    return {"status": "approval-required" if needs_approval else "simulated",
            "direction": args.direction, "blockNumber": int(rpc.block["number"], 16),
            "blockHash": rpc.block["hash"], "factory": factory, "origin": origin, "wrapper": wrapper,
            "sender": sender, "recipient": recipient, "amountRaw": str(units),
            "inputDecimals": decimals, "outputDecimals": out_decimals,
            "nominalOutput": display(units, out_decimals),
            "originAllowanceToWrapper": str(allowance) if wrap else None, "transactions": transactions}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("direction", choices=["wrap", "unwrap"])
    parser.add_argument("--chain", type=int, required=True, choices=CHAINS)
    for name in ["token", "amount", "sender", "recipient"]:
        parser.add_argument("--" + name, required=name != "recipient")
    args = parser.parse_args()
    try:
        print(json.dumps(plan(args)))
    except (ValueError, OSError, KeyError, TypeError, subprocess.SubprocessError) as error:
        # RPC URLs may contain credentials. Keep transport and subprocess failures opaque.
        reason = str(error) if isinstance(error, PlanError) else "RPC or local ABI encoding unavailable"
        print(json.dumps({"error": reason}), file=sys.stderr)
        sys.exit(1)
