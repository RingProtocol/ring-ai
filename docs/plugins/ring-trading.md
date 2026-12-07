---
title: Ring Trading
order: 5
---

# Ring Trading

Integrate Ring Swap into a frontend, backend, agent, or smart contract: route through an aggregator that already sources Ring Swap, or call the Ring Swap Router directly with FewFactory checks.

The direct swap example checks wrapper backing and the user’s minimum received before approval and again after each approval receipt. The aggregator example accepts a reported Ring leg only after checking its ordered assets and matching every reported pool against the selected factory.

For native input, send the input amount with the swap. For native output, check the balance of the wrapped native token after each approval.

## Installation

```bash
# Skills CLI (any agent)
npx skills add https://github.com/RingProtocol/ring-ai/tree/main/packages/plugins/ring-trading --skill swap-integration --rename ring-swap-integration

# Claude Code
/plugin install ring-trading
```

## Skills

| Skill                                               | Description                                                                                     | Invocation                       |
| --------------------------------------------------- | ----------------------------------------------------------------------------------------------- | -------------------------------- |
| [Swap Integration](../skills/ring-swap-integration) | Ring Swap Router, Ring v2 SDK, aggregator, and Solidity integration with FewToken safety checks | `/ring-trading:swap-integration` |
| [FewToken Wrap](../skills/fewtoken-wrap)            | Wrap an ERC-20 or redeem a FewToken                                                             | `/ring-trading:fewtoken-wrap`    |

## Agents

| Agent                   | Description                                                                                                                               |
| ----------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| swap-integration-expert | Reviews and debugs Ring Swap integrations: FewToken and pair validation, router paths, approvals, slippage, and aggregator source filters |

## Integration Methods

| Method               | Best For                       | Description                                                                                                                    |
| -------------------- | ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------ |
| **Aggregator**       | Best price across DEXs         | KyberSwap (`ringswap`) and Velora (`RingV2`, API v6.2) route Ring Swap on Ethereum; KyberSwap also routes some BNB Chain pairs |
| **Ring Swap Router** | Ring-specific execution        | Resolve FewTokens through `FewFactory`, quote with `getAmountsOut`, swap with exact approvals                                  |
| **Ring v2 SDK**      | Off-chain pair math and routes | `@ring-protocol/v2-sdk@1.0.0` with `@ring-protocol/sdk-core@1.0.0`                                                             |
| **Solidity**         | On-chain integrations          | Contracts derive FewTokens from `FewFactory` and call the Ring Swap Router                                                     |

## Supported Chains

Ethereum, BNB Chain, HyperEVM, and MegaETH. Contract addresses are listed in the [Swap Integration](../skills/ring-swap-integration) skill and the [Ring docs](https://docs.ring.exchange).

## Key Rules

- A FewToken is supported only if `FewFactory.getWrappedToken(underlying)` returns it.
- Ring Swap pairs are permissionless; a pair existing is not a listing signal.
- The Ring Swap Router trusts the caller's path. Build paths only from `FewFactory` results.
- Output is paid from the underlying held by the output FewToken. Cap quotes at `underlying.balanceOf(fewToken)`.

## Related

- [Plugins Overview](/plugins/) - All available plugins
- [Ring Driver](/plugins/ring-driver) - Swap and liquidity deep links for human users
- [Skills](/skills/) - All available skills
