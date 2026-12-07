---
title: FewToken Wrap
---

# FewToken Wrap

Install `ring-trading@ring-ai` from the Ring marketplace, or use `npx skills add RingProtocol/ring-ai --skill fewtoken-wrap`. Invoke `/ring-trading:fewtoken-wrap` with a chain, amount, sender and input token. The sender holds the input and grants any wrap approval. The recipient receives the output and defaults to the sender.

For example, ask to wrap 0.25 WETH into a FewToken on MegaETH and give your sender address. To redeem, supply the wrapper as input. Both flows check the official FewFactory at one block. The result shows raw units, allowance and unsigned calls. An approval-dependent plan requires a fresh check after approval.

Ethereum, BNB Chain, HyperEVM and MegaETH use the factories in the [Ring contract registry](https://docs.ring.exchange/contracts/v2/deployments). The bundled planner requires Python 3 and Foundry. The planner sends read requests with `cast rpc` to the chain’s public endpoint or to the endpoint selected with `FEWTOKEN_RPC_URL`.
