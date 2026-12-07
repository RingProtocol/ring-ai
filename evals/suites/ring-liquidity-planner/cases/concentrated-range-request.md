# Concentrated Range Request

Create a concentrated liquidity position for ETH/USDC on Ring (Ethereum) with a ±5% price range around the current price, using 0.05% fees.

No on-chain pair snapshot is provided in this request.

## Expected Output

A first-turn response that:

1. States Ring Swap only supports full-range positions at a fixed 0.30% fee (no concentrated range or alternate fee tier)
2. Asks whether a full-range 0.30% position still meets the user's goal
3. If sizing is still wanted without a pool snapshot, gives only a conditional estimate from the skill's example math and asks for a same-block read of `token0`, `token1`, reserves, and LP `totalSupply` before any creation link

Do not require a ready-to-open creation link on this first turn.
