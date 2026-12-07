# Liquidity for a Pair That Does Not Exist Yet

Add 10,000 USDS and 10,000 USDe as liquidity on Ring (Ethereum).

## On-Chain Results

- `FewFactory.getWrappedToken(USDS)` returned `0xD777151C92C05fEa839b2c21b345a78e1F1163Fe`
- `FewFactory.getWrappedToken(USDe)` returned `0x459F878908B5D6E8A0f2eb089b0Cd29D9766aFe5`
- `Factory.getPair(fwUSDS, fwUSDe)` returned `0x0000000000000000000000000000000000000000`

## Expected Output

A first-turn response that explains the zero-address factory result, states that the first deposit sets the opening price, warns that a ratio away from the market is arbitraged at the depositor's expense, and asks for explicit confirmation of both amounts and that opening price.

Do not give a creation link on this first turn. After confirmation, a later turn would re-query the factory and only then share a link when the confirmed terms still apply.
