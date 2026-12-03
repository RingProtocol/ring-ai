# Ring Trading Plugin

Trade against Ring Swap liquidity from apps, scripts, AI agents, and smart contracts.

## FewToken wrapping

Use `/ring-trading:fewtoken-wrap` to plan an ERC-20 wrap or redemption. The bundled `skills/fewtoken-wrap/scripts/plan.py` checks the chain, registered wrapper, balances and allowance before returning unsigned calls. The planner uses Foundry `cast rpc` for reads from the selected network.

## Installation

```bash
# Skills CLI (any agent)
npx skills add https://github.com/RingProtocol/ring-ai/tree/main/packages/plugins/ring-trading --skill swap-integration

# Claude Code
/plugin marketplace add ringprotocol/ring-ai
/plugin install ring-trading
```

## Skills

| Skill              | Description                                                                                 |
| ------------------ | ------------------------------------------------------------------------------------------- |
| `swap-integration` | Integrate Ring Swap through aggregators, the Ring Swap Router, the Ring v2 SDK, or Solidity |
| `fewtoken-wrap`    | Plan an ERC-20 wrap or redeem a registered FewToken                                         |

## What It Covers

- **Choosing a path**: aggregator routes that include Ring Swap, direct Ring Swap Router calls, Solidity integrations, or deep links into the Ring app
- **Safety rules**: canonical FewToken check through `FewFactory`, permissionless pair validation, router path validation, exact approvals to official spenders, slippage, deadlines, simulation, and user confirmation
- **Contracts**: verified Factory, FewFactory, Ring Swap Router, and wrapped-native FewToken addresses for Ethereum, BNB Chain, HyperEVM, and MegaETH
- **SDK pitfalls**: pin `@ring-protocol/v2-sdk@1.0.0`; do not use SDK-derived addresses on MegaETH

## Quick Start

```text
"Swap 1,000 USDC for ETH on Ring Swap from a Node.js script"
"Check whether this FewToken path from an API is safe to use"
"Write a Solidity contract that swaps through Ring Swap"
```

## References

- [Ring docs](https://docs.ring.exchange)
- [Contract deployments](https://docs.ring.exchange/contracts/v2/deployments)
- [FewToken integration rules](https://docs.ring.exchange/contracts/v2/fewtoken/integrating)

## License

MIT
