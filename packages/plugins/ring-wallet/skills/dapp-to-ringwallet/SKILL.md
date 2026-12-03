---
name: dapp-to-ringwallet
description: Integrates a DApp into Ring Wallet by adding dappsdk.js and configuring CSP for iframe embedding.
allowed-tools: Read, Write, StrReplace, Glob, Grep, Shell, ReadLints
model: sonnet
license: MIT
metadata:
  author: ringprotocol
  version: '0.2.0'
---

# DApp to Ring Wallet Integration

A DApp in Ring Wallet runs in an iframe. Register the DApp, load the provider before the app's wallet connector starts, then verify the deployed page inside the wallet.

For a new installation, confirm the registered URL and the SDK delivery mode first. For an existing integration, start with the first failed step in the test below. Give the team the file or HTTP response to change, the expected result and the check that establishes that the fix worked.

## Register a test DApp

Send the Ring Wallet team the DApp name, public HTTPS URL and a 256×256 PNG or SVG logo URL. Use the test key (UUID) they issue to preview the registered DApp. The key is for finding the test DApp, not a signer or wallet credential.

## Load the SDK before the app bundle

Prefer a self-hosted, version-pinned copy of the official Ring Wallet SDK. Obtain `public/dappsdk.js` from the wallet project or request a supported build from the wallet team. Copy it into the DApp's public directory. A wallet-hosted SDK is also possible if the wallet operator serves it. Verify that the chosen URL returns JavaScript with HTTP 200 before configuring the DApp.

| Delivery      | Script at the top of the document head                            | CSP script source              |
| ------------- | ----------------------------------------------------------------- | ------------------------------ |
| DApp origin   | `<script src="/dappsdk.js"></script>`                             | `'self'`                       |
| Wallet origin | `<script src="https://wallet.ring.exchange/dappsdk.js"></script>` | `https://wallet.ring.exchange` |

For HTML or Vite, put the tag in `index.html` before the first app bundle. In Next.js use `next/script` with `strategy="beforeInteractive"` in the App Router root layout (`app/layout.tsx`) or the Pages Router custom document (`pages/_document.tsx`). Use the same SDK URL as the plain HTML tag, for example `<Script src="/dappsdk.js" strategy="beforeInteractive" />`. Select the entry point used by each app. After deployment, inspect the actual document and the SDK response in the browser. A component effect runs too late for connectors that discover providers during initialization.

## Allow the registered page to load in the wallet

On the final DApp HTML response, merge the chosen SDK source into the existing script policy. Preserve existing nonces, hashes and other directives. Check `script-src-elem` if it is set. Self-hosting avoids adding a third-party script origin.

Configure the DApp server, CDN or deployment headers to send this directive on the embeddable page:

```http
Content-Security-Policy: frame-ancestors 'self' https://wallet.ring.exchange
```

Use the trusted wallet origin for the chosen environment. A meta tag cannot set `frame-ancestors`. Inspect the final response after redirects for additional CSP headers: each enforced policy must permit the parent. `X-Frame-Options: DENY` blocks framing, and `SAMEORIGIN` alone blocks a cross-origin wallet. Modern browsers give enforced `frame-ancestors` precedence. If a conflicting X-Frame-Options fallback causes the refusal, remove it on the embeddable route while keeping the explicit ancestor allowlist and the protections on other pages. See [CSP Level 3](https://www.w3.org/TR/CSP3/#frame-ancestors-and-frame-options).

### Inspect the response the browser enforces

Use the Network panel on the registered page after redirects. Report-only policies do not enforce the ancestor allowlist. Inspect the full header name and value. For example, a minimal response for a self-hosted SDK and an otherwise static page could contain:

```http
Content-Security-Policy: script-src 'self'; frame-ancestors 'self' https://wallet.ring.exchange
```

For a verified wallet-hosted script, add its origin to the effective script source list. Keep the DApp's own nonce or hash policy, including the nonce on a Next.js Script if required. A second, more restrictive CSP header still applies. A working frame with a missing provider points to the SDK request, load order or connector; changing frame permissions alone cannot fix that.

## Verify provider discovery

The SDK exposes an EIP-1193 provider. In the wallet iframe it sets `window.ethereum` to its provider (`isRingWallet === true`); when opened standalone it preserves an existing injected provider, otherwise it sets its own. An installed provider by itself does not establish a connection with a wallet parent.

Use EIP-6963 discovery to support multiple wallets. Listen for `eip6963:announceProvider`, dispatch `eip6963:requestProvider` and use the provider selected by the user. The wallet SDK source announces `org.testring.ringwallet` as its RDNS. Inspect the announcement from your pinned build if identifying a provider by name. Provider metadata is self-reported.

## Test the deployed DApp

Follow the browser's load order so that a working registration or script request is distinguishable from a working connector.

| Observation in the registered preview        | Where to check                                                                                | Evidence to collect                                                                                                                                            |
| -------------------------------------------- | --------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| DApp missing from the list                   | Open `https://wallet.ring.exchange/?testdapp=YOUR_API_KEY` with the UUID issued for this DApp | Verify the name, public URL and 256×256 logo with the team. A CSP change cannot register an app.                                                               |
| DApp listed, iframe blank                    | Network panel, final **HTML document** after redirects                                        | The registered page loads under the wallet origin, and each enforced `frame-ancestors` permits it. Inspect CSP and `X-Frame-Options` from both origin and CDN. |
| Page visible, wallet missing                 | Network panel, **SDK script**, then the DApp frame's console                                  | Verify HTTP 200, JavaScript content, permitted script source and loading before the connector. A 200 HTML fallback cannot initialize the SDK.                  |
| SDK loaded, connector selects another wallet | Inspect the EIP-6963 announcement from **inside the DApp frame**                              | Check the announced provider and the provider selected by the connector. Verify that the same page opened standalone preserves an existing extension.          |

For a handoff, record the registered URL, SDK build and delivery origin, the HTML or Next.js entry point that loads it, the effective response headers, and the observed provider in embedded and standalone contexts. Mark unobserved results as pending. This lets the next developer reproduce a blank frame separately from a connector failure.

Use the read-only discovery snippet in the reference before requesting accounts. If a build announces and then throws during startup (for example at `console.dbg`), obtain a supported build and repeat the check. Once the page and provider work, use a test account to check the connect prompt, cancellation handling and chain-change events.

For framework examples see the plugin reference at `references/dapp-integration.md`.
