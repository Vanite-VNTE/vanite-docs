# Mine with the Vanite testnet pool

The public testnet v3 pool pays block rewards in test VNTE and charges a **0% pool fee**. Its dashboard shows pool activity, blocks and confirmed payouts. Use **Miner lookup** to see shares and credit for your payout address. [Pool dashboard](https://pool.vanite.org/) · [Miner lookup](https://pool.vanite.org/miners)

## Connect a miner

Download Vanite Desktop or the Reference Miner v0.8.0 for Windows or Linux x86-64. Both support ordinary pool mining and miner-selected searches. Verify your archive against the release SHA-256 manifest. [Desktop and Reference Miner downloads](https://github.com/Vanite-VNTE/vanite-tools/releases/tag/v0.8.0)

In **Desktop → Miner**, choose **Pool (TLS)** for ordinary pool mining or **Pool + search (TLS)** to search while earning shares. Select CPU or GPU and press **Start mining**. Leave the reward address blank to use your active wallet or enter a public testnet receiving address. **Accepted shares** counts work credited in this session. **Pool (TCP)** uses the plain TCP port. **Solo** mines through your own node, including the optional full node under **Full node → Start node** once synced.

With the Reference Miner, run `vanite-miner --mode tls --backend gpu --device 0`. For CPU mining, use `--backend cpu`. The `--rig` flag adds a worker label and `--recipient` selects a receiving address. Use `--mode tcp` for plain TCP or `--mode solo` for solo mining.

### Search while earning pool shares

Choose **Pool + search (TLS)** in Desktop or use `--mode search` in the Reference Miner. Both use port **3444**. The miner chooses the pattern or bounty and checks the blinded public key and work tag in every pool job.

| Search | Reference Miner command |
|---|---|
| Personal prefix | `vanite-miner --mode search --prefix cafe` |
| Friend’s suffix | `vanite-miner --mode search --suffix bead --public-request public-request.json` |
| Open bounty | `vanite-miner --mode search --bounty 0x<opening-id>` |

Use `vanite-wallet list` to find an open bounty. Replace `0x<opening-id>` with its full ID. After a match, run `vanite-wallet claim 0x<opening-id>` from the same wallet. The finder needs enough spendable test VNTE for the claim fee. [Wallet RPC and fee quotes](TESTNET.md#public-wallet-rpc)

In Desktop, use **Search for a vanity address** for your own prefix or suffix, or load your friend’s public request. Return the saved receipt to your friend so they can recover the address offline. For a bounty, open **Bounties**, choose an open listing and click **Search selected**. Choose **Claim match** after the miner finds a match, or enable **Bounties → Auto-claim matches** for the finder address before searching. In the Reference Miner, add `--auto-claim` to the bounty command above. The finder wallet signs each claim locally and requires enough test VNTE for its fee. Automatic claims have a 1 test VNTE fee cap. Desktop and the CLI use `https://rpc.vanite.org` by default. Desktop automatically uses its bundled node for bounty lookups and claims once that node is synced. A pool miner can do this without installing a node. Personal and friend searches need only the TLS pool connection.

The pool counts qualifying shares toward the same PPLNS window and hourly payouts. A bounty pays the finder wallet through a separate on-chain claim, even when the matched address does not win a block.

### Connection settings

| Miner setting | Value |
|---|---|
| Network | Vanite public testnet v3 |
| Recommended endpoint (TLS) | `stratum+tls://pool.vanite.org:3443` |
| Alternative endpoint (plain TCP) | `stratum+tcp://pool.vanite.org:3333` |
| Miner-selected search (TLS only) | `stratum+tls://pool.vanite.org:3444` |
| Stratum profile | `vanite/1` on 3333 and 3443, `vanite/search/1` on 3444 |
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

Ports 3333 and 3443 serve shared block-reward jobs. Subscribe with `mining.subscribe(["vanite/1"])`, then authorize with `mining.authorize([worker, "x"])`. On the TLS search port, subscribe with `["vanite/search/1", blinded_base, work_tag]` and authorize the same way. Each connection receives a three-byte counter prefix and five writable counter bytes. To change an active search, call `mining.set_search([blinded_base, work_tag])` and wait for a matching clean job.

`mining.set_difficulty` announces the expected number of candidate evaluations per share for the next job on that connection. Keep each job’s target until the job expires. Workers on the same payout address may receive different targets.

`mining.notify` supplies the job ID, the 205-byte preheader as hex, the 160-bit share target as hex, and a clean-jobs flag. Evaluate the original preheader using VanityPoW. Submit a qualifying counter with `mining.submit([worker, job_id, counter])`, formatting the full counter as 16 lowercase big-endian hex digits, including the assigned prefix. Use the worker name exactly as authorized. A successful submit returns `result: true`. [VanityPoW specification](PROTOCOL.md)
