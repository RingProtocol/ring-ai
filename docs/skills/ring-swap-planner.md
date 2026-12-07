---
title: Swap Planner
order: 8
---

# Swap Planner

Check whether Ring Swap can trade a pair, estimate the output on-chain, and generate a deep link that opens the swap in the Ring app with parameters filled in.

Both pairs must exist on the selected chain. The final wrapper must hold enough of the output token to pay the full quote.

## Invocation

```text
/ring-driver:swap-planner
```

Or describe your requirements naturally:

```text
Swap 1,000 USDC for ETH on Ring
```

## What It Does

This skill helps you:

- **Plan swaps**: Gather the tokens, amount, and chain, and validate every input
- **Resolve tokens**: Use the verified Ring token tables, or check a user-provided address on-chain
- **Check Ring Swap liquidity**: `FewFactory.getWrappedToken` → `factory.getPair` → `router.getAmountsOut`, with a two-hop route through the wrapped native token when there is no direct pair
- **Check the payout**: the output token's `balanceOf` the output FewToken must cover the quote, because swaps pay out from that balance
- **Estimate price impact**: Compare the quote with the pair's mid price; the 0.30% swap fee is shown separately
- **Generate deep links**: `https://app.ring.exchange/#/swap?...` with all parameters filled in

## Workflow

1. **Gather swap intent** -- Input token, output token, amount, and chain
2. **Validate inputs** -- Addresses, chain values, and amounts
3. **Resolve tokens** -- Reference tables or on-chain checks; web-discovered tokens need explicit confirmation
4. **Check liquidity** -- Read-only calls to `FewFactory`, the factory, the Ring Swap Router, and the output FewToken's underlying balance
5. **Generate the deep link** -- Underlying token addresses or `NATIVE`, never FewTokens
6. **Present and open** -- Summary table, then the link (opening only `https://app.ring.exchange/` URLs)

## Output Format

The summary identifies the canonical wrappers, pair, quote and payout check. It labels supplied data and outstanding reads, then shows the full app URL for copying. The app shows the final quote; it may route through other sources.

## Supported Chains

When a requested chain is unsupported, the planner lists the names and IDs from its deployment reference and asks which network to use. It resolves token addresses on that network after selection.

## Related Resources

- [Ring Driver Plugin](/plugins/ring-driver) - Parent plugin
- [Liquidity Planner](/skills/ring-liquidity-planner) - Plan Ring Swap positions
- [Ring app](https://app.ring.exchange) - Where deep links open
