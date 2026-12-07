---
title: Ring Driver
order: 7
---

# Ring Driver

Plan Ring Swap swaps and liquidity positions, check Ring Swap liquidity on-chain, and open the result in the Ring app with parameters filled in.

The funded-pool example sizes a deposit from either token using the token order, positive reserves and LP supply from a single block. A network choice comes from the installed chain table. For a new liquidity position, the planner confirms the proposed amounts and opening price before producing a link.

A swap can use two pairs through the wrapped native token when the direct pair is missing.

## Installation

```bash
# Skills CLI (any agent)
npx skills add https://github.com/RingProtocol/ring-ai/tree/main/packages/plugins/ring-driver --skill swap-planner --rename ring-swap-planner
npx skills add https://github.com/RingProtocol/ring-ai/tree/main/packages/plugins/ring-driver --skill liquidity-planner --rename ring-liquidity-planner

# Claude Code
/plugin install ring-driver
```

## Skills

| Skill                                                 | Description                                                                   | Invocation                       |
| ----------------------------------------------------- | ----------------------------------------------------------------------------- | -------------------------------- |
| [Swap Planner](../skills/ring-swap-planner)           | Check Ring Swap liquidity, estimate the output, and generate a swap deep link | `/ring-driver:swap-planner`      |
| [Liquidity Planner](../skills/ring-liquidity-planner) | Plan a full-range Ring Swap position and generate a position deep link        | `/ring-driver:liquidity-planner` |

## Deep Link URL Structures

The Ring app uses hash routing. Keep `/#/` in every link; without it the app opens its default page and drops the parameters.

### Swap

```text
https://app.ring.exchange/#/swap?chain={chain}&inputCurrency={input}&outputCurrency={output}&value={amount}&field=INPUT
```

| Parameter        | Description                          | Example                               |
| ---------------- | ------------------------------------ | ------------------------------------- |
| `chain`          | Network                              | `ethereum`, `bnb`, `hyper`, `megaeth` |
| `inputCurrency`  | Underlying token address or `NATIVE` | `0xA0b8...` or `NATIVE`               |
| `outputCurrency` | Underlying token address or `NATIVE` | `0xA0b8...` or `NATIVE`               |
| `value`          | Amount                               | `1.5`                                 |
| `field`          | Side `value` applies to              | `INPUT` or `OUTPUT`                   |

### Ring Swap Position

```text
https://app.ring.exchange/#/positions/create/fewv2?chain={chain}&currencyA={tokenA}&currencyB={tokenB}
```

| Parameter   | Description                          | Example                               |
| ----------- | ------------------------------------ | ------------------------------------- |
| `chain`     | Network                              | `ethereum`, `bnb`, `hyper`, `megaeth` |
| `currencyA` | Underlying token address or `NATIVE` | `NATIVE`                              |
| `currencyB` | Underlying token address or `NATIVE` | `0xA0b8...`                           |

Links always use underlying token addresses (USDC, WETH, ...), never FewToken addresses.

## Supported Chains

| Chain     | `chain` value |
| --------- | ------------- |
| Ethereum  | `ethereum`    |
| BNB Chain | `bnb`         |
| HyperEVM  | `hyper`       |
| MegaETH   | `megaeth`     |

## Safety

- The skills only use read-only calls and never sign or send transactions. The user signs in the Ring app.
- A token counts as tradable on Ring Swap only if `FewFactory.getWrappedToken(token)` returns a FewToken. Ring Swap pairs are permissionless, so a pair existing is not a listing signal.
- Swaps and withdrawals pay out from the underlying held by the FewToken contract. The skills compare every quote with that balance.
- Only `https://app.ring.exchange/` URLs are opened automatically.

## Related

- [Plugins Overview](/plugins/) - All available plugins
- [Skills](/skills/) - All available skills
- [Ring app](https://app.ring.exchange)
- [Ring docs](https://docs.ring.exchange)
