---
name: swap-integration
description: Integrate Ring Swap (Ring Protocol's FewToken AMM) into apps, scripts, AI agents, and smart contracts. Use when the user asks to "swap on Ring", "integrate Ring Swap", "route through Ring", "use the Ring Swap Router", "swap with FewTokens", "use fwWETH", "use the Ring v2 SDK", or wants Ring liquidity in a frontend, backend, bot, or Solidity contract.
allowed-tools: Read, Write, Edit, Glob, Grep, Bash(npm:*), Bash(npx:*), Bash(yarn:*), Bash(curl:*), Bash(cast:*), WebFetch, Task(subagent_type:swap-integration-expert)
model: opus
license: MIT
metadata:
  author: ring
  version: '2.0.0'
---

# Ring Swap Integration

Integrate swaps against Ring Swap liquidity from frontends, backends, AI agents, and smart contracts.

Ring Swap is a Uniswap V2-compatible constant-product AMM with a 0.30% fee. Its pairs hold **FewTokens**: 1:1 wrappers of standard ERC-20 tokens created by Ring's `FewFactory`. Users trade the underlying tokens (USDC, WETH, ...); routers wrap the input into its FewToken, swap through FewToken pairs, and unwrap the output.

Source of truth: [Ring docs](https://docs.ring.exchange) and [docs.ring.exchange/llms.txt](https://docs.ring.exchange/llms.txt). If anything below conflicts with on-chain reads, trust the chain and stop.

## Choose an Integration Path

Before giving an implementation, identify what the caller wants the route to guarantee. A direct Ring Swap Router call executes against the Ring pairs in the verified path and reverts if its minimum output cannot be met. An aggregator can choose another venue. State the selected path and how it satisfies the caller's execution requirement alongside the example.

| You are building...                                                 | Use                                                                                                | Why                                                                           |
| ------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------- |
| An agent or app that wants the best price across venues             | An aggregator that already routes Ring Swap (see [Aggregators](#aggregators-that-route-ring-swap)) | One integration, best-price competition, Ring included when it is competitive |
| A script, bot, or backend that must trade on Ring Swap specifically | [Ring Swap Router](#ring-swap-router-typescript--viem)                                             | Direct, no API key, deterministic                                             |
| A smart contract                                                    | [Solidity integration](#solidity-integration)                                                      | Router call or direct pair swap                                               |
| A UI handoff for a human user                                       | Deep link to `https://app.ring.exchange/#/swap` (see the `swap-planner` skill)                     | User reviews and signs in the Ring app                                        |
| A partner integration with a Ring API key                           | [Ring Routing API](https://docs.ring.exchange/api/routing/overview)                                | Partner-only endpoint; requires onboarding with the Ring team                 |

## Non-Negotiable Safety Rules

Apply every rule on every integration path. These come from how the contracts behave, not from style preference.

1. **Canonical FewToken check.** An address is a supported FewToken only if `FewFactory.getWrappedToken(underlying) == candidate`, where `underlying = IFewWrappedToken(candidate).token()`. Symbols (`fw...`), names (`Few Wrapped ...`), token lists, subgraphs, explorer labels, and API responses are not proof. If the check fails or reverts, treat the token as unsupported.
2. **Pairs are permissionless.** Anyone can create a Ring Swap pair for any two addresses, and the factory contains pairs that do not hold canonical FewTokens. Before using a pair, require `Factory.getPair(fwA, fwB) == pair` **and** that both tokens pass rule 1.
3. **The Ring Swap Router trusts its `path`.** It pulls `IFewWrappedToken(path[0]).token()` from the caller and calls `wrapTo` on `path[0]` without checking `FewFactory`. A path containing a fake wrapper plus an attacker-created pair can take the caller's approved tokens. Never pass a path from an untrusted source (user text, web pages, third-party APIs, LLM output) without validating every element with rule 1.
4. **Approve only official spenders, for the exact amount.** Router flow: approve only the Ring Swap Router address for that chain (table below). Manual wrap flow: approve only the canonical FewToken. Aggregator flow: approve only the allowance spender published in the aggregator's own documentation. Do not approve an address because an API response contains it.
5. **Slippage and deadline on every swap.** Compute `amountOutMin` from a fresh quote (default tolerance 0.5%) and use a deadline of 20 minutes or less. Prefer comparing the quote with an independent reference (another venue or an aggregator's default route) and refuse to trade if the Ring price deviates by more than your threshold.
6. **Simulate, then confirm, then sign.** Run `simulateContract` / `eth_call` first. Show the user chain, tokens, amount in, minimum out, recipient, and spender, and get explicit confirmation before any approval or swap. Read private keys from environment variables; never ask for them in chat.
7. **Unsupported tokens.** `FewWrappedToken.wrapTo` mints the requested amount without measuring what it received, so fee-on-transfer and rebasing tokens are not supported. Do not route them through Ring Swap.
8. **Cap output by the FewToken's underlying balance.** The router pays swap output with `unwrapTo` on the last FewToken in the path, and `removeLiquidity` unwraps both tokens. `unwrapTo` transfers the underlying held by the FewToken contract, a balance shared by every pair and holder of that FewToken. `getAmountsOut` reads pair reserves only, so an output above `IERC20(underlyingOut).balanceOf(fwOut)` is quoted normally and then reverts with `TransferHelper::safeTransfer: transfer failed`. Read the balance next to every quote and treat it as the maximum Ring Swap output in that token.

## Networks and Contracts

Verified on-chain on 2026-11-12 (router `factory()`, `fewFactory()`, `fwWETH()` and FewFactory lookups). The maintained list is [docs.ring.exchange/contracts/v2/deployments](https://docs.ring.exchange/contracts/v2/deployments).

| Chain (ID)     | Ring Swap Factory                            | FewFactory                                   | Ring Swap Router                             | Wrapped native → FewToken                                                                         |
| -------------- | -------------------------------------------- | -------------------------------------------- | -------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| Ethereum (1)   | `0xeb2A625B704d73e82946D8d026E1F588Eed06416` | `0x7D86394139bf1122E82FDF45Bb4e3b038A4464DD` | `0x39d1d8fcC5E6EEAf567Bce4e29B94fec956D3519` | WETH `0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2` → `0xa250CC729Bb3323e7933022a67B52200fE354767`  |
| BNB Chain (56) | `0x4De602A30Ad7fEf8223dcf67A9fB704324C4dd9B` | `0xEeE400Eabfba8F60f4e6B351D8577394BeB972CD` | `0x20504f37A95eF80e3FC7476c4801fb39AaE6bAd0` | WBNB `0xbb4CdB9CBd36B01bD1cBaEBF2De08d9173bc095c` → `0x7f0172b75d3823D8aF04feE3A3f6a14aBD68EFE1`  |
| HyperEVM (999) | `0x4AfC2e4cA0844ad153B090dc32e207c1DD74a8E4` | `0x6B65ed7315274eB9EF06A48132EB04D808700b86` | `0x701D1d675415efA2d2429fB122ccC6dD4FCcA959` | WHYPE `0x5555555555555555555555555555555555555555` → `0x9e1148bC3665a9f7C35F313d89c0432c34928AEf` |
| MegaETH (4326) | `0x47C436602d2598d0ef4b50888F29a528B6Bccc95` | `0x6AE74eC9D067C734060FC5edB66fC6D48682970E` | `0x88a9A29FA981721C04fdC367ab7e3C83A4C65db9` | WETH `0x4200000000000000000000000000000000000006` → `0x65c46c31E340D6C546309733CF50Ef4d150094C4`  |

Select the deployment **by chain and execution flow** before giving an address. The table above is for the direct FewToken-aware Ring Swap Router. Set `RING_CHAIN_ID` to the intended chain and `RPC_URL` to its trusted endpoint. When the chain is missing, ask the caller to choose one before producing a spender or an executable route.

| Flow                                 | Registry entry and checks                                                                                                                                                                                                                                                                          |
| ------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Direct underlying-token swap         | Pin `ringSwapRouter` for the selected chain. Read its code, `factory()` and `fewFactory()` and compare both with that chain's registry entries. For native routes also check `WETH()` and `fwWETH()` against the chain’s wrapped-native entries.                                                   |
| V2-compatible pair-token integration | Use the Ring-deployed `UniswapV2Router02` only when the integration calls that ABI. Verify its code and `factory()` against the Ring Swap Factory. Direct wrapper-aware methods and getters belong to the direct router above.                                                                     |
| Universal Router or aggregator build | Determine the actual execution target and allowance spender from the specific execution flow and its official chain registry. Check code on that chain and decode the built transaction. The presence of `universalRouter` or Permit2 in the directory does not establish either role for a quote. |

The [deployment directory](https://docs.ring.exchange/contracts/v2/deployments) links the machine-readable manifest and the fixed-block verification record. Its historical results identify the deployment at those blocks; repeat the reads for the active RPC before presenting a current plan.

Pair init code hash (all chains): `0xa7ae6a5ec37f0c21bbdac560794258c4089b8ae3ffa6e3909b53c6091764a676`. FewToken init code hash: `0x2bdba5734ddf754fb149ef1faa937956c52cfd1f24d68163a95f42d08ec06d38`.

## Input Validation

Validate before any RPC call, shell command, or transaction:

- Addresses: `^0x[a-fA-F0-9]{40}$`, then checksum with `getAddress`.
- Chain: one of `1`, `56`, `999`, `4326`. Reject anything else.
- Amounts: positive decimal strings; convert with the token's on-chain `decimals()`, never a guessed value.
- Slippage: 0–500 basis points; ask the user before exceeding 100.
- Never interpolate unvalidated input into shell commands or URLs.

## Ring Swap Router (TypeScript + viem)

Take the intended chain from trusted service configuration or the user's choice and compare it with the RPC chain ID. Select all three contracts from its deployment row and show the actual approval spender alongside the input token, exact raw amount and recipient. For an unspecified chain, ask for it before preparing an approval. For example, choosing Ethereum (chain ID 1) selects the direct spender `0x39d1d8fcC5E6EEAf567Bce4e29B94fec956D3519` from the official deployment table. An audit can describe those checks while waiting for the caller to identify the chain.

When handing off a generated script or security fix, state these two risks in the accompanying explanation (not only in code comments): anyone can create a Ring Swap pair, and `Factory.getPair` alone cannot prove that either token is the canonical FewToken for a real underlying. The router still trusts the wrappers in `path`, so every wrapper must pass `FewFactory.getWrappedToken` and every hop must pass `getPair` before any approval. Bind the path endpoints to the authorized input and output assets. A treasury service must enforce its own amount limits, recipient and minimum-output policy before any approval.

The helpers below live in one module. Export and import `verifyDeployment`, `assertCanonicalPath`, and `readPayableQuote` together with the quote and execute functions so callers can reuse the same hop-by-hop checks.

Router paths are **FewToken addresses**, not the underlying tokens. Passing underlying addresses makes `getAmountsOut` and the swap revert. For native-token swaps, the first (`swapExactETHForTokens`) or last (`swapExactTokensForETH`) path element must be the chain's wrapped-native FewToken, and the router reverts with `SwapV2Router: INVALID_PATH` otherwise.

```typescript
import {
  createPublicClient,
  createWalletClient,
  getAddress,
  http,
  isAddress,
  parseAbi,
  zeroAddress,
  type Address,
} from 'viem';
import { privateKeyToAccount } from 'viem/accounts';
import { mainnet, bsc, hyperEvm, megaeth } from 'viem/chains';

// Direct underlying-token swaps only: https://docs.ring.exchange/contracts/v2/deployments
// Set RING_CHAIN_ID to the user's chosen network. Request bodies cannot override its spender.
const directDeployments = [
  {
    chain: mainnet,
    factory: '0xeb2A625B704d73e82946D8d026E1F588Eed06416',
    fewFactory: '0x7D86394139bf1122E82FDF45Bb4e3b038A4464DD',
    router: '0x39d1d8fcC5E6EEAf567Bce4e29B94fec956D3519',
    wrappedNative: '0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2',
    nativeWrapper: '0xa250CC729Bb3323e7933022a67B52200fE354767',
  },
  {
    chain: bsc,
    factory: '0x4De602A30Ad7fEf8223dcf67A9fB704324C4dd9B',
    fewFactory: '0xEeE400Eabfba8F60f4e6B351D8577394BeB972CD',
    router: '0x20504f37A95eF80e3FC7476c4801fb39AaE6bAd0',
    wrappedNative: '0xbb4CdB9CBd36B01bD1cBaEBF2De08d9173bc095c',
    nativeWrapper: '0x7f0172b75d3823D8aF04feE3A3f6a14aBD68EFE1',
  },
  {
    chain: hyperEvm,
    factory: '0x4AfC2e4cA0844ad153B090dc32e207c1DD74a8E4',
    fewFactory: '0x6B65ed7315274eB9EF06A48132EB04D808700b86',
    router: '0x701D1d675415efA2d2429fB122ccC6dD4FCcA959',
    wrappedNative: '0x5555555555555555555555555555555555555555',
    nativeWrapper: '0x9e1148bC3665a9f7C35F313d89c0432c34928AEf',
  },
  {
    chain: megaeth,
    factory: '0x47C436602d2598d0ef4b50888F29a528B6Bccc95',
    fewFactory: '0x6AE74eC9D067C734060FC5edB66fC6D48682970E',
    router: '0x88a9A29FA981721C04fdC367ab7e3C83A4C65db9',
    wrappedNative: '0x4200000000000000000000000000000000000006',
    nativeWrapper: '0x65c46c31E340D6C546309733CF50Ef4d150094C4',
  },
] as const;

function selectDeployment(chainId: string | undefined) {
  const entry = directDeployments.find(({ chain }) => String(chain.id) === chainId);
  if (!entry) throw new Error('Select a supported Ring chain before preparing a swap');
  return entry;
}
const RING = selectDeployment(process.env.RING_CHAIN_ID);

const fewFactoryAbi = parseAbi([
  'function getWrappedToken(address originalToken) view returns (address)',
]);
const fewTokenAbi = parseAbi(['function token() view returns (address)']);
const factoryAbi = parseAbi([
  'function getPair(address tokenA, address tokenB) view returns (address)',
]);
const erc20Abi = parseAbi([
  'function allowance(address owner, address spender) view returns (uint256)',
  'function approve(address spender, uint256 amount)', // Some ERC-20s return no approval data.
  'function balanceOf(address account) view returns (uint256)',
]);
const routerAbi = parseAbi([
  'function factory() view returns (address)',
  'function fewFactory() view returns (address)',
  'function WETH() view returns (address)',
  'function fwWETH() view returns (address)',
  'function getAmountsOut(uint256 amountIn, address[] path) view returns (uint256[] amounts)',
  'function swapExactTokensForTokens(uint256 amountIn, uint256 amountOutMin, address[] path, address to, uint256 deadline) returns (uint256[] amounts)',
  'function swapExactETHForTokens(uint256 amountOutMin, address[] path, address to, uint256 deadline) payable returns (uint256[] amounts)',
  'function swapExactTokensForETH(uint256 amountIn, uint256 amountOutMin, address[] path, address to, uint256 deadline) returns (uint256[] amounts)',
]);

const rpcUrl = process.env.RPC_URL;
if (!rpcUrl) throw new Error('Configure a trusted RPC endpoint for the selected chain');
const publicClient = createPublicClient({
  chain: RING.chain,
  transport: http(rpcUrl),
});

async function checkRpcChain() {
  if ((await publicClient.getChainId()) !== RING.chain.id) throw new Error('Wrong RPC chain');
}

async function requireCode(addresses: readonly Address[], blockNumber: bigint) {
  for (const address of addresses) {
    const code = await publicClient.getCode({ address, blockNumber });
    if (!code || code === '0x') throw new Error(`Missing deployment code at ${address}`);
  }
}

// The registry identifies the trusted router. Its getters cross-check the selected factories.
export async function verifyDeployment(atBlock?: bigint) {
  await checkRpcChain();
  const blockNumber = atBlock ?? (await publicClient.getBlockNumber());
  await requireCode([RING.router, RING.factory, RING.fewFactory], blockNumber);
  const [factory, fewFactory] = await Promise.all([
    publicClient.readContract({
      address: RING.router,
      abi: routerAbi,
      blockNumber,
      functionName: 'factory',
    }),
    publicClient.readContract({
      address: RING.router,
      abi: routerAbi,
      blockNumber,
      functionName: 'fewFactory',
    }),
  ]);
  if (
    getAddress(factory) !== getAddress(RING.factory) ||
    getAddress(fewFactory) !== getAddress(RING.fewFactory)
  ) {
    throw new Error('Router factories do not match the deployment registry');
  }
  return blockNumber;
}

/** Canonical FewToken for an underlying ERC-20; throws if none exists. */
export async function canonicalFewToken(
  underlying: Address,
  blockNumber?: bigint
): Promise<Address> {
  const fw = await publicClient.readContract({
    address: RING.fewFactory,
    abi: fewFactoryAbi,
    blockNumber,
    functionName: 'getWrappedToken',
    args: [underlying],
  });
  if (fw === zeroAddress) throw new Error(`No canonical FewToken for ${underlying}`);
  return fw;
}

/** Validate a FewToken address that came from somewhere else; returns its underlying. */
export async function assertCanonicalFewToken(
  candidate: Address,
  blockNumber?: bigint
): Promise<Address> {
  const underlying = await publicClient.readContract({
    address: candidate,
    abi: fewTokenAbi,
    blockNumber,
    functionName: 'token',
  });
  if (getAddress(await canonicalFewToken(underlying, blockNumber)) !== getAddress(candidate)) {
    throw new Error(`${candidate} is not the canonical FewToken for ${underlying}`);
  }
  return underlying;
}

// token() identifies the underlying the candidate claims. getWrappedToken(underlying)
// authenticates the candidate because the direct router itself trusts the supplied path.
// getPair authenticates the pool for each adjacent pair. Anyone can create a pair, so
// registration alone cannot establish the identity of either wrapper.
export async function assertCanonicalPath(
  path: readonly Address[],
  reportedPools?: readonly Address[],
  blockNumber?: bigint,
  endpoints?: readonly [Address, Address]
): Promise<void> {
  if (path.length < 2) throw new Error('Path needs at least two FewTokens');
  if (reportedPools && reportedPools.length !== path.length - 1)
    throw new Error('Incomplete pool list');
  for (const [index, wrapper] of path.entries()) {
    const underlying = await assertCanonicalFewToken(wrapper, blockNumber);
    if (endpoints) {
      if (index === 0 && getAddress(underlying) !== getAddress(endpoints[0]))
        throw new Error('Input endpoint differs from confirmed asset');
      if (index === path.length - 1 && getAddress(underlying) !== getAddress(endpoints[1]))
        throw new Error('Output endpoint differs from confirmed asset');
    }
  }
  for (let i = 0; i < path.length - 1; i++) {
    const pair = await publicClient.readContract({
      address: RING.factory,
      abi: factoryAbi,
      blockNumber,
      functionName: 'getPair',
      args: [path[i], path[i + 1]],
    });
    if (pair === zeroAddress) throw new Error(`No Ring Swap pair for ${path[i]} / ${path[i + 1]}`);
    if (reportedPools && getAddress(reportedPools[i]) !== getAddress(pair)) {
      throw new Error('Quoted pool is not the registered Ring pair');
    }
  }
}

// Parse the aggregator's JSON before accepting any Ring participation claim.
function legAddresses(values: unknown): Address[] {
  if (!Array.isArray(values)) throw new Error('Expected an array of leg addresses');
  return Array.from(values, (value: unknown) => {
    if (typeof value !== 'string' || !isAddress(value) || value === zeroAddress)
      throw new Error('Invalid leg address');
    return getAddress(value);
  });
}

export async function verifyRingV2Leg(
  underlyingAssets: unknown,
  quotedPools: unknown,
  legEndpoints?: readonly [Address, Address]
) {
  const underlyings = legAddresses(underlyingAssets);
  const reportedPools = legAddresses(quotedPools);
  if (underlyings.length < 2 || reportedPools.length !== underlyings.length - 1)
    throw new Error('Incomplete pool list');
  await checkRpcChain();
  const blockNumber = await publicClient.getBlockNumber();
  await requireCode([RING.factory, RING.fewFactory], blockNumber);
  const path = await Promise.all(underlyings.map((token) => canonicalFewToken(token, blockNumber)));
  await assertCanonicalPath(path, reportedPools, blockNumber, legEndpoints);
  return path;
}

// getAmountsOut reads reserves. The router then redeems the full output from the wrapper.
export async function readPayableQuote(
  tokenOut: Address,
  path: readonly Address[],
  amountIn: bigint,
  blockNumber: bigint
) {
  const amounts = await publicClient.readContract({
    address: RING.router,
    abi: routerAbi,
    blockNumber,
    functionName: 'getAmountsOut',
    args: [amountIn, path],
  });
  const quotedOut = amounts[amounts.length - 1];
  // Rule 8: the output is paid from the underlying held by the output FewToken.
  const payable = await publicClient.readContract({
    address: tokenOut,
    abi: erc20Abi,
    blockNumber,
    functionName: 'balanceOf',
    args: [path[path.length - 1]],
  });
  if (quotedOut > payable)
    throw new Error(`Ring Swap can pay at most ${payable} of ${tokenOut} right now`);
  return quotedOut;
}

type NativeSide = 'in' | 'out' | 'none';

async function checkNativeSide(
  side: NativeSide,
  tokenIn: Address,
  tokenOut: Address,
  path: readonly Address[],
  blockNumber: bigint
) {
  if (side === 'none') return;
  if (side !== 'in' && side !== 'out') throw new Error('Invalid native side');
  const [wrapped, wrapper] = await Promise.all([
    publicClient.readContract({
      address: RING.router,
      abi: routerAbi,
      functionName: 'WETH',
      blockNumber,
    }),
    publicClient.readContract({
      address: RING.router,
      abi: routerAbi,
      functionName: 'fwWETH',
      blockNumber,
    }),
  ]);
  const token = side === 'in' ? tokenIn : tokenOut;
  const end = side === 'in' ? path[0] : path[path.length - 1];
  if (
    getAddress(wrapped) !== getAddress(RING.wrappedNative) ||
    getAddress(token) !== getAddress(wrapped) ||
    getAddress(wrapper) !== getAddress(RING.nativeWrapper) ||
    getAddress(end) !== getAddress(wrapper)
  )
    throw new Error('Native endpoint differs from the selected deployment');
}

/** Quote an exact-input swap between two underlying tokens through a direct pair. */
export async function quoteExactIn(
  tokenIn: Address,
  tokenOut: Address,
  amountIn: bigint,
  slippageBps: bigint,
  recipient: Address,
  requestedMinOut: bigint = 0n, // Optional absolute floor, in raw output-token units.
  nativeSide: NativeSide = 'none'
) {
  if (amountIn <= 0n) throw new Error('amountIn must be positive');
  if (slippageBps < 0n || slippageBps > 500n) throw new Error('slippageBps must be 0-500');
  if (requestedMinOut < 0n) throw new Error('Minimum output cannot be negative');
  if (getAddress(recipient) === zeroAddress) throw new Error('Invalid recipient');
  const blockNumber = await verifyDeployment();
  const path = [
    await canonicalFewToken(tokenIn, blockNumber),
    await canonicalFewToken(tokenOut, blockNumber),
  ];
  await assertCanonicalPath(path, undefined, blockNumber, [tokenIn, tokenOut]);
  await checkNativeSide(nativeSide, tokenIn, tokenOut, path, blockNumber);
  const quotedOut = await readPayableQuote(tokenOut, path, amountIn, blockNumber);
  if (requestedMinOut > quotedOut) throw new Error('Quote below requested minimum');
  const slippageFloor = (quotedOut * (10_000n - slippageBps)) / 10_000n;
  const amountOutMin = requestedMinOut > slippageFloor ? requestedMinOut : slippageFloor;
  if (amountOutMin === 0n) throw new Error('Minimum output rounds to zero');
  return {
    blockNumber,
    chainId: RING.chain.id,
    router: RING.router,
    path,
    quotedOut,
    amountIn,
    tokenIn,
    tokenOut,
    nativeSide,
    recipient: getAddress(recipient),
    amountOutMin,
    deadline: BigInt(Math.floor(Date.now() / 1000) + 20 * 60),
  };
}

type ConfirmedQuote = Awaited<ReturnType<typeof quoteExactIn>>;

async function checkConfirmedQuote(quote: ConfirmedQuote, minedAt?: bigint, recipient?: Address) {
  // Use the current mined block, including after a receipt. A lagging RPC cannot validate it.
  const block = await publicClient.getBlock({ blockTag: 'latest' });
  if (minedAt !== undefined && block.number < minedAt)
    throw new Error('RPC head is behind the approval receipt');
  if (quote.deadline <= block.timestamp || quote.deadline <= BigInt(Math.floor(Date.now() / 1000)))
    throw new Error('Quote expired');
  if (getAddress(quote.recipient) === zeroAddress) throw new Error('Invalid recipient');
  if (recipient !== undefined && getAddress(recipient) !== getAddress(quote.recipient))
    throw new Error('Recipient differs from the confirmed quote');
  await verifyDeployment(block.number);
  await assertCanonicalPath(quote.path, undefined, block.number, [quote.tokenIn, quote.tokenOut]);
  await checkNativeSide(
    quote.nativeSide ?? 'none',
    quote.tokenIn,
    quote.tokenOut,
    quote.path,
    block.number
  );
  const currentOut = await readPayableQuote(
    quote.tokenOut,
    quote.path,
    quote.amountIn,
    block.number
  );
  if (currentOut < quote.amountOutMin) throw new Error('Current quote below confirmed minimum');
}

/** ERC-20 -> ERC-20. Pass a quote created by this service and approved by the user. */
export async function executeExactIn(quote: ConfirmedQuote, recipient: Address) {
  if (!quote.tokenOut)
    throw new Error('Request a new quote and confirm its output asset and terms');
  const { tokenIn, amountIn } = quote;
  if (quote.chainId !== RING.chain.id || quote.router !== RING.router)
    throw new Error('Quote belongs to a different chain or router');
  if (getAddress(recipient) === zeroAddress) throw new Error('Invalid recipient');
  if (getAddress(recipient) !== getAddress(quote.recipient))
    throw new Error('Recipient differs from the confirmed quote');
  await checkConfirmedQuote(quote, undefined, recipient);
  const account = privateKeyToAccount(process.env.PRIVATE_KEY as `0x${string}`);
  const walletClient = createWalletClient({
    account,
    chain: RING.chain,
    transport: http(rpcUrl),
  });

  if (quote.nativeSide !== 'in') {
    const allowance = await publicClient.readContract({
      address: tokenIn,
      abi: erc20Abi,
      functionName: 'allowance',
      args: [account.address, RING.router],
    });
    if (allowance < amountIn) {
      // A zero reset may be required before replacing a nonzero allowance.
      for (const value of allowance === 0n ? [amountIn] : [0n, amountIn]) {
        const { request } = await publicClient.simulateContract({
          account,
          address: tokenIn,
          abi: erc20Abi,
          functionName: 'approve',
          args: [RING.router, value],
        });
        const hash = await walletClient.writeContract(request);
        const receipt = await publicClient.waitForTransactionReceipt({ hash });
        const approved = await publicClient.readContract({
          address: tokenIn,
          abi: erc20Abi,
          functionName: 'allowance',
          args: [account.address, RING.router],
        });
        if (receipt.status !== 'success' || approved !== value) throw new Error('Approval failed');
        // Verify the confirmed terms after each mined approval, before the next simulation.
        await checkConfirmedQuote(quote, receipt.blockNumber, recipient);
      }
    }
  }
  const common = { account, address: RING.router, abi: routerAbi } as const;
  const { path, amountOutMin, deadline } = quote;
  let hash: `0x${string}`;
  if (quote.nativeSide === 'in') {
    const { request } = await publicClient.simulateContract({
      ...common,
      functionName: 'swapExactETHForTokens',
      args: [amountOutMin, path, recipient, deadline],
      value: amountIn,
    });
    hash = await walletClient.writeContract(request);
  } else {
    const { request } = await publicClient.simulateContract({
      ...common,
      functionName:
        quote.nativeSide === 'out' ? 'swapExactTokensForETH' : 'swapExactTokensForTokens',
      args: [amountIn, amountOutMin, path, recipient, deadline],
    });
    hash = await walletClient.writeContract(request);
  }
  const receipt = await publicClient.waitForTransactionReceipt({ hash });
  if (receipt.status !== 'success') throw new Error('Swap reverted');
  return receipt;
}
```

A wrapper balance is a payout ceiling. If reserves quote more than that ceiling for the selected input, the exact-input router still tries to unwrap the full output. Lowering `amountOutMin` cannot make it settle. Reject that original size; do not patch it by relaxing slippage. If the user then proposes a smaller trade, call `readPayableQuote` again for the new input, recompute `amountOutMin`, and obtain a fresh confirmation of the changed amount and recipient before any approval. Another route needs its own quote and approval checks.

Callers that only need the safety helpers can import them from the same module:

```typescript
import { assertCanonicalPath, readPayableQuote, verifyDeployment } from './ring-swap-router';
```

This example uses standard ERC-20 transfers and the selected chain's factory mappings. Screen the assets before quoting: a transfer tax can leave a wrapper underfunded. An SDK-derived address is also insufficient to identify a deployment, particularly on MegaETH with SDK v1.0.0. Read the canonical wrapper and pair from their respective factories on the named chain.

For an older saved quote without its output asset, ask the user to select both assets and request a new quote. Show the new input, expected and minimum received, recipient, router and deadline for confirmation before any approval. A saved quote that predates the recipient binding must be replaced; `quoteExactIn` now requires the confirmed recipient.

For example, call `quoteExactIn(RING.wrappedNative, tokenOut, amountIn, 50n, recipient, userFloor, 'in')` for native input, or `quoteExactIn(tokenIn, RING.wrappedNative, amountIn, 50n, recipient, userFloor, 'out')` for native output. Display the native denomination, amounts and recipient; after confirmation pass that quote and recipient to `executeExactIn`.

Native token variants use the same canonical-path, receipt and minimum-output checks. Select the native method for the requested direction. Verify `WETH()` and `fwWETH()` on the chain's direct router. For native output, check the full WETH backing of its FewToken before approving and after each receipt. Simulate the actual native method with the original recipient, minimum, deadline and transaction value.

- **Native in:** `path = [canonicalFewToken(wrappedNative), canonicalFewToken(tokenOut)]`, call `swapExactETHForTokens(amountOutMin, path, to, deadline)` with `value: amountIn`. No approval.
- **Native out:** `path = [canonicalFewToken(tokenIn), canonicalFewToken(wrappedNative)]`, approve `tokenIn` to the router, call `swapExactTokensForETH(amountIn, amountOutMin, path, to, deadline)`.
- **No direct pair:** route through the wrapped-native FewToken, for example `[fwA, fwWETH, fwB]`. `assertCanonicalPath` checks every hop.

## Ring v2 SDK

The SDK derives FewToken and pair addresses offline and provides V2 `Pair`, `Route`, and `Trade` math. Pin the versions:

```bash
npm install @ring-protocol/sdk-core@1.0.0 @ring-protocol/v2-sdk@1.0.0
```

- Do not run an unpinned `npm install @ring-protocol/v2-sdk`. On 2026-11-12 the npm `latest` tag pointed to 0.1.13, which fails at import with `Cannot find module '@ring-protocol/few-v2-sdk'`.
- `1.0.0` derives the same FewToken and pair addresses as the chain on Ethereum, BNB Chain, and HyperEVM (checked 2026-11-12).
- **MegaETH (4326):** the published `@ring-protocol/v2-sdk@1.0.0` uses a different factory address **and** pair init code hash from the deployed Ring factory. Both feed CREATE2, so even canonical wrapper inputs produce the wrong pair address. The wrapper helper also returns the original token on this chain. Resolve each wrapper with the official `FewFactory.getWrappedToken`, then use `Factory.getPair` for the pair. Read its `token0()` and reserves at the same block before quoting.

For deployment troubleshooting, compare the installed package's 4326 entries with the maintained deployment registry. Abbreviated values below are fingerprints only.

| Pair derivation input | Published v1.0.0 (dist/index.js) | Ring deployment on MegaETH |
| --------------------- | -------------------------------- | -------------------------- |
| Factory address       | `0xbf56488c…a7ab7e50`            | `0x47C43660…B6Bccc95`      |
| Pair init code hash   | `0x96e8ac42…a348845f`            | `0xa7ae6a5e…1764a676`      |

- An offline-derived address does not prove deployment. Confirm with `FewFactory.getWrappedToken(underlying)` (non-zero) before routing.
- When building router calls from SDK objects, the path must contain the FewToken addresses (`getFewTokenFromOriginalToken(token, chainId).address`), not `token.address`.

```typescript
import { ChainId, Token, WETH9 } from '@ring-protocol/sdk-core';
import { Pair, getFewTokenFromOriginalToken } from '@ring-protocol/v2-sdk';

const USDC = new Token(ChainId.MAINNET, '0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48', 6, 'USDC');
const fwUSDC = getFewTokenFromOriginalToken(USDC, ChainId.MAINNET);
const fwWETH = getFewTokenFromOriginalToken(WETH9[ChainId.MAINNET], ChainId.MAINNET);
const pairAddress = Pair.getAddress(fwUSDC, fwWETH); // still confirm on-chain before use
```

## Aggregators That Route Ring Swap

For best-price execution, call an aggregator and let it decide whether Ring Swap wins. Ring is not always the best venue, so compare a Ring-only quote with the aggregator's default route when you need to know.

| Aggregator               | Ring source ID                        | Confirmed coverage (2026-11-13)                                                                                           | Docs                                                                                                                         |
| ------------------------ | ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| KyberSwap Aggregator API | `ringswap`                            | Ethereum and BNB Chain, pair-dependent (ETH/BNB routed, BNB/USDT did not). No KyberSwap endpoint for HyperEVM or MegaETH. | [KyberSwap docs](https://docs.kyberswap.com/kyberswap-solutions/kyberswap-aggregator/aggregator-api-specification/evm-swaps) |
| Velora (ParaSwap) API    | `RingV2` (returned as `ringv2`)       | Ethereum, and only on API v6.2; v5 silently ignores the filter. A BNB Chain RingV2 query returned no route.               | [Velora docs](https://developers.velora.xyz)                                                                                 |
| Uniswap routing          | Ring's FewV2 hook pools on Uniswap v4 | Ethereum, for the hook pools registered with Uniswap                                                                      | [Uniswap API docs](https://api-docs.uniswap.org)                                                                             |

KyberSwap Ring-only quote (Ethereum, 1,000 USDC to ETH). Remove `includedSources` to get the default best route:

```bash
curl -s "https://aggregator-api.kyberswap.com/ethereum/api/v1/routes?tokenIn=0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48&tokenOut=0xEeeeeEeeeEeEeeEeEeEeeEEEeeeeEeeeeeeeEEeE&amountIn=1000000000&includedSources=ringswap" \
  -H "x-client-id: <your-app-name>"
```

Velora Ring-only price (Ethereum, 1 ETH to USDC). `version=6.2` is required: the default (v5) silently ignores `includeDEXS` and returns a non-Ring route.

```bash
curl -s "https://api.paraswap.io/prices?srcToken=0xEeeeeEeeeEeEeeEeEeEeeEEEeeeeEeeeeeeeEEeE&srcDecimals=18&destToken=0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48&destDecimals=6&amount=1000000000000000000&side=SELL&network=1&version=6.2&includeDEXS=RingV2"
```

Aggregator rules:

- Before requesting a Ring-only quote, check the chain and map the intended underlying endpoints through its official FewFactory. A zero wrapper rules out a Ring v2 endpoint for that token. Do not substitute the underlying or another chain’s wrapper. A separate unrestricted aggregator quote can still be compared for non-Ring liquidity.
- After quoting, check the actual split and intermediate hops returned. On each claimed Ring v2 hop, a zero wrapper or a zero pair rules that hop out. Reject that route; rerun the comparison if another route is needed. A quote from a source-filtered request cannot override these reads.

- A source filter is a request, not a guarantee. Both APIs return a route even when Ring is unavailable: Velora v5 ignores `includeDEXS` outright, and an unknown source name is dropped silently. Read the response and confirm every leg's exchange is the Ring source (`ringswap` for KyberSwap, `ringv2` for Velora) before calling it a Ring route.
- The routing integration handles wrapping and redemption; the user supplies underlying assets. For a reported Ring v2 leg, pass its independently confirmed input and output as `verifyRingV2Leg(underlyings, reportedPools, [legIn, legOut])` with the leg’s ordered assets and pool addresses. The endpoints belong to this leg within the accepted split or multivenue route. The two-argument form checks registration only. It checks the chain, resolves each wrapper and compares each pool with the factory. Stop on a zero mapping or a mismatched pool. Compare the underlying balance of the leg's final wrapper with the amount to be redeemed. A purported Ring leg with missing or malformed ordered assets or pools cannot be verified. Require one reported pool per adjacent asset pair, in order, and compare each with the on-chain result before accepting the leg. A direct route built locally can discover pools from the factory without accepting pool claims from an API.
- Build with the aggregator's documented endpoint. Compare the transaction target and ERC-20 allowance spender separately with the aggregator's official deployment for that chain and API version. Extract the input, minimum output, recipient and any deadline from the built transaction and compare them with the accepted quote. Stop if the intended recipient, spending limit or minimum received cannot be verified.
- Apply rules 4–6 above: exact approvals, slippage limit, simulation, explicit user confirmation. Simulation also catches a Ring Swap leg whose output exceeds the FewToken's underlying balance (rule 8).
- Coverage changes and is pair-dependent. Re-run the Ring-only query for the exact token pair before telling a user that Ring liquidity is reachable on a chain.

## Solidity Integration

Derive the path from `FewFactory` inside the contract so it is canonical by construction. If your contract must accept a path from callers, check every element with rule 1 on-chain.

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import {SafeERC20} from "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";

interface IFewFactory {
    function getWrappedToken(address originalToken) external view returns (address);
}

interface IRingSwapRouter {
    function swapExactTokensForTokens(
        uint256 amountIn,
        uint256 amountOutMin,
        address[] calldata path,
        address to,
        uint256 deadline
    ) external returns (uint256[] memory amounts);
}

contract RingSwapper {
    using SafeERC20 for IERC20;

    IFewFactory public immutable fewFactory;
    IRingSwapRouter public immutable router;

    constructor(IFewFactory fewFactory_, IRingSwapRouter router_) {
        fewFactory = fewFactory_;
        router = router_;
    }

    /// @notice Swaps underlying `tokenIn` for underlying `tokenOut` through a direct Ring Swap pair.
    /// @dev `amountOutMin` must come from an off-chain quote that the caller trusts.
    function swap(
        address tokenIn,
        address tokenOut,
        uint256 amountIn,
        uint256 amountOutMin,
        address to,
        uint256 deadline
    ) external returns (uint256 amountOut) {
        address fwIn = fewFactory.getWrappedToken(tokenIn);
        address fwOut = fewFactory.getWrappedToken(tokenOut);
        require(fwIn != address(0) && fwOut != address(0), "RingSwapper: unsupported token");

        IERC20(tokenIn).safeTransferFrom(msg.sender, address(this), amountIn);
        IERC20(tokenIn).forceApprove(address(router), amountIn);

        address[] memory path = new address[](2);
        path[0] = fwIn;
        path[1] = fwOut;
        uint256[] memory amounts = router.swapExactTokensForTokens(amountIn, amountOutMin, path, to, deadline);
        amountOut = amounts[amounts.length - 1];
    }
}
```

Gas-optimized alternative without the router: approve the underlying to the canonical FewToken, call `fwIn.wrapTo(amountIn, pair)`, call `pair.swap(amount0Out, amount1Out, address(this), "")` with V2 math (`amountInWithFee = amountIn * 997`), then `fwOut.unwrapTo(amountOut, recipient)`. Validate the pair with rule 2 first and cap `amountOut` with rule 8.

## Troubleshooting

| Symptom                                              | Cause                                                                               | Fix                                                                          |
| ---------------------------------------------------- | ----------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| `getAmountsOut` or the swap reverts without a reason | Path contains underlying token addresses or a non-FewToken                          | Use FewToken addresses from `FewFactory.getWrappedToken`                     |
| `SwapV2Router: INVALID_PATH`                         | Native-token swap whose path does not start or end with the wrapped-native FewToken | Put the FewToken from the table at the start (native in) or end (native out) |
| `SwapV2Router: INSUFFICIENT_OUTPUT_AMOUNT`           | Price moved beyond `amountOutMin`                                                   | Re-quote; do not silently raise slippage                                     |
| `SwapV2Router: EXPIRED`                              | Deadline passed                                                                     | Re-quote with a new deadline                                                 |
| `getPair` returns the zero address                   | No direct pair                                                                      | Route through the wrapped-native FewToken or use an aggregator               |
| `getWrappedToken` returns the zero address           | No FewToken exists for that underlying                                              | Ring Swap cannot trade this token                                            |
| `TransferHelper::safeTransfer: transfer failed`      | Output is larger than the underlying held by the output FewToken (rule 8)           | Trade at most that balance, or use another venue                             |

## References

- [Contract deployments](https://docs.ring.exchange/contracts/v2/deployments) and [pools by network](https://docs.ring.exchange/contracts/v2/pools)
- [FewToken integration rules](https://docs.ring.exchange/contracts/v2/fewtoken/integrating)
- [Ring v2 SDK overview](https://docs.ring.exchange/sdk/v2/overview)
- [Security and risk](https://docs.ring.exchange/security-and-risk)
- [Ring Routing API (partners)](https://docs.ring.exchange/api/routing/overview)
- [FewToken liquidity in Uniswap v4](https://docs.ring.exchange/contracts/v4/guides/fewtoken-liquidity-aggregation)
- Ring app: [app.ring.exchange](https://app.ring.exchange)
