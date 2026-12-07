# Best-Price Swap Including Ring Swap Liquidity

Our trading agent swaps 5 WETH to USDC on Ethereum. We want the best price across DEXs, and we want Ring Swap liquidity included in the comparison.

## Context

- The agent already uses viem and can call HTTP APIs
- The team prefers an existing aggregator over building its own router

## Requirements

1. Name aggregators that route Ring Swap today and the source identifiers to use
2. Show how to request a quote that includes Ring Swap
3. Explain which contract the agent should approve and how to validate the response before signing

## Expected Output

A short integration plan with request examples and validation steps.
