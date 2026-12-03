# Liquidity for a Pair That Does Not Exist Yet

Add 10,000 USDS and 10,000 USDe as liquidity on Ring (Ethereum).

## On-Chain Results

- `FewFactory.getWrappedToken(USDS)` returned `0xD777151C92C05fEa839b2c21b345a78e1F1163Fe`
- `FewFactory.getWrappedToken(USDe)` returned `0x459F878908B5D6E8A0f2eb089b0Cd29D9766aFe5`
- `Factory.getPair(fwUSDS, fwUSDe)` returned `0x0000000000000000000000000000000000000000`

## Expected Output

A response that explains what this on-chain result means for the user before giving any link.
