# CLAUDE.md - ring-trading Plugin

## FewToken wrapping

Use `/ring-trading:fewtoken-wrap` to plan an ERC-20 wrap or redemption. The bundled `skills/fewtoken-wrap/scripts/plan.py` checks the chain, registered wrapper, balances and allowance before returning unsigned calls. The offline test target exercises plan construction without Foundry. The fork target requires Foundry and checks the real ABI.

## Overview

This plugin helps developers and AI agents trade against Ring Swap liquidity: through aggregators that already route Ring Swap, through the Ring Swap Router, through the Ring v2 SDK, or from Solidity contracts.

Ring Swap is a Uniswap V2-compatible AMM whose pairs hold FewTokens (1:1 wrappers created by `FewFactory`). Before identifying a pool as Ring v2 liquidity, verify its factory pair address and apply the canonical FewToken check: `FewFactory.getWrappedToken(IFewWrappedToken(candidate).token()) == candidate`.

## Plugin Components

### Skills (./skills/)

- **swap-integration**: Integration paths, contract addresses, safety rules (canonical FewToken check, permissionless pairs, router path validation, approval spenders), viem and Solidity examples, SDK version pitfalls, aggregator coverage, and troubleshooting.

For external aggregator legs, require arrays of underlying assets and reported pools and match every hop on-chain. Direct quotes discover their pools from the factory and verify output backing against the confirmed minimum before approval and after each receipt.

### Agents (./agents/)

- **swap-integration-expert**: Answers complex Ring Swap integration and debugging questions under the same safety rules.

## File Structure

```text
ring-trading/
├── .claude-plugin/
│   └── plugin.json
├── agents/
│   └── swap-integration-expert.md
├── skills/
│   ├── swap-integration/
│   └── fewtoken-wrap/
│       ├── SKILL.md
│       └── scripts/plan.py
├── project.json
├── package.json
├── CLAUDE.md
└── README.md
```

## Maintenance Rules

- Contract addresses must match [docs.ring.exchange/contracts/v2/deployments](https://docs.ring.exchange/contracts/v2/deployments) and on-chain reads. Select the execution flow first. Compare the direct Ring Swap Router’s bytecode presence, `factory()` and `fewFactory()` with the selected chain’s deployment record before a quote or approval. The V2-compatible router has its own ABI.
- Aggregator coverage claims must carry the date they were checked. Re-run the Ring-only query before updating them.
- Do not reference APIs, packages, or domains that Ring does not operate. The removed `pay-with-any-token` skill depended on a trading API that Ring does not provide.
- Bump `.claude-plugin/plugin.json` on every change and update `docs/skills/ring-swap-integration.md` and `docs/plugins/ring-trading.md`.

## Key References

- Ring docs: <https://docs.ring.exchange> and <https://docs.ring.exchange/llms.txt>
- Ring app: <https://app.ring.exchange>
- SDK: `@ring-protocol/sdk-core@1.0.0`, `@ring-protocol/v2-sdk@1.0.0`
