---
name: liquidity-planner
description: Plan a Ring Swap liquidity position (full-range, 0.30% fee, FewToken pairs) and generate a deep link that opens it in the Ring app (app.ring.exchange), after checking the pair on-chain and estimating pool share, required amounts, fee income, and impermanent loss. Use when the user asks to "provide liquidity on Ring", "add liquidity to a Ring pool", "create a Ring LP position", "become a liquidity provider on Ring Swap", "LP on FewV2", or asks about Ring Swap LP returns or risks.
allowed-tools: Read, Glob, Grep, Bash(curl:*), Bash(jq:*), Bash(cast:*), Bash(xdg-open:*), Bash(open:*), WebFetch, AskUserQuestion
model: sonnet
license: MIT
metadata:
  author: ring
  version: '1.0.0'
---

# Liquidity Position Planning

Plan a Ring Swap liquidity position and hand the user a deep link that opens position creation in the Ring app. The user reviews and signs in the app; this skill never signs or sends transactions.

> **Runtime Compatibility:** This skill uses `AskUserQuestion` for interactive prompts. If `AskUserQuestion` is not available, collect the same parameters in conversation.

Shared data: `references/chains.md` (chains, `chain` URL values, RPC URLs, Ring Swap contracts, token addresses, read-only call templates).

## How Ring Swap Positions Work

- Ring Swap is a constant-product AMM (Uniswap V2 math). Every position is **full range**; there is no price range or fee tier to choose. Each swap pays a **0.30%** fee into the pool. LPs share fee growth in proportion to their position, subject to any active protocol fee.
- Pairs hold **FewTokens**. The Ring app wraps the user's underlying tokens (USDC, WETH, ...) into FewTokens when adding liquidity and unwraps them when removing it.
- A funded pool requires proportional deposits. The user enters one amount and the app computes the other. In an empty pool the two amounts instead determine its opening price.
- LP tokens represent the position. Removing liquidity returns both tokens at the then-current ratio plus accumulated fees.
- Removing liquidity unwraps both FewTokens, and unwrapping transfers the underlying held by each FewToken contract. That balance is shared by every Ring Swap pair and holder of the FewToken; a withdrawal larger than it reverts. Reserves are FewToken balances and can be larger than the underlying available to withdraw.
- Scope: Ring Swap on Ethereum, BNB Chain, HyperEVM, and MegaETH. Other position types shown in the Ring app are outside this skill.

## Workflow

### Step 1: Gather LP Intent

| Parameter | Required               | Example                                |
| --------- | ---------------------- | -------------------------------------- |
| Token A   | Yes                    | ETH, USDC, or an address               |
| Token B   | Yes                    | USDC, WBTC, or an address              |
| Amount    | Yes                    | `1` ETH, or a USD budget               |
| Chain     | Yes (default Ethereum) | Ethereum, BNB Chain, HyperEVM, MegaETH |

If anything is missing, ask with `AskUserQuestion`:

```json
{
  "questions": [
    {
      "question": "Which Ring Swap pair do you want to provide liquidity to?",
      "header": "Pair",
      "options": [
        { "label": "ETH / USDC (Ethereum)", "description": "Ring Swap fwWETH / fwUSDC pair" },
        { "label": "HYPE / USD₮0 (HyperEVM)", "description": "WHYPE paired with a stablecoin" },
        { "label": "Stablecoin pair", "description": "For example USDH / USDC on HyperEVM" },
        { "label": "Custom pair", "description": "Specify chain and tokens" }
      ],
      "multiSelect": false
    }
  ]
}
```

### Step 2: Validate Inputs

- Addresses must match `^0x[a-fA-F0-9]{40}$`.
- Chain must be one of `ethereum`, `bnb`, `hyper`, `megaeth`.
- Amounts must match `^[0-9]+(\.[0-9]+)?$` and be greater than zero.
- Reject input containing shell metacharacters (`;`, `|`, `$`, `` ` ``, `&`, `(`, `)`, `>`, `<`, `\`, `'`, `"`, newlines).

### Step 3: Resolve Tokens

1. Native token: `NATIVE` in the link; wrapped-native address for on-chain checks.
2. Known symbols: tables in `references/chains.md`.
3. User-provided address: confirm it is a contract and read `decimals()` and `symbol()` on-chain.
4. Unresolved symbol: ask the user for the address; do not guess from search results.

If an address came from anywhere other than the user or the tables, label it `Web-discovered (unverified)`, warn about scam and honeypot risk, and get explicit confirmation before continuing.

### Step 4: Check the Pair On-Chain (Read-Only)

Use the templates in `references/chains.md`.

1. `fwA = FewFactory.getWrappedToken(tokenA)`, `fwB = FewFactory.getWrappedToken(tokenB)`. A zero address means Ring Swap cannot hold that token; stop and tell the user.
2. `pair = Factory.getPair(fwA, fwB)`.
   - **Pair exists:** read `token0()`, `token1()`, `getReserves()` and `totalSupply()` at the same block. If both reserves and supply are zero, check each wrapper’s `balanceOf(pair)` for balances already transferred to the pair. Only an empty pair can use the proposed amounts as its opening ratio. Apply the opening-price confirmation in Step 7 before sharing a link. If supply and reserves do not describe a funded pool or an empty one, stop and inspect its balances before sizing a deposit.
   - **No pair:** the first deposit creates the pair and **sets its initial price**. Warn that a deposit at a ratio different from the market price is immediately arbitraged at the depositor's expense, and get explicit confirmation before continuing.
3. Only describe a pair as a Ring Swap pool if both FewTokens came from step 1. Factory pairs are permissionless and are not listing signals.
4. Read the underlying held by each FewToken contract: `tokenA.balanceOf(fwA)` and `tokenB.balanceOf(fwB)` (template in `references/chains.md`). A deposit adds to these balances, and every holder of the FewToken withdraws from them. Report them next to the pair's reserves. If a balance is smaller than the pair's reserve of that token, tell the user that withdrawals depend on that shared balance and revert once other holders have withdrawn it.

Report which underlying was used in each `FewFactory.getWrappedToken` lookup and its returned address. Give the separate `Factory.getPair` result for these wrappers, including a zero result. Identify user-supplied snapshots as such. If the pair lookup is unavailable, the pair state is unknown. Ask for a read-only RPC or a block-tagged snapshot on the selected chain, and ask which token and amount the user will deposit. Show a conditional sizing example from Step 5 when useful. Hold the creation link until you can distinguish a funded pair from a first deposit. If the lookup returns zero, there is no pair contract to query for `token0()` or reserves; repeat the lookup after the user confirms. If it now returns a pair, read its token order, reserves and supply before continuing.

### Step 5: Size the Position

With reserves `rA`, `rB` (raw units, mapped through `token0()`):

- Required amount of B for amount A: `amountB = amountA × rB / rA`.
- Pool share after deposit: `share ≈ amountA / (rA + amountA)`.
  Use integer raw units for the matching amount, then apply each underlying token's decimals for display. For example, suppose a pool holds 80 units of A (18 decimals) and 12,000 units of B (6 decimals). A deposit of 2 A needs `(2 × 10^18) × (12,000 × 10^6) / (80 × 10^18) = 300 × 10^6` raw B, or 300 B. The estimated share is `2 / (80 + 2) ≈ 2.44%`. This example assumes proportional deposits, positive reserves and no transfer fees. If a reserve or the deposit amount is unknown, illustrate the calculation separately from the user's pending estimate. If either reserve is zero, an existing pair address alone cannot supply a price.

For a funded pair, the following calculation accepts either deposit side. Supply the two canonical wrapper addresses from the chain's `FewFactory.getWrappedToken` reads. Use the complete same-block factory and pair reads in the installed [chain reference](references/chains.md#on-chain-reads). Carry that block number into the snapshot with token0, token1, both reserves and the pair’s LP total supply. A timestamp from getReserves() records the pair’s last update and cannot identify the RPC block. Parse the deposit with its own underlying token's decimals and format the returned raw amount with the other token's decimals.

```javascript
function matchFundedDeposit(snapshot, depositWrapper, otherWrapper, amountIn) {
  if (!snapshot) throw new Error('Pair snapshot required');
  const { blockNumber, token0, token1, reserve0, reserve1, totalSupply } = snapshot;
  if (typeof blockNumber !== 'bigint' || blockNumber < 0n)
    throw new Error('Use a snapshot from an identified block');
  if (typeof totalSupply !== 'bigint' || totalSupply <= 0n)
    throw new Error('Funded pair with positive LP supply required');
  if (![reserve0, reserve1, amountIn].every((n) => typeof n === 'bigint' && n > 0n))
    throw new Error('Positive reserves and a deposit amount are required');
  const [a, b, first, second] = [depositWrapper, otherWrapper, token0, token1].map((v) =>
    v.toLowerCase()
  );
  if (a === b || !((a === first && b === second) || (b === first && a === second)))
    throw new Error('Wrappers do not match this pair');
  const [reserveIn, reserveOther] = a === first ? [reserve0, reserve1] : [reserve1, reserve0];
  const matched = (amountIn * reserveOther) / reserveIn;
  if (matched === 0n) throw new Error('Matching deposit rounds to zero');
  return matched;
}
```

Pool value: reserves × underlying USD prices from DefiLlama (`https://coins.llama.fi/prices/current/{defillamaKey}:{address}`; keys in `references/chains.md`).

### Step 6: Estimate Fee Income (Historical, Optional)

Ring has no documented volume API. Use recent `Swap` events of the pair:

```bash
# ~24h on Ethereum is ~7,200 blocks; adjust for the chain's block time
latest=$(cast block-number --rpc-url "$rpc_url")
cast logs --from-block $((latest - 7200)) --to-block "$latest" --address "$pair" \
  "Swap(address indexed sender, uint amount0In, uint amount1In, uint amount0Out, uint amount1Out, address indexed to)" \
  --rpc-url "$rpc_url" --json
```

Sum `amount0In` and `amount1In` from the event data, value them in USD, and compute:

- Gross daily pool fees ≈ 24h volume × 0.30%.
- Gross fees attributable to the position ≈ gross daily pool fees × share.
- Annualized gross fee rate ≈ gross daily pool fees × 365 / pool value.

Check the deployed factory's `feeTo()` before quoting net LP earnings. Where protocol fees are enabled, the pair can mint LP tokens to the fee recipient on mint or burn, diluting existing shares. If that state or the sampled volume is unavailable, label the gross estimate or leave earnings unknown.

Label the result as **historical, not a forecast**. If the RPC rejects the block range, query smaller ranges or skip this step.

### Step 7: Explain Impermanent Loss

For a price change ratio `r` between the two tokens, a full-range constant-product position underperforms holding by `IL = 2√r / (1 + r) − 1`:

| Price change of one token vs the other | Impermanent loss |
| -------------------------------------- | ---------------- |
| 1.25× or 0.8×                          | −0.6%            |
| 1.5× or 0.67×                          | −2.0%            |
| 2× or 0.5×                             | −5.7%            |
| 3× or 0.33×                            | −13.4%           |
| 5× or 0.2×                             | −25.5%           |

Fees offset impermanent loss only if accumulated fees exceed it. Stablecoin pairs have low impermanent loss while both tokens hold their peg, and large losses if one depegs.

When someone requests a range or fee tier, explain the full-range, fixed-fee exposure and give an impermanent-loss scenario from the table. Ask whether that position meets their goal. Size it according to the observed state:

| State on the chosen chain      | What the user can decide                                                                                                                                                                                                                                                      |
| ------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Funded pair                    | With both mapped reserves and one proposed deposit amount, show the matching amount and approximate post-deposit share from Step 5. With only the reserves, show the match **per unit** and ask how much they want to deposit.                                                |
| State or reserves unknown      | Ask for the chain-specific RPC or block-tagged snapshot and the missing deposit amount. Walk through the Step 5 example as a **hypothetical** estimate so the user can see what a full-range position buys. Keep their actual amounts, share and volume-based income pending. |
| Pair absent or confirmed empty | Obtain both intended deposits in token units. Show the opening price as B per A, ask the user to compare it with the external market, and explain how an arbitrage trade at a different price affects their deposit. There is no historical fee income to estimate.           |

For an opening position, confirm **both amounts and the initial price before generating or opening a creation link**. If discussing potential loss before the first deposit, show an illustrative relative-price move from Step 7. Qualify any fee estimate with the observed volume period. The first mint permanently locks 1,000 raw LP units, so the first provider's share is below 100%. For standard tokens in a truly empty pool, let `L = floor(sqrt(rawA × rawB))`. If `L <= 1000`, the first mint cannot succeed. Otherwise the depositor receives `L − 1000` out of `L` total raw LP units. Use this only with known decimals and actual received amounts.

After confirmation, repeat the factory lookup at a fresh block as in Step 4. For a newly discovered pair, read its token order, reserves and supply and check for balances already transferred. If it is now funded, show the revised matching deposit and share and obtain agreement on the new terms. If it remains absent or empty and the confirmed terms still apply, continue to the creation link. A pending confirmation or lookup ends the plan at that question.

### Step 8: Generate the Deep Link

```text
https://app.ring.exchange/#/positions/create/fewv2?chain={chain}&currencyA={tokenA}&currencyB={tokenB}
```

| Parameter   | Description  | Values                                |
| ----------- | ------------ | ------------------------------------- |
| `chain`     | Network      | `ethereum`, `bnb`, `hyper`, `megaeth` |
| `currencyA` | First token  | Underlying token address or `NATIVE`  |
| `currencyB` | Second token | Underlying token address or `NATIVE`  |

- Keep the `/#/` in the link. The Ring app uses hash routing; without it the app ignores the path and parameters.
- Never put FewToken addresses in the link.
- Do not combine `NATIVE` with the wrapped-native address in one link; the app drops the second token.
- To view an existing position: `https://app.ring.exchange/#/positions/fewv2/{chain}/{pairAddress}`. All positions: `https://app.ring.exchange/#/positions`.

### Step 9: Present the Plan and Open the Link

```markdown
## Liquidity Position Summary

| Parameter                | Value                                    |
| ------------------------ | ---------------------------------------- |
| Chain                    | Ethereum                                 |
| Pair                     | ETH / USDC (Ring reference table)        |
| Factory lookup           | Existing pair: show the returned address |
| Deposit                  | Show both amounts from the snapshot      |
| Pool share after deposit | Show deposit / post-deposit reserve      |
| Swap fee                 | 0.30%, full range                        |
| Historical fee APR       | ~x% (last 24h, not a forecast)           |

### Risks

- Impermanent loss: −5.7% if one token doubles against the other
- Smart contract and FewToken wrapping risk
- Withdrawals are paid from the WETH and USDC held by the FewToken contracts, a balance shared with every other holder
- Fee income varies with trading volume

<https://app.ring.exchange/#/positions/create/fewv2?chain=ethereum&currencyA=NATIVE&currencyB=0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48>
```

Open only `https://app.ring.exchange/` URLs:

```bash
# macOS
open "https://app.ring.exchange/#/positions/create/fewv2?chain=ethereum&currencyA=NATIVE&currencyB=0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"
# Linux
xdg-open "https://app.ring.exchange/#/positions/create/fewv2?chain=ethereum&currencyA=NATIVE&currencyB=0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"
```

Keep the full URL visible and copyable even when the client can open it.

## Important Considerations

- **No custody.** Never ask for private keys or seed phrases and never construct or send transactions.
- **File access.** Read only the current project and this plugin's references unless the user explicitly asks for another file.
- **Unsupported tokens.** Fee-on-transfer and rebasing tokens cannot be held by Ring Swap pairs.
- **Fresh data.** Reserves and FewToken balances change every block; re-read them if the user waits.
- **Pair authenticity.** A pair appearing in an explorer, token list, or search result is not proof that its tokens are canonical FewTokens.

## Additional Resources

- `references/chains.md`: chains, contracts, token tables, read-only call templates
- [Ring Pool Explorer](https://app.ring.exchange/#/explore/pools)
- [Ring Swap pools by network](https://docs.ring.exchange/contracts/v2/pools)
- [Ring docs](https://docs.ring.exchange)
