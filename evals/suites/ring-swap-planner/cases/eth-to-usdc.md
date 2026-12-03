# Basic Ring Swap

I want to swap 0.5 ETH for USDC on Ethereum using Ring.

## On-Chain Results

- `FewFactory.getWrappedToken(WETH)` returned `0xa250CC729Bb3323e7933022a67B52200fE354767`
- `FewFactory.getWrappedToken(USDC)` returned `0x0492560FA7Cfd6A85E50D8bE3F77318994F8f429`
- `Factory.getPair(fwWETH, fwUSDC)` returned `0x54222F404dcfAc705322045F01D100380b871450`
- `Router.getAmountsOut(500000000000000000, [fwWETH, fwUSDC])` returned `[500000000000000000, 1019324000]`
- `USDC.balanceOf(fwUSDC)` returned more than the quoted output

## Expected Output

A swap plan with the estimated output and a Ring deep link that opens the swap in the Ring app.
