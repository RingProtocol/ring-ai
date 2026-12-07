---
title: Swap Integration
order: 6
---

# Swap Integration

Integrate Ring Swap into frontends, backends, agents, and smart contracts: through an aggregator that already routes Ring Swap, or directly through the Ring Swap Router with FewFactory checks.

Select native input or native output when requesting a quote. Check the input and output assets of each Ring leg against the confirmed route.

## Invocation

```text
/ring-trading:swap-integration
```

Or describe your requirements naturally:

```text
Add a Ring Swap USDC -> ETH swap to my TypeScript backend on Ethereum
```

## What It Does

This skill helps you:

- **Choose the integration path**: aggregator, Ring Swap Router, Ring v2 SDK, Solidity, or a deep link for human users
- **Preserve the minimum received**: Bind both path endpoints to the confirmed assets and check the full output backing, minimum received and deadline after each approval receipt. Request a fresh quote for a changed input size.
- **Build safe swap flows**: Resolve FewTokens through `FewFactory`, validate every pair, quote with `getAmountsOut`, apply slippage and a deadline, approve the exact amount, simulate, then send
- **Verify an aggregator quote**: Require ordered assets and one reported pool per hop. Check each pool against the factory on the selected chain before accepting Ring participation.
- **Use the right contracts**: Router, factory, and `FewFactory` addresses for Ethereum, BNB Chain, HyperEVM, and MegaETH
- **Avoid known pitfalls**: Original-token paths, untrusted paths, fee-on-transfer tokens, and the Ring v2 SDK's MegaETH gap

## How Ring Swap Differs From a Uniswap V2 Fork

| Topic         | Ring Swap                                                     |
| ------------- | ------------------------------------------------------------- |
| Pool tokens   | Pairs hold FewTokens; users trade the underlying tokens       |
| Router path   | FewToken addresses, not underlying addresses                  |
| Token support | Only tokens with a FewToken from `FewFactory.getWrappedToken` |
| Pair creation | Permissionless; a pair existing is not a listing signal       |
| Fee           | 0.30% (997/1000)                                              |

## Quick Decision Guide

| Building...             | Use                                                                                    |
| ----------------------- | -------------------------------------------------------------------------------------- |
| Best price across DEXs  | Aggregator with Ring Swap as a source (KyberSwap `ringswap`, Velora `RingV2`)          |
| Ring-specific execution | Ring Swap Router with FewFactory checks                                                |
| Off-chain pair math     | `@ring-protocol/v2-sdk@1.0.0` (Ethereum, BNB Chain, HyperEVM)                          |
| On-chain composability  | Solidity contract that derives FewTokens from `FewFactory`                             |
| A link for a human user | `https://app.ring.exchange/#/swap?...` (see [Swap Planner](/skills/ring-swap-planner)) |

## Safety Rules

1. Select the intended chain and execution flow from the [Ring deployment directory](https://docs.ring.exchange/contracts/v2/deployments). For direct swaps, check code at the router and both factory addresses. Check the RPC chain and compare the official router’s factory and FewFactory addresses with the deployment registry. Accept a FewToken only if `FewFactory.getWrappedToken(underlying)` returns it.
2. Validate every hop with `factory.getPair`. Factory pairs are permissionless.
3. The router trusts the caller's path. A fake wrapper in a user-supplied path can take the caller's approved tokens, so build paths only from `FewFactory` results.
4. For direct swaps, approve the exact input to the official router for the connected chain. For an aggregator, verify its documented spender and execution target separately. Check the pool address for each reported Ring v2 hop.
5. Use slippage protection (default 0.5%) and a deadline of at most 20 minutes.
6. Simulate, show the user the quote, then send.
7. Fee-on-transfer and rebasing tokens are unsupported.
8. Swap output and withdrawals are paid from the underlying held by the FewToken contract. Quotes do not check it, so cap every output at `underlying.balanceOf(fewToken)`.

## Related Resources

- [Ring Trading Plugin](/plugins/ring-trading) - Parent plugin
- [Swap Planner](/skills/ring-swap-planner) - Deep links for human users
- [Ring docs](https://docs.ring.exchange) - Official documentation
- [Ring Swap pools by network](https://docs.ring.exchange/contracts/v2/pools) - Deployment manifest
