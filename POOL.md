# Mine with the Vanite testnet pool

The public testnet v3 pool pays block rewards in test VNTE and charges a **0% pool fee**. Its dashboard shows pool activity, blocks and confirmed payouts. Use **Miner lookup** to see shares and credit for your payout address. [Pool dashboard](https://pool.vanite.org/) · [Miner lookup](https://pool.vanite.org/miners)

## Connect a miner

Vanite Desktop and the Reference Miner support solo mining and both pool transports starting in v0.5.0. Version 0.5.1 sizes GPU work for the selected device and the assigned share difficulty. Download the Windows or Linux x86-64 archive and verify it against the release SHA-256 manifest. [Desktop and Reference Miner downloads](https://github.com/Vanite-VNTE/vanite-tools/releases/tag/v0.5.1)

In **Desktop → Miner**, choose **Pool (TLS)**, select CPU or GPU and press **Start mining**. The pool URL is prefilled. Leave the reward address blank to use your active wallet or enter another public testnet receiving address. **Accepted shares** counts work credited by the pool during this session. **Pool (TCP)** uses the plain TCP port. Choose **Solo** to mine through your node or run a vanity or bounty search.

With the Reference Miner, run `vanite-miner --mode tls --backend gpu --device 0`. For CPU mining, use `--backend cpu`. The `--rig` flag adds a worker label and `--recipient` selects a receiving address. Use `--mode tcp` for plain TCP or `--mode solo` for solo mining.

Other `vanite/1` Stratum clients can use the following settings.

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

The pool uses **pay per last N shares (PPLNS)**. When it finds a block, it takes a snapshot of the last **512 accepted shares**, including the winning share, and weights each by the difficulty assigned to its job. A share with 16 times the difficulty contributes 16 times the payout weight within that window. After **30 successor blocks**, the pool credits each contributor’s portion of the canonical block’s subsidy and included fees. Orphaned blocks earn zero.

Both TCP and TLS use **variable difficulty (VarDiff)**. Each connection starts at the pool’s initial difficulty. The pool checks its accepted work about every 90 seconds and aims for one share every 15 seconds per worker. Vanite’s difficulty levels are 16× apart, so actual intervals vary. Desktop and Reference Miner v0.5.0 and later handle difficulty changes automatically. The dashboard’s hashrate estimate includes the difficulty of each accepted share.

Open your payout address in **Miner lookup** to see each rig’s hashrate, latest accepted difficulty and share time, plus the percentage of weighted work you hold in the current PPLNS window. Rig labels are public on the address page. Workers using the same label appear together, and workers without a label appear as **Unnamed rig**. **Save miner on this device** adds a shortcut to the pool homepage in that browser. [Miner lookup](https://pool.vanite.org/miners)

Payout rounds open at the **top of each UTC hour**. An address with at least **1 test VNTE** in mature, unpaid credit qualifies. The pool combines that address’s eligible credit into one transfer and deducts one network fee. Smaller balances and newly earned credit carry forward. The signer confirms transfers in sequence, so a payment can arrive after the hour. The dashboard lists the network fee and the amount the miner received once the transfer has 30 successor blocks. [Pool blocks](https://pool.vanite.org/blocks) · [Confirmed payouts](https://pool.vanite.org/payouts)

## Client protocol

Both transports serve the same Vanite block-reward jobs. Subscribe with `mining.subscribe(["vanite/1"])`, then authorize with `mining.authorize([worker, "x"])`. The subscription assigns a three-byte counter prefix and leaves five bytes for the miner.

`mining.set_difficulty` announces the expected number of candidate evaluations per share for the next job on that connection. Keep each job’s target until the job expires. Workers on the same payout address may receive different targets.

`mining.notify` supplies the job ID, the 205-byte preheader as hex, the 160-bit share target as hex, and a clean-jobs flag. Evaluate the original preheader using VanityPoW. Submit a qualifying counter with `mining.submit([worker, job_id, counter])`, formatting the full counter as 16 lowercase big-endian hex digits, including the assigned prefix. Use the worker name exactly as authorized. A successful submit returns `result: true`. [VanityPoW specification](PROTOCOL.md)
