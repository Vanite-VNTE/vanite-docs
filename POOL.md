# Mine with the Vanite testnet pool

The public testnet v3 pool pays block rewards in test VNTE and charges a **0% pool fee**. Its dashboard shows pool activity, blocks and confirmed payouts. Use **Miner lookup** to see shares and credit for your payout address. [Pool dashboard](https://pool.vanite.org/) · [Miner lookup](https://pool.vanite.org/miners)

## Connect a miner

Use a client that implements Vanite’s `vanite/1` profile for Stratum V1. Vanite Miner and Desktop v0.4.0 use a node RPC endpoint for mining. Their node URL field expects an HTTP RPC URL. [v0.4.0 release](https://github.com/Vanite-VNTE/vanite-tools/releases/tag/v0.4.0)

| Miner setting | Value |
|---|---|
| Network | Vanite public testnet v3 |
| Recommended endpoint (TLS) | `stratum+tls://pool.vanite.org:3443` |
| Alternative endpoint (plain TCP) | `stratum+tcp://pool.vanite.org:3333` |
| Profile | `vanite/1` |
| Worker name | `<your-public-payout-address>.rig1` |
| Password | `x` |

1. Get your receiving address from your Vanite wallet, for example with `vanite-wallet address`. Use the full `0x` prefix and 40 hex digits. [Wallet setup](TESTNET.md#wallets-and-bounties)
2. Enter that address as the worker name. You can append a dot and a rig label of 1–32 letters, digits, underscores or hyphens. Workers sharing an address contribute to the same balance.
3. Select the TLS endpoint and enable certificate verification for `pool.vanite.org`. Start your miner and wait for an accepted share. Paste your payout address into the dashboard to verify that the pool recorded it.

## Rewards and payouts

When the pool finds a block, it takes a snapshot of the last **512 accepted shares** and weights them by difficulty. After **30 successor blocks**, the pool credits each contributor’s portion of the canonical block’s subsidy and included fees. Orphaned blocks earn zero.

The minimum payout is **1 test VNTE** in gross credit. The network transfer fee is deducted from the outgoing payment. The dashboard shows the fee and the net amount paid. A newly accepted share can appear in miner lookup before the pool finds a block or credits a reward. [Pool blocks](https://pool.vanite.org/blocks) · [Confirmed payouts](https://pool.vanite.org/payouts)

## Client protocol

Both transports serve the same Vanite block-reward jobs. Subscribe with `mining.subscribe(["vanite/1"])`, then authorize with `mining.authorize([worker, "x"])`. The subscription assigns a three-byte counter prefix and leaves five bytes for the miner.

`mining.notify` supplies the job ID, the 205-byte preheader as hex, the 160-bit share target as hex, and a clean-jobs flag. Evaluate the original preheader using VanityPoW. Submit a qualifying counter with `mining.submit([worker, job_id, counter])`, formatting the full counter as 16 lowercase big-endian hex digits, including the assigned prefix. Use the worker name exactly as authorized. A successful submit returns `result: true`. [VanityPoW specification](PROTOCOL.md)
