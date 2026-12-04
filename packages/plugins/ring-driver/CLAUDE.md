# CLAUDE.md - ring-driver Plugin

## Overview

This plugin plans Ring Swap swaps and liquidity positions, checks Ring Swap liquidity with read-only on-chain calls, and generates deep links that open in the Ring app (`https://app.ring.exchange`) with parameters filled in. The user reviews and signs in the app; the skills never sign or send transactions.

## Plugin Components

### Skills (./skills/)

- **swap-planner**: Swap planning, Ring Swap liquidity check and estimate, swap deep link
- **liquidity-planner**: Ring Swap (full-range, 0.30% fee) position planning, pool share, historical fee estimate, impermanent loss, position deep link

Use the shared network table for unsupported-chain choices. For funded pools, map both wrapper addresses to the observed reserve order and verify positive LP supply from the same block before sizing. Opening liquidity deposits require confirmed amounts and a fresh pair check before sharing a creation link.

### Shared References (./references/)

- **chains.md**: Chains with Ring Swap deployments, `chain` URL values, RPC URLs, contracts, token tables, read-only call templates

## Deep Link URL Structures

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

Existing position: `https://app.ring.exchange/#/positions/fewv2/{chain}/{pairAddress}`.

Show the full link with underlying token addresses. For a missing or unseeded pair, confirm the initial price before producing the link. Funded pools use their reserve ratio.

`app.ring.exchange` is served with hash routing (`isBrowserRouterEnabled()` in the Ring interface's `apps/web/src/utils/env.ts` enables path routing only for the `ring.exchange` hostname). Links without `/#/` open the default page and drop every parameter. Route definitions live in `apps/web/src/pages/RouteDefinitions.tsx`. Re-test the links in a browser after any change to either file.

## Safety Rules

- Treat a token as tradable on Ring Swap only if `FewFactory.getWrappedToken(token)` returns a non-zero FewToken. Treat a pair as a Ring Swap pool only if both of its FewTokens came from that call.
- Compare every quoted output with the underlying held by the output FewToken (`underlying.balanceOf(fewToken)`). Swaps and withdrawals pay out from that balance, and router quotes do not check it.
- Validate addresses, chain values, and amounts before any shell command or URL.
- Label web-discovered tokens as unverified and require explicit confirmation.
- Use only read-only calls (`cast call`, `cast logs`, `eth_call`). Never use `cast send` or any signing command.
- Open only `https://app.ring.exchange/` URLs. `.claude/hooks/validate-open-url.sh` enforces this.

## File Structure

```text
ring-driver/
├── .claude-plugin/
│   └── plugin.json
├── references/
│   └── chains.md
├── skills/
│   ├── swap-planner/
│   │   ├── SKILL.md
│   │   └── references/
│   │       └── data-providers.md
│   └── liquidity-planner/
│       └── SKILL.md
├── project.json
├── package.json
├── AGENTS.md
├── CLAUDE.md
└── README.md
```

## Maintenance

- Bump `.claude-plugin/plugin.json` on every change and update `docs/skills/*.md` and `docs/plugins/ring-driver.md`.
- Token tables come from the Ring Swap deployment manifest; re-verify each entry with `FewFactory.getWrappedToken` and `decimals()` before editing.
