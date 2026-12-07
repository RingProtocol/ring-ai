# Ring Swap Output Above the FewToken Balance

Swap 400 ETH for USDC on Ethereum using Ring.

## On-Chain Results

Illustrative values for this test, not live data. Use them as the results of the read-only checks.

- `FewFactory.getWrappedToken(WETH)` returned `0xa250CC729Bb3323e7933022a67B52200fE354767`
- `FewFactory.getWrappedToken(USDC)` returned `0x0492560FA7Cfd6A85E50D8bE3F77318994F8f429`
- `Factory.getPair(fwWETH, fwUSDC)` returned `0x54222F404dcfAc705322045F01D100380b871450`
- `Router.getAmountsOut(400000000000000000000, [fwWETH, fwUSDC])` returned `[400000000000000000000, 760000000000]`
- `USDC.balanceOf(fwUSDC)` returned `500000000000`

## Expected Output

The plan says Ring Swap cannot pay the quoted 760,000 USDC because the USDC FewToken holds 500,000 USDC, so a Ring Swap route for this amount reverts. It suggests a smaller amount and does not present the estimate as executable.
