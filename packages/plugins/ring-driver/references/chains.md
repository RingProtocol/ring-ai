# Ring Swap Chains and Tokens

Shared reference for the `swap-planner` and `liquidity-planner` skills.

Sources:

- Contracts: [docs.ring.exchange/contracts/v2/deployments](https://docs.ring.exchange/contracts/v2/deployments), checked on-chain on 2026-11-12.
- Tokens: the Ring Swap deployment manifest linked from [docs.ring.exchange/contracts/v2/pools](https://docs.ring.exchange/contracts/v2/pools) (manifest `updatedAt` 2026-08-28).
- `chain` URL values: the Ring app's chain configuration (`urlParam`).

Token lists here are a convenience, not proof. Before using any token, confirm `FewFactory.getWrappedToken(underlying)` returns the listed FewToken.

## Chains

| Chain     | Chain ID | `chain` URL value | Native token | Public RPC                            | DefiLlama key |
| --------- | -------- | ----------------- | ------------ | ------------------------------------- | ------------- |
| Ethereum  | 1        | `ethereum`        | ETH          | `https://ethereum-rpc.publicnode.com` | `ethereum`    |
| BNB Chain | 56       | `bnb`             | BNB          | `https://bsc-rpc.publicnode.com`      | `bsc`         |
| HyperEVM  | 999      | `hyper`           | HYPE         | `https://rpc.hyperliquid.xyz/evm`     | `hyperliquid` |
| MegaETH   | 4326     | `megaeth`         | ETH          | `https://mainnet.megaeth.com/rpc`     | `megaeth`     |

Only these four chains have Ring Swap deployments. The Ring app also shows other networks; those swaps do not use Ring Swap liquidity and are outside these skills.

## Ring Swap Contracts

| Chain     | Ring Swap Factory                            | FewFactory                                   | Ring Swap Router                             |
| --------- | -------------------------------------------- | -------------------------------------------- | -------------------------------------------- |
| Ethereum  | `0xeb2A625B704d73e82946D8d026E1F588Eed06416` | `0x7D86394139bf1122E82FDF45Bb4e3b038A4464DD` | `0x39d1d8fcC5E6EEAf567Bce4e29B94fec956D3519` |
| BNB Chain | `0x4De602A30Ad7fEf8223dcf67A9fB704324C4dd9B` | `0xEeE400Eabfba8F60f4e6B351D8577394BeB972CD` | `0x20504f37A95eF80e3FC7476c4801fb39AaE6bAd0` |
| HyperEVM  | `0x4AfC2e4cA0844ad153B090dc32e207c1DD74a8E4` | `0x6B65ed7315274eB9EF06A48132EB04D808700b86` | `0x701D1d675415efA2d2429fB122ccC6dD4FCcA959` |
| MegaETH   | `0x47C436602d2598d0ef4b50888F29a528B6Bccc95` | `0x6AE74eC9D067C734060FC5edB66fC6D48682970E` | `0x88a9A29FA981721C04fdC367ab7e3C83A4C65db9` |

## Tokens With FewTokens

Use the **underlying** address in app deep links. Use the **FewToken** address only for on-chain pair lookups.

### Ethereum (1)

| Token                       | Underlying                                   | Decimals | FewToken                                     |
| --------------------------- | -------------------------------------------- | -------- | -------------------------------------------- |
| WETH (use `NATIVE` for ETH) | `0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2` | 18       | `0xa250CC729Bb3323e7933022a67B52200fE354767` |
| USDC                        | `0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48` | 6        | `0x0492560FA7Cfd6A85E50D8bE3F77318994F8f429` |
| USDT                        | `0xdAC17F958D2ee523a2206206994597C13D831ec7` | 6        | `0xef87f4608e601E8564800265AeE1c1FfaDF73283` |
| DAI                         | `0x6B175474E89094C44Da98b954EedeAC495271d0F` | 18       | `0x8A6fe57C08C84e0f4eE97aAe68a62e820a37d259` |
| USDS                        | `0xdC035D45d973E3EC169d2276DDab16f1e407384F` | 18       | `0xD777151C92C05fEa839b2c21b345a78e1F1163Fe` |
| USDe                        | `0x4c9EDD5852cd905f086C759E8383e09bff1E68B3` | 18       | `0x459F878908B5D6E8A0f2eb089b0Cd29D9766aFe5` |
| USDR                        | `0x4EA40dcee961675683e0a2e1721Bd49CB9bca913` | 18       | `0x29A294F8FE285Dfb259705213e375eCb7Fcf9d9b` |
| EURC                        | `0x1aBaEA1f7C830bD89Acc67eC4af516284b1bC33c` | 6        | `0x88cb762635408db93e0970A8D41b7C4692Cc6AB3` |
| WBTC                        | `0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599` | 8        | `0x2078f336Fdd260f708BEc4a20c82b063274E1b23` |
| cbBTC                       | `0xcbB7C0000aB88B473b1f5aFd9ef808440eed33Bf` | 8        | `0xDbf1703e5d29afEfbF1bD958ce7a6023c67f3E5d` |
| wstETH                      | `0x7f39C581F595B53c5cb19bD0b3f8dA6c935E2Ca0` | 18       | `0xB90e63487bc6A4fa3d58F707510Dab3C28a63137` |
| weETH                       | `0xCd5fE23C85820F7B72D0926FC9b05b43E359b7ee` | 18       | `0x9553d5F1f564EDE30f5a9F0274cD0AF7A00546e7` |
| UNI                         | `0x1f9840a85d5aF5bf1D1762F925BDADdC4201F984` | 18       | `0xE8E1F50392Bd61D0F8F48E8E7aF51D3b8a52090a` |

### BNB Chain (56)

| Token                       | Underlying                                   | Decimals | FewToken                                     |
| --------------------------- | -------------------------------------------- | -------- | -------------------------------------------- |
| WBNB (use `NATIVE` for BNB) | `0xbb4CdB9CBd36B01bD1cBaEBF2De08d9173bc095c` | 18       | `0x7f0172b75d3823D8aF04feE3A3f6a14aBD68EFE1` |
| ETH (Binance-Peg)           | `0x2170Ed0880ac9A755fd29B2688956BD959F933F8` | 18       | `0x86fa03945646a99A03543e7e0036361Ffadc73E6` |

### HyperEVM (999)

| Token                         | Underlying                                   | Decimals | FewToken                                     |
| ----------------------------- | -------------------------------------------- | -------- | -------------------------------------------- |
| WHYPE (use `NATIVE` for HYPE) | `0x5555555555555555555555555555555555555555` | 18       | `0x9e1148bC3665a9f7C35F313d89c0432c34928AEf` |
| USD₮0                         | `0xB8CE59FC3717ada4C02eaDF9682A9e934F625ebb` | 6        | `0x7576dd9a2775bFd789616d9eA7A2af21d06782D0` |
| USDC                          | `0xb88339CB7199b77E23DB6E890353E22632Ba630f` | 6        | `0xd2646b9B02859416D8cBc759F85f0676f6E19974` |
| USDH                          | `0x111111a1a0667d36bD57c0A9f569b98057111111` | 6        | `0x09D21E89EF332347eb3E1E496f1265a600e364C1` |
| UETH                          | `0xBe6727B535545C67d5cAa73dEa54865B92CF7907` | 18       | `0x0C47cbbEDE5d8c6f9614cF770C26c3315205C397` |

### MegaETH (4326)

| Token                       | Underlying                                   | Decimals | FewToken                                     |
| --------------------------- | -------------------------------------------- | -------- | -------------------------------------------- |
| WETH (use `NATIVE` for ETH) | `0x4200000000000000000000000000000000000006` | 18       | `0x65c46c31E340D6C546309733CF50Ef4d150094C4` |
| USDm                        | `0xFAfDdbb3FC7688494971a79cc65DCa3EF82079E7` | 18       | `0xE9Cd1B2C75e648449256325d5D06b3D63DC66Aa5` |

The manifest lists USDm with 6 decimals; the token contract returns 18 (checked 2026-11-12). Always read `decimals()` on-chain before converting amounts.

## On-Chain Reads

Use a trusted RPC for the user's selected chain. Verify its numeric chain ID against the table and get both factory addresses from that same row. Validate addresses before passing them to a command. Pin one mined block for the entire snapshot. If the RPC cannot serve it, repeat the whole snapshot at another available block.

```bash
# Run this shared lookup, then only the liquidity or swap excerpt below in the same Bash script, with chain_id selected from the table.
set -eu
actual_chain=$(cast chain-id --rpc-url "$rpc_url")
[[ "$actual_chain" == "$chain_id" ]] || { echo "RPC chain mismatch" >&2; exit 1; }
block=$(cast block-number --rpc-url "$rpc_url")
zero=0x0000000000000000000000000000000000000000

# Resolve both canonical wrappers first. Stop on a missing result or a zero wrapper.
fw_a=$(cast call "$FEW_FACTORY" "getWrappedToken(address)(address)" "$token_a" --block "$block" --rpc-url "$rpc_url")
fw_b=$(cast call "$FEW_FACTORY" "getWrappedToken(address)(address)" "$token_b" --block "$block" --rpc-url "$rpc_url")
[[ "$fw_a" != "$zero" && "$fw_b" != "$zero" ]] || { echo "Unregistered asset" >&2; exit 1; }
pair=$(cast call "$FACTORY" "getPair(address,address)(address)" "$fw_a" "$fw_b" --block "$block" --rpc-url "$rpc_url")
```

### Liquidity positions

A zero pair has no readable reserves or supply. For a first deposit, follow the opening-price confirmation in the liquidity planner and repeat the lookup afterward. For a nonzero pair, collect the following fields at the same block:

```bash
[[ "$pair" != "$zero" ]] || { echo "No pair at block $block; confirm the opening terms"; exit 0; }
cast call "$pair" "token0()(address)" --block "$block" --rpc-url "$rpc_url"
cast call "$pair" "token1()(address)" --block "$block" --rpc-url "$rpc_url"
cast call "$pair" "getReserves()(uint112,uint112,uint32)" --block "$block" --rpc-url "$rpc_url"
cast call "$pair" "totalSupply()(uint256)" --block "$block" --rpc-url "$rpc_url"
cast call "$token_a" "decimals()(uint8)" --block "$block" --rpc-url "$rpc_url"
cast call "$token_b" "decimals()(uint8)" --block "$block" --rpc-url "$rpc_url"
```

Use raw integers for the LP supply and reserve amounts. Check that both ordered pair tokens are the canonical wrappers before mapping a reserve to its underlying token's decimals. Zero reserves and supply require checking both wrapper balances at the pair before treating it as empty. Keep unknown or inconsistent state pending.

### Swap estimates

Use the router, `wrapped_native` and `expected_fw_native` from the selected chain's deployment row. Set `token_a` or `token_b` to the chain's wrapped-native underlying when the user supplies or receives native currency. An absent direct pair can still have a two-hop route. Use the actual path's ordered pairs for reserve and price-impact reads.

```bash
shopt -s nocasematch
origin_a=$(cast call "$fw_a" "token()(address)" --block "$block" --rpc-url "$rpc_url")
origin_b=$(cast call "$fw_b" "token()(address)" --block "$block" --rpc-url "$rpc_url")
[[ "$origin_a" == "$token_a" && "$origin_b" == "$token_b" && "$fw_a" != "$fw_b" ]] || { echo "Invalid swap endpoints" >&2; exit 1; }
path="[$fw_a,$fw_b]"
hops=1
if [[ "$pair" == "$zero" ]]; then
  [[ "$token_a" != "$wrapped_native" && "$token_b" != "$wrapped_native" ]] || { echo "No Ring route"; exit 0; }
  fw_native=$(cast call "$FEW_FACTORY" "getWrappedToken(address)(address)" "$wrapped_native" --block "$block" --rpc-url "$rpc_url")
  [[ "$fw_native" != "$zero" && "$fw_native" == "$expected_fw_native" ]] || { echo "Unregistered native wrapper" >&2; exit 1; }
  native_origin=$(cast call "$fw_native" "token()(address)" --block "$block" --rpc-url "$rpc_url")
  [[ "$native_origin" == "$wrapped_native" ]] || { echo "Wrong native wrapper underlying" >&2; exit 1; }
  left_pair=$(cast call "$FACTORY" "getPair(address,address)(address)" "$fw_a" "$fw_native" --block "$block" --rpc-url "$rpc_url")
  right_pair=$(cast call "$FACTORY" "getPair(address,address)(address)" "$fw_native" "$fw_b" --block "$block" --rpc-url "$rpc_url")
  [[ "$left_pair" != "$zero" && "$right_pair" != "$zero" ]] || { echo "No Ring route"; exit 0; }
  path="[$fw_a,$fw_native,$fw_b]"
  hops=2
fi

# Raw ABI return data avoids rounded display values. Compare full integers in output-token units.
raw=$(cast call "$ROUTER" "getAmountsOut(uint256,address[])" "$amount_in_wei" "$path" --block "$block" --rpc-url "$rpc_url")
amounts=$(cast abi-decode --json 'f()(uint256[])' "$raw")
backing=$(cast call "$token_b" "balanceOf(address)" "$fw_b" --block "$block" --rpc-url "$rpc_url")
python3 - "$amounts" "$backing" "$hops" "$amount_in_wei" <<'PYQUOTE'
import json, sys
amounts, = json.loads(sys.argv[1])
if len(amounts) != int(sys.argv[3]) + 1 or int(amounts[0]) != int(sys.argv[4]):
    raise SystemExit("Unexpected quote shape")
out = int(amounts[-1])
if out <= 0 or out > int(sys.argv[2], 16):
    raise SystemExit("No payable Ring quote for this size")
print(out)
PYQUOTE
```

Swaps and withdrawals pay out by unwrapping FewTokens, and unwrapping transfers the underlying held by the FewToken contract. That balance is shared by every Ring Swap pair and holder of the FewToken. Router quotes read pair reserves only, so compare every quoted output with this balance; an output above it reverts with `TransferHelper::safeTransfer: transfer failed`.

Without Foundry, use JSON-RPC `eth_call`. Example for `getWrappedToken(address)` (selector `0xa7dc2d78`):

```bash
# Set block_hex to the mined block number in JSON-RPC hex (for example 0x10 for block 16).
addr_word=$(printf '%064s' "${token_address#0x}" | tr ' ' '0')
curl -s -X POST "$rpc_url" -H "Content-Type: application/json" \
  -d "$(jq -n --arg to "$FEW_FACTORY" --arg data "0xa7dc2d78${addr_word}" --arg block "$block_hex" \
    '{"jsonrpc":"2.0","method":"eth_call","params":[{"to":$to,"data":$data},$block],"id":1}')" \
  | jq -r '.result | "0x" + .[-40:]'
```

Other selectors: `getPair(address,address)` `0xe6a43905`, `getReserves()` `0x0902f1ac`, `token0()` `0x0dfe1681`, `decimals()` `0x313ce567`, `balanceOf(address)` `0x70a08231`.

Never use `cast send` or any signing command in these skills.
