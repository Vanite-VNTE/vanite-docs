# Vanite

Vanite (VNTE) is a proof-of-work blockchain where miners can also search for split-key vanity addresses. A buyer posts a pattern and locks a reward. A finder can prove a matching address and collect that reward while the buyer keeps the spending key.

Vanite Desktop and Reference Miner v0.8.0 are available for Windows and Linux x86-64 on public testnet v3. Desktop can manage multiple wallet addresses and run its own full node for solo mining. Pool miners can use the public wallet RPC and enable automatic bounty claims while searching on TLS port 3444. [Desktop and Reference Miner downloads](https://github.com/Vanite-VNTE/vanite-tools/releases/tag/v0.8.0)

| Read or run | Location |
|---|---|
| Public testnet v3, downloads and security changes | [v3 network and findings](TESTNET-V3.md) |
| Whitepaper | [Download the PDF](Vanite-Whitepaper.pdf) · [Read the Markdown](WHITEPAPER.md) |
| V3 consensus, issuance, fees and bounty transactions | [Protocol specification](PROTOCOL.md) |
| V3 node and wallet setup | [Testnet guide](TESTNET.md) · [Public wallet RPC](TESTNET.md#public-wallet-rpc) |
| Public mining pool (0% pool fee) | [Pool connections, PPLNS and hourly payouts](POOL.md) · [Search while earning shares](POOL.md#search-while-earning-pool-shares) · [Live dashboard](https://pool.vanite.org/) |
| Block explorer and network statistics | [Explore the chain](https://explorer.vanite.org/) · [Network hashrate and difficulty](https://explorer.vanite.org/network) |
| Historical v2 documentation | [v2 protocol, guides and whitepaper](https://github.com/Vanite-VNTE/vanite-docs/tree/8578dff103b5fda7a31283897b78feeac370967f) |
| Node source and release binaries | [vanite-node](https://github.com/Vanite-VNTE/vanite-node) |
| Miner, wallet and explorer | [vanite-tools](https://github.com/Vanite-VNTE/vanite-tools) |

To rebuild the PDF, install Python 3 and ReportLab 4, then run `python build_whitepaper.py` from this directory.
