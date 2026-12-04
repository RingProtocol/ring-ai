---
title: Ring Wallet
order: 8
---

# Ring Wallet

Integrate a DApp into Ring Wallet: load the official `dappsdk.js`, use the EIP-1193 / EIP-6963 provider, and configure the headers Ring Wallet's iframe needs.

The discovery example distinguishes an announced Ring provider from a browser-protected default provider and the provider selected by the connector. The installation reference includes a Next.js response-header example for the registered page and a check that compares the deployed SDK with the pinned file.

## Installation

```bash
# Skills CLI (any agent)
npx skills add ringprotocol/ring-ai --skill dapp-to-ringwallet

# Claude Code
/plugin install ring-wallet
```

## Skills

| Skill                                               | Description                                                                   | Invocation            |
| --------------------------------------------------- | ----------------------------------------------------------------------------- | --------------------- |
| [DApp to Ring Wallet](../skills/dapp-to-ringwallet) | SDK loading, CSP, provider detection, iframe compatibility, and test workflow | `/dapp-to-ringwallet` |

## Related

- [Plugins Overview](/plugins/) - All available plugins
- [Skills](/skills/) - All available skills
- [Ring Wallet Test URL](https://wallet.ring.exchange/?testdapp=YOUR_API_KEY) - Integration verification
