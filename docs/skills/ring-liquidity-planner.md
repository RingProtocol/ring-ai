---
title: Liquidity Planner
order: 9
---

# Liquidity Planner

Plan a Ring Swap liquidity position and generate a deep link that opens position creation in the Ring app with the pair filled in.

## Invocation

```text
/ring-driver:liquidity-planner
```

Or describe your requirements naturally:

```text
Provide 1 ETH of liquidity to the Ring ETH/USDC pool
```

## What It Does

This skill helps you:

- **Check the pair on-chain**: Resolve FewTokens through `FewFactory`, find the pair, read reserves, or warn that the first deposit sets the price of a new pair
- **Check withdrawals**: Read the underlying held by both FewToken contracts, which pay out every withdrawal
- **Size the position**: Collect both pair tokens, reserves and LP supply at one block. Use the funded-pair example to map reserves and raw units for either deposit side. For a first deposit, confirm both amounts and the opening price, then recheck the pair before sharing a creation link. An unknown pair requires a snapshot.
- **Estimate fee income**: Historical fee APR from the pair's recent `Swap` events, labeled as historical rather than a forecast
- **Explain impermanent loss**: Scenario table for full-range constant-product positions
- **Generate deep links**: `https://app.ring.exchange/#/positions/create/fewv2?...`

## How Ring Swap Positions Work

| Topic         | Ring Swap                                                       |
| ------------- | --------------------------------------------------------------- |
| Range         | Full range only; no price range to choose                       |
| Fee           | 0.30% per swap, before any protocol fee                         |
| Pool tokens   | FewTokens; the Ring app wraps and unwraps the underlying tokens |
| Deposit ratio | Must match the pool's current reserves                          |

If the pair lookup is unavailable, supply a trusted read-only RPC or a snapshot with a block number before requesting a creation link. The plan shows the pair address and a copyable creation URL. For a new pair, confirm the proposed opening price before generating the link. Pool share and fee estimates for existing pairs use reserve and volume data. The skill includes a worked example with different token decimals. After a new pool's opening price is confirmed, it checks the pair again in case another depositor has funded it.

## Impermanent Loss

| Price change of one token vs the other | Impermanent loss |
| -------------------------------------- | ---------------- |
| 1.25×                                  | −0.6%            |
| 1.5×                                   | −2.0%            |
| 2×                                     | −5.7%            |
| 3×                                     | −13.4%           |
| 5×                                     | −25.5%           |

## Runtime Compatibility

This skill uses `AskUserQuestion` for interactive prompts. If `AskUserQuestion` is not available in your runtime, the skill collects the same parameters in conversation.

## Related Resources

- [Ring Driver Plugin](/plugins/ring-driver) - Parent plugin
- [Swap Planner](/skills/ring-swap-planner) - Plan swaps instead of positions
- [Ring Pool Explorer](https://app.ring.exchange/#/explore/pools) - Pools, TVL, and volume
