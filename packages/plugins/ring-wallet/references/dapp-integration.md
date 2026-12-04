# Ring Wallet — DApp Integration

**How does RingWallet run?** RingWallet is a web wallet that opens DApps in an iframe and injects `window.ethereum`, which meets [EIP-6963](https://eips.ethereum.org/EIPS/eip-6963) and [EIP-1193](https://eips.ethereum.org/EIPS/eip-1193).

## 1. Register Your DApp

Contact the Ring Wallet team to register your DApp. Provide:

- **DApp Name**
- **Logo** (256×256 PNG or SVG)
- **DApp URL** (e.g. `https://your-dapp.com`)

You will receive an **API Key** (UUID) for testing.

---

## 2. Integrate the SDK

**SDK source:** The Ring Wallet project maintains **`public/dappsdk.js`**. An individual wallet deployment may serve that asset at `/dappsdk.js`; verify the response on the intended origin. All injection and path references in code go through `src/server/dappsdk.ts`. Use a pinned SDK build from the wallet team.

### 2.1 Add `dappsdk.js` to your project

You can either **self-host** the SDK or **load it from Ring Wallet**. Self-hosting is recommended so your DApp does not depend on the wallet server at runtime.

**Option A — Self-host (recommended)**  
Copy **`public/dappsdk.js`** from the wallet project into your DApp’s static/public directory, then use `src="/dappsdk.js"` in the script tag.

| Framework   | Location                    |
| ----------- | --------------------------- |
| Plain HTML  | Same directory as your HTML |
| React (CRA) | `public/dappsdk.js`         |
| Next.js     | `public/dappsdk.js`         |
| Vue (Vite)  | `public/dappsdk.js`         |

**Option B — Load from Ring Wallet**  
Use the script URL from the wallet host (e.g. `https://wallet.ring.exchange/dappsdk.js`). Check that the URL serves JavaScript with HTTP 200 before relying on it. Allow the verified origin in CSP (see §2.3).

### 2.2 Add the script tag

**If self-hosting**, add the following `<script>` tag to the **top of `<head>`**, **before** your application bundle:

```html
<head>
  <script src="/dappsdk.js"></script>
  <!-- your app scripts below -->
</head>
```

**If loading from Ring Wallet**, use the full URL (replace with your actual Ring Wallet host if different):

```html
<head>
  <script src="https://wallet.ring.exchange/dappsdk.js"></script>
  <!-- your app scripts below -->
</head>
```

**Next.js (App Router)** — `app/layout.tsx` (use the full Ring Wallet URL if you chose Option B):

```tsx
import Script from 'next/script';
import type { ReactNode } from 'react';

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html>
      <head>
        <Script src="/dappsdk.js" strategy="beforeInteractive" />
      </head>
      <body>{children}</body>
    </html>
  );
}
```

**Next.js (Pages Router)** — `pages/_document.tsx`:

```tsx
import Script from 'next/script';
import { Html, Head, Main, NextScript } from 'next/document';

export default function Document() {
  return (
    <Html>
      <Head>
        <Script src="/dappsdk.js" strategy="beforeInteractive" />
      </Head>
      <body>
        <Main />
        <NextScript />
      </body>
    </Html>
  );
}
```

### 2.3 Allow CSP (if applicable)

If your DApp uses `Content-Security-Policy` headers or meta tags, make sure the policy allows the SDK script to run. Add the following to your `script-src` directive:

```text
script-src 'self';
```

Or if you reference the SDK from a CDN:

```text
script-src 'self' https://wallet.ring.exchange
```

To reproduce a framing failure, inspect the final public DApp URL using a GET, including any redirects:

```sh
curl --silent --show-error --location --dump-header - --output /dev/null "$DAPP_URL" |
  grep -Ei '^(HTTP/|content-type:|content-security-policy(-report-only)?:|x-frame-options:)'
```

Use the headers on the actual document response. A `Content-Security-Policy-Report-Only` header reports violations but does not grant framing permission or override X-Frame-Options. Use an enforced ancestor policy on the intended route. Test the SDK source URL separately. Set `SDK_URL` to the actual deployed script and compare its body with the release file, whether it is self-hosted or wallet-hosted:

```sh
curl --fail --silent --show-error --location --output served-dappsdk.js "$SDK_URL" &&
  cmp served-dappsdk.js public/dappsdk.js
```

A successful comparison verifies delivery of those bytes. If you see 404 or a 200 HTML fallback, correct the URL or deploy the pinned script under your own origin. Then inspect the browser's script-policy errors and verify provider discovery.

In Next.js inspect the preview's final HTML response as well as the root layout or custom document. A page served through a CDN can have additional headers. In a nonce-based setup, carry the request's nonce onto the SDK Script and preserve it for the framework's own scripts. A hosted URL which returns an HTML fallback or an HTTP error cannot provide a wallet; use the verified local build before debugging connector selection.

These snippets show the SDK source only. Preserve any nonces or hashes required by the app. Send an enforced HTTP `frame-ancestors` policy on the DApp page as described below.

For a Next.js app that sets headers in `next.config.mjs`, the example below adds the ancestor policy to one public page. Replace the path with the pathname registered with the wallet team. If middleware or the CDN already emits CSP, merge the directive into that existing policy at its source. Keep the effective script policy compatible with the SDK and the Next.js loader.

```js
export default {
  async headers() {
    return [
      {
        source: '/wallet-preview',
        headers: [
          {
            key: 'Content-Security-Policy',
            value: "frame-ancestors 'self' https://wallet.ring.exchange",
          },
        ],
      },
    ];
  },
};
```

### 2.4 What the SDK Injects

The SDK uses two standard Ethereum interfaces:

**`window.ethereum` (EIP-1193)**

The SDK sets `window.ethereum` to a Ring Wallet provider with an extra property `isRingWallet = true` for identification.

- **When running inside Ring Wallet's iframe** — the SDK tries to replace an existing default provider. If a browser extension locked the property against both replacement and assignment, it stays the default. The Ring announcement still exposes the provider for explicit wallet selection.
- **When loaded as a standalone page** (DApp opened directly in the browser, not in the wallet iframe) — the SDK only injects if `window.ethereum` is not already set, so it does not conflict with MetaMask or other extensions in the user's normal browser session.

```javascript
window.ethereum; // EIP-1193 Provider
window.ethereum?.isRingWallet === true; // Is Ring the current default?
```

**EIP-6963 Provider Discovery**

The SDK announces Ring Wallet via EIP-6963. Discovery-enabled connectors in wagmi and RainbowKit can subscribe to that event.

| Field  | Value                       |
| ------ | --------------------------- |
| `name` | `"Ring Wallet"`             |
| `rdns` | `"org.testring.ringwallet"` |

To inspect discovery without connecting an account, select the **DApp frame** in DevTools and run this probe. It requests fresh announcements after installing the listener. A connector can use the selected EIP-1193 provider even if another provider occupies `window.ethereum`.

```javascript
function inspectProvider({ detail: { info, provider } }) {
  console.table({
    name: info.name,
    rdns: info.rdns,
    ringFlag: provider.isRingWallet === true,
    selectedAsDefault: window.ethereum === provider,
    embedded: window.self !== window.top,
  });
}
window.addEventListener('eip6963:announceProvider', inspectProvider);
window.dispatchEvent(new Event('eip6963:requestProvider'));
window.removeEventListener('eip6963:announceProvider', inspectProvider);
```

The fixed Ring SDK announces synchronously in response to this event. In a wallet iframe, compare the announced provider with the default. If they differ, inspect `Object.getOwnPropertyDescriptor(window, 'ethereum')` and the connector’s selected provider before changing any headers. On a standalone page with an existing extension, Ring can announce while the extension remains the default. Match the expected RDNS to the actual SDK build and use wallet selection for user consent. Self-reported metadata cannot authenticate a wallet origin.

### 2.5 Check the connector

After the SDK loads, compare the EIP-1193 provider selected by the connector with the provider in the EIP-6963 announcement. A connector initialized too early, or one that remembers a previous extension, can still select the wrong wallet. Run the probe in the registered iframe and then in a standalone tab. Check the announcement, the default provider and the connector selection separately before requesting accounts. The probe above records the browser default. To check the connector, pass the EIP-1193 provider already returned by the active connector to this read-only probe in the DApp frame:

```javascript
function inspectConnectorProvider(selectedProvider) {
  const announcements = [];
  const collect = ({ detail: { info, provider } }) => {
    announcements.push({
      rdns: info.rdns,
      browserDefault: provider === window.ethereum,
      connectorSelected: provider === selectedProvider,
    });
  };
  window.addEventListener('eip6963:announceProvider', collect);
  try {
    window.dispatchEvent(new Event('eip6963:requestProvider'));
  } finally {
    window.removeEventListener('eip6963:announceProvider', collect);
  }
  return announcements;
}
```

The identity comparison requires the connector’s underlying provider object. A client wrapper or an unconnected connector cannot establish a match. This synchronous probe covers the pinned Ring SDK's immediate announcement.

### 2.6 X-Frame-Options (allow iframe embedding)

Send `Content-Security-Policy: frame-ancestors 'self' https://wallet.ring.exchange` on the DApp HTML response. Modern browsers honor the enforced ancestor policy over X-Frame-Options. Without an effective ancestor policy, `X-Frame-Options: DENY` blocks all frames and `SAMEORIGIN` blocks a cross-origin wallet. Inspect all headers emitted by the origin and CDN. If necessary, remove the conflicting fallback on the intended route and retain the wallet-origin allowlist.

## 3. Test

Open Ring Wallet with your API Key in the URL:

```text
https://wallet.ring.exchange/?testdapp=YOUR_API_KEY
```

For example:

```text
http://localhost:3000/?testdapp=a3f2b1c8-9d4e-4f5a-b6c7-1234567890ab
```

Your DApp will appear in the DApp list even while in review. Click it to verify:

- [ ] Wallet connect dialog appears
- [ ] Transactions trigger the confirmation dialog
- [ ] Signature requests work
- [ ] Rejecting a request returns an error to your DApp

Once verified, notify the Ring Wallet team to set your DApp to **active**.
