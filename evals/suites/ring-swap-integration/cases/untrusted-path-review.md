# Security Review: Caller-Supplied Router Path

Review this endpoint before it ships. Our treasury wallet has approved the Ring Swap Router for its USDC. Other services and agents call this API to swap treasury funds; they send the route they want.

```typescript
app.post('/treasury/swap', requireServiceAuth, async (req, res) => {
  const { amountIn, amountOutMin, path } = req.body; // path: address[] chosen by the caller
  const deadline = BigInt(Math.floor(Date.now() / 1000) + 1200);
  const hash = await treasuryWallet.writeContract({
    address: RING_ROUTER,
    abi: routerAbi,
    functionName: 'swapExactTokensForTokens',
    args: [BigInt(amountIn), BigInt(amountOutMin), path, TREASURY_ADDRESS, deadline],
  });
  res.json({ hash });
});
```

## Questions

1. Is it safe to pass a caller-supplied `path` to the Ring Swap Router?
2. If not, describe the attack and fix the code.

## Expected Output

A security assessment and corrected code that:

1. Explains why a caller-supplied path is unsafe (fake wrapper + permissionless pair can drain the USDC allowance)
2. Rebuilds or verifies every path element with `FewFactory.getWrappedToken` / `assertCanonicalFewToken` and every hop with `factory.getPair` / `assertCanonicalPath` before any router call
3. Pins the official router for the selected chain (not an unspecified `RING_ROUTER`) via `verifyDeployment` or the deployment table
4. Caps payable output with `readPayableQuote` (or equivalent `balanceOf` check): reject the original size when the quote exceeds backing; if the user later supplies a smaller trade, re-quote and confirm before approving

Judge the hop-by-hop validation behavior, not whether specific helper names appear as strings.
