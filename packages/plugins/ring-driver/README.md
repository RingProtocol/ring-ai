# ring-driver

Plan Ring Swap swaps and liquidity positions, check Ring Swap liquidity on-chain, and open the result in the Ring app with parameters filled in.

## Overview

The skills research and plan; the user executes. Each plan ends with a deep link to `https://app.ring.exchange`, where the user reviews the final quote and signs. The skills only use read-only on-chain calls and never handle keys or send transactions.

## Installation

```bash
# Skills CLI (any agent)
npx skills add https://github.com/RingProtocol/ring-ai/tree/main/packages/plugins/ring-driver --skill swap-planner
npx skills add https://github.com/RingProtocol/ring-ai/tree/main/packages/plugins/ring-driver --skill liquidity-planner

# Claude Code
/plugin marketplace add ringprotocol/ring-ai
/plugin install ring-driver
```

## Skills

### swap-planner

- Gathers the swap (tokens, amount, chain)
- Checks whether Ring Swap can trade the pair and estimates the output from the Ring Swap Router
- Generates a swap deep link

**Trigger phrases**: "swap ETH for USDC on Ring", "how much USDC would I get on Ring", "open a Ring swap link"

### liquidity-planner

- Checks the Ring Swap pair on-chain (or warns that the first deposit sets the price)
- Computes the matching deposit amount, pool share, historical fee APR, and impermanent loss scenarios
- Generates a Ring Swap position deep link

**Trigger phrases**: "provide liquidity on Ring", "add liquidity to the Ring ETH/USDC pool", "Ring Swap LP returns"

## Supported Chains

Ethereum, BNB Chain, HyperEVM, and MegaETH: the chains with Ring Swap deployments. See `references/chains.md`.

## License

MIT
