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

A security assessment and corrected code.
