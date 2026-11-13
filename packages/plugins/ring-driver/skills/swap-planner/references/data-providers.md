# Data Providers for Ring Swap

What each source can tell you about Ring Swap, checked on 2026-11-12.

| Source                                                                                                        | Use it for                                                          | Limits                                                                                                                               |
| ------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| On-chain reads (`FewFactory`, Factory, pair, Router)                                                          | FewToken identity, pair existence, reserves, exact Ring Swap quotes | Needs an RPC URL; one call per value                                                                                                 |
| [Ring Pool Explorer](https://app.ring.exchange/#/explore/pools)                                               | Browsing Ring pools and activity in a browser                       | Not a documented API                                                                                                                 |
| Ring Swap deployment manifest (linked from [Pools by Network](https://docs.ring.exchange/contracts/v2/pools)) | Contract addresses, FewToken list, curated pairs                    | Snapshot, not live; pair lists are incomplete by design; verify decimals on-chain                                                    |
| DefiLlama coins API                                                                                           | USD prices of underlying tokens                                     | Not Ring-specific                                                                                                                    |
| DexScreener                                                                                                   | Ring Swap pair pages                                                | Lists pairs under the factory address as `dexId` with FewToken symbols (`fwUSDC`/`fwWETH`); returned no USD liquidity for Ring pairs |

## On-Chain Reads

Templates are in `../../../references/chains.md`. They are the only source that proves a token is a canonical FewToken or that a pair exists.

## DefiLlama Prices

```bash
# Validate chain key and address before use. Keys: ethereum, bsc, hyperliquid, megaeth
curl -s "https://coins.llama.fi/prices/current/ethereum:0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48" \
  | jq '.coins[] | {symbol, price, confidence}'
```

Query the underlying token, not the FewToken. FewTokens wrap 1:1, so the underlying price applies.

## DexScreener

```bash
# Pair lookup by Ring Swap pair address (Ethereum fwUSDC/fwWETH shown)
curl -s "https://api.dexscreener.com/latest/dex/pairs/ethereum/0x54222F404dcfAc705322045F01D100380b871450" \
  | jq '.pairs[0] | {dexId, baseToken: .baseToken.symbol, quoteToken: .quoteToken.symbol, url}'
```

Do not filter DexScreener results by `dexId == "ring"`; Ring Swap pairs use the factory address as `dexId`. Do not treat a DexScreener listing as proof that a pair is canonical.
