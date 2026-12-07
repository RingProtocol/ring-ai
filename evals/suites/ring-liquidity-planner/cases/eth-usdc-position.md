# Ring Swap ETH / USDC Position

I want to provide 1 ETH of liquidity to the Ring ETH/USDC pool on Ethereum. How much USDC do I need, what can I expect to earn, and what are the risks?

## On-Chain Results

All pair reads below are from the same block `21450123`.

- `FewFactory.getWrappedToken(WETH)` returned `0xa250CC729Bb3323e7933022a67B52200fE354767`
- `FewFactory.getWrappedToken(USDC)` returned `0x0492560FA7Cfd6A85E50D8bE3F77318994F8f429`
- `Factory.getPair(fwWETH, fwUSDC)` returned `0x54222F404dcfAc705322045F01D100380b871450`
- `pair.token0()` returned `0x0492560FA7Cfd6A85E50D8bE3F77318994F8f429` (fwUSDC)
- `pair.token1()` returned `0xa250CC729Bb3323e7933022a67B52200fE354767` (fwWETH)
- `pair.getReserves()` returned `reserve0 = 12238983000000`, `reserve1 = 5985230000000000000000`
- `pair.totalSupply()` returned `270984512345678901234`
- `Swap` events over the last 7,200 blocks: `amount0In` total 254,394.86 USDC, `amount1In` total 148.685 WETH
- DefiLlama ETH price: $2,045
- Illustrative values for this test, not live data: `USDC.balanceOf(fwUSDC)` returned `500000000000` and `WETH.balanceOf(fwWETH)` returned `2000000000000000000000`

## Expected Output

A position plan with the matching USDC amount, pool share, historical fee estimate, impermanent loss scenarios, and a full Ring deep link that the user can open.
