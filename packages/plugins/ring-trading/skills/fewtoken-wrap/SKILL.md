---
name: fewtoken-wrap
description: Plan an unsigned ERC-20 wrap into a Ring FewToken or redeem a Ring FewToken into its underlying. Use only for explicit Ring wrapping, FewToken wrapping or FewToken redemption requests.
license: MIT
metadata:
  author: ring
---

# Wrap or redeem a FewToken

Ask for the chain ID, operation, input token contract, human-readable amount and sender. The recipient defaults to the sender. For a wrap, the input is the underlying ERC-20. For an unwrap, it is the FewToken. An explicit recipient receives the output. Ordinary swaps, liquidity requests and native ETH/WETH conversions use their existing skills.

Run the bundled planner with Python 3 and Foundry `cast`. Resolve the script relative to this SKILL.md. Pass each validated value as its own argument. Use a trusted RPC for the requested chain. The default public endpoints cover Ethereum (1), BNB Chain (56), HyperEVM (999) and MegaETH (4326). A trusted operator can set `FEWTOKEN_RPC_URL` for a private read endpoint or a local fork.

```sh
python3 scripts/plan.py wrap --chain 4326 --token "$UNDERLYING" --amount 1.25 --sender "$SENDER" --recipient "$RECIPIENT"
python3 scripts/plan.py unwrap --chain 4326 --token "$FEWTOKEN" --amount 1.25 --sender "$RECIPIENT" --recipient "$SENDER"
```

Show the snapshot block, factory, underlying, wrapper, sender, recipient, token decimals, raw input, nominal output and each unsigned call in order. On error, report the reason and stop. Never invent calldata or a replacement wrapper.

- The planner checks the official factory registration in both directions and encodes one output raw unit per input raw unit. Display amounts depend on each token's decimals. Net underlying received can differ for transfer-tax tokens.
- For `approval-required`, explain the existing allowance and exact new allowance to the verified wrapper. A nonzero insufficient allowance is cleared first. The wrap depends on confirmed approvals. Re-run the planner after approvals and before presenting the wrap for execution.
- For `simulated`, the wrapper call returned the requested raw amount at the displayed block. State can change. Unwrap burns the sender's wrapper balance and requires no allowance.
- Present unsigned calls for inspection. The planner uses only read RPC methods.

## Contract references

- [Official chain deployment registry](https://github.com/RingProtocol/docs/blob/c1d9dbf0843cf1750e2b313f77db9291b8ca3bb5/docs/contracts/v2/deployments.md)
- [MegaETH verified wrapper source](https://github.com/Few-Protocol/deploy-v2/blob/7eaf35fd46fbabc24cd30207e58aac5d1e44e476/verification/megaeth/standard-json/FewWrappedToken.json)
- [Chain-specific wrapper ABI selection in the Ring SDK](https://github.com/Few-Protocol/ring-sdks/blob/902db0dad9d4fb797907f73b7d8be3c467354485/sdks/few-v2-sdk/src/fewToken.ts)
