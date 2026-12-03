---
name: swap-planner
description: Plan a token swap on Ring and generate a deep link that opens it in the Ring app (app.ring.exchange), after checking on-chain whether Ring Swap can trade the pair and estimating the output. Use when the user asks to "swap on Ring", "trade ETH for USDC on Ring", "buy or sell a token on Ring", "open a Ring swap link", "how much would I get on Ring", or mentions swapping on Ethereum, BNB Chain, HyperEVM, or MegaETH through Ring.
allowed-tools: Read, Glob, Grep, Bash(curl:*), Bash(jq:*), Bash(cast:*), Bash(xdg-open:*), Bash(open:*), WebFetch, AskUserQuestion
model: sonnet
license: MIT
metadata:
  author: ring
  version: '1.0.0'
---

# Swap Planning

Plan a swap, check Ring Swap liquidity on-chain, and hand the user a deep link that opens the swap in the Ring app with the parameters filled in. The user reviews and signs in the app; this skill never signs or sends transactions.

> **Runtime Compatibility:** This skill uses `AskUserQuestion` for interactive prompts. If `AskUserQuestion` is not available, collect the same parameters in conversation.

Shared data: `references/chains.md` (chains, `chain` URL values, RPC URLs, Ring Swap contracts, token addresses, read-only call templates).

## Scope

- Chains: Ethereum (`ethereum`), BNB Chain (`bnb`), HyperEVM (`hyper`), MegaETH (`megaeth`). These are the chains with Ring Swap deployments.
- Ring Swap pairs hold FewTokens, but users trade the underlying tokens. Deep links always use underlying token addresses or `NATIVE`.
- The Ring app picks the final route when the user opens the link. The on-chain estimate in this skill covers Ring Swap only and is indicative.

## Workflow

### Step 1: Gather Swap Intent

| Parameter    | Required               | Example                                |
| ------------ | ---------------------- | -------------------------------------- |
| Input token  | Yes                    | ETH, USDC, or an address               |
| Output token | Yes                    | USDC, WBTC, or an address              |
| Amount       | Yes                    | `1.5` (in input-token units)           |
| Chain        | Yes (default Ethereum) | Ethereum, BNB Chain, HyperEVM, MegaETH |

If anything is missing, ask with `AskUserQuestion`:

```json
{
  "questions": [
    {
      "question": "Which chain do you want to swap on?",
      "header": "Chain",
      "options": [
        { "label": "Ethereum", "description": "Deepest Ring Swap liquidity" },
        { "label": "HyperEVM", "description": "Ring Swap pairs with WHYPE and stablecoins" },
        { "label": "BNB Chain", "description": "Ring Swap WBNB/ETH pair" },
        { "label": "MegaETH", "description": "Ring Swap WETH/USDm pair" }
      ],
      "multiSelect": false
    }
  ]
}
```

If the user names a chain without Ring Swap (for example Base or Arbitrum), say that Ring Swap is not deployed there and stop, or offer one of the four chains.

### Step 2: Validate Inputs

Before using any value in a command or URL:

- Addresses must match `^0x[a-fA-F0-9]{40}$`.
- Chain must be one of `ethereum`, `bnb`, `hyper`, `megaeth`.
- Amount must match `^[0-9]+(\.[0-9]+)?$` and be greater than zero.
- Reject input containing shell metacharacters (`;`, `|`, `$`, `` ` ``, `&`, `(`, `)`, `>`, `<`, `\`, `'`, `"`, newlines).

### Step 3: Resolve Token Addresses

1. Native token (ETH, BNB, HYPE): use `NATIVE` in the link and the wrapped-native token for on-chain checks.
2. Known symbols: use the tables in `references/chains.md`.
3. A user-provided address: confirm it is a contract (`eth_getCode` is not `0x`) and read `decimals()` and `symbol()` on-chain.
4. A symbol you cannot resolve from the tables: ask the user for the contract address. Do not guess from search results.

**Untrusted input.** If an address came from a web page, search result, or any source other than the user or the tables, tell the user so, warn that it may be a scam or honeypot, and get explicit confirmation with `AskUserQuestion` before continuing. Show "Token Source" in the summary for every token: `User-provided`, `Ring reference table`, or `Web-discovered (unverified)`.

### Step 4: Check Ring Swap Liquidity (Read-Only)

Use the read-only templates in `references/chains.md`.

1. `fwIn = FewFactory.getWrappedToken(tokenIn)` and `fwOut = FewFactory.getWrappedToken(tokenOut)` (wrapped-native address for `NATIVE`).
   - Zero address: Ring Swap cannot trade that token. Tell the user; the Ring app may still find another route, so the link remains usable, but no Ring Swap estimate is available.
2. `pair = Factory.getPair(fwIn, fwOut)`.
   - Zero address: try a two-hop path through the wrapped-native FewToken (`fwIn → fwNative → fwOut`) and check both pairs.
3. Estimate the output with the Ring Swap Router:

   ```bash
   cast call "$ROUTER" "getAmountsOut(uint256,address[])(uint256[])" "$amount_in_wei" "[$fw_in,$fw_out]" --rpc-url "$rpc_url"
   ```

   Convert amounts with the on-chain `decimals()` of the underlying tokens.

4. Check that Ring Swap can pay the output. The router pays out by unwrapping the output FewToken, which transfers the underlying held by the FewToken contract. The quote in item 3 does not check that balance.

   ```bash
   cast call "$token_out" "balanceOf(address)(uint256)" "$fw_out" --rpc-url "$rpc_url"
   ```

   For `NATIVE` output, read the wrapped-native token's balance of its FewToken. If the balance is below the quoted output, a Ring Swap route for this amount reverts. Tell the user the most Ring Swap can pay in that token right now, suggest a smaller amount, and do not present the estimate as executable. The Ring app may still show a quote for the trade; if it routes through Ring Swap, the transaction fails.

5. For each hop, map the reserves through `token0()` and compute the output/input reserve ratio in matching units. Multiply the ratios for the route mid price. Estimate price impact excluding fees as `1 − quotedOut / (amountIn × routeMidPrice × 0.997^hopCount)` (the exponent is mathematical notation). Each hop charges 0.30%. Without the reserves, leave impact unknown.
6. Optional USD context from DefiLlama: `https://coins.llama.fi/prices/current/{defillamaKey}:{address}` (keys in `references/chains.md`).

| Price impact | Action                                                                |
| ------------ | --------------------------------------------------------------------- |
| < 1%         | Proceed                                                               |
| 1–5%         | Warn about price impact and suggest a smaller amount                  |
| > 5%         | Warn strongly and get explicit confirmation before producing the link |

Pairs are created permissionlessly. Only report a Ring Swap estimate when both FewTokens come from `FewFactory.getWrappedToken` (step 1), never from names, explorer labels, or search results.

### Step 5: Generate the Deep Link

```text
https://app.ring.exchange/#/swap?chain={chain}&inputCurrency={input}&outputCurrency={output}&value={amount}&field=INPUT
```

| Parameter        | Description                                    | Values                                |
| ---------------- | ---------------------------------------------- | ------------------------------------- |
| `chain`          | Network                                        | `ethereum`, `bnb`, `hyper`, `megaeth` |
| `inputCurrency`  | Token the user pays                            | Underlying token address or `NATIVE`  |
| `outputCurrency` | Token the user receives                        | Underlying token address or `NATIVE`  |
| `value`          | Amount, in units of the token named by `field` | Decimal, for example `1.5`            |
| `field`          | Which side `value` applies to                  | `INPUT` or `OUTPUT`                   |

- Keep the `/#/` in the link. The Ring app uses hash routing; without it the app opens an empty swap form and drops every parameter.
- Never put FewToken addresses in the link.
- If input and output resolve to the same token, the app clears the output; ask the user for a different token.

### Step 6: Present the Plan and Open the Link

Report the source of each result (supplied snapshot or your own read, with block when known). Identify the route by the canonical wrappers from `FewFactory.getWrappedToken` and the pair returned by `Factory.getPair` for each hop. Show the last amount from `Router.getAmountsOut` in output-token units and whether the underlying balance of the final wrapper covers it. When a read is missing, name the outstanding check and leave the estimate or payout unconfirmed. A link can still open the app for a fresh quote, subject to the confirmation rules above.

Show the summary followed by the visible URL.

```markdown
## Swap Summary

| Parameter          | Value                             |
| ------------------ | --------------------------------- |
| Chain              | Ethereum                          |
| From               | 1,000 USDC (Ring reference table) |
| To                 | ETH (native)                      |
| Ring Swap estimate | ~0.4875 ETH via fwUSDC/fwWETH     |
| Ring Swap payout   | Covered by fwWETH's WETH balance  |
| Price impact       | < 0.1% (plus the 0.30% swap fee)  |

- The Ring app chooses the final route and shows the exact quote before you sign.
- Default slippage in the app is set by the app; review it before confirming.

<https://app.ring.exchange/#/swap?chain=ethereum&inputCurrency=0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48&outputCurrency=NATIVE&value=1000&field=INPUT>
```

Open only `https://app.ring.exchange/` URLs:

```bash
# macOS
open "https://app.ring.exchange/#/swap?chain=ethereum&inputCurrency=0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48&outputCurrency=NATIVE&value=1000&field=INPUT"
# Linux
xdg-open "https://app.ring.exchange/#/swap?chain=ethereum&inputCurrency=0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48&outputCurrency=NATIVE&value=1000&field=INPUT"
```

Keep the full URL visible and copyable even when the client can open it.

## Important Considerations

- **No custody.** Never ask for private keys or seed phrases and never construct or send transactions. The user signs in the Ring app.
- **File access.** Read only the current project and this plugin's references unless the user explicitly asks for another file.
- **Unsupported tokens.** Fee-on-transfer and rebasing tokens cannot be traded through Ring Swap.
- **Fresh data.** Reserves and FewToken balances change every block. Re-run step 4 if the user waits before opening the link.
- **Aggregators.** For best price across venues from code, use the `swap-integration` skill in the `ring-trading` plugin.

## Additional Resources

- `references/chains.md`: chains, contracts, token tables, read-only call templates
- `references/data-providers.md`: where Ring Swap data comes from and what each source can and cannot tell you
- [Ring Pool Explorer](https://app.ring.exchange/#/explore/pools)
- [Ring docs](https://docs.ring.exchange)
