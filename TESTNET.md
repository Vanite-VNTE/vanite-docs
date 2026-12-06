# Join Vanite public testnet v3

Download the x86-64 Desktop or CLI archive for your operating system. Install the node if you want to solo mine or independently validate the chain. Verify each archive against the SHA-256 manifest on its release page. V3 starts with zero issuance and a fresh database. Existing private keys still derive the same addresses. V2 balances, open jobs and pending transactions belong to the v2 chain. [Node 0.3.0](https://github.com/Vanite-VNTE/vanite-node/releases/tag/v0.3.0) · [Desktop and tools 0.7.0](https://github.com/Vanite-VNTE/vanite-tools/releases/tag/v0.7.0)

~~~sh
./vanite-node --chain public-v3 --base-path ./public-v3-data --database paritydb --sync full --no-mdns
~~~

On Windows run `.\vanite-node.exe` with the same arguments. The default public seed is `seed.vanite.org:30333`. Allow inbound TCP 30333 to accept peers on your own node. The node keeps archive state and provides JSON-RPC on loopback port 9946. To use your own node for the wallet, set **Node settings → Wallet and bounty RPC URL** to `http://127.0.0.1:9946`, or use `vanite-wallet --wallet-rpc http://127.0.0.1:9946 status`. [Seed operator cutover](https://github.com/Vanite-VNTE/vanite-node/blob/v0.3.0/SEED-V3.md)

## Mine with the public pool

In Desktop, choose **Miner → Pool (TLS)** and press **Start mining**. With the Reference Miner, run `vanite-miner --mode tls`. Both connect to `stratum+tls://pool.vanite.org:3443` and use your wallet’s receiving address by default. The pool charges a 0% fee. [Connection settings and payouts](POOL.md) · [Pool dashboard](https://pool.vanite.org/)

To search while earning shares, choose **Pool + search (TLS)** or run `vanite-miner --mode search --prefix cafe`. Port 3444 also accepts your friend’s public request and finder-bound bounty jobs. [Search while earning pool shares](POOL.md#search-while-earning-pool-shares)

## Verify your node

Query `chain_getBlockHash` with `[0]`. Expect `0x0d07c2c24eba3c6adebcfa2145a63edcf60dc0a573f5483560eeedcfacfe49d1`. Check peers and sync with `system_health`. Use `vanity_tip` for the selected height, hash and cumulative work. This PoW chain can report genesis as the finalized head while its selected chain advances.

| RPC method | Positional parameters | Result |
|---|---|---|
| `vanity_account` | Address, block hash or null | Spendable atoms, held atoms and next nonce |
| `vanity_bounty` | Opening ID, block hash or null | Job key, pattern, principal, deadlines and state |
| `vanity_issuance` | Subsidy height, block hash or null | Subsidy at that height and total issuance at the queried state |
| `vanity_getWork` | Object containing recipient, compressed base and 16-byte extra nonce | Proposed block, preheader and target |
| `vanity_submitWork` | Hex-encoded proposal, u64 counter | Imported block hash |
| `vanity_fee` | Signed SCALE extrinsic in hex, block hash or null | SDK fee quote in atoms |
| `vanity_outcomes` | Block hash | Extrinsic indexes, dispatch success and fees charged in atoms |
| `author_submitExtrinsic` | Encoded extrinsic | Submission acknowledgment |

## Wallets and bounties

Desktop and the CLI use `https://rpc.vanite.org` for public wallet and bounty operations. You can read balances, send VNTE, browse or post bounties, and claim pool search matches without a local node. Your wallet signs on your machine and submits signed transactions through the gateway. [Wallet RPC status](https://rpc.vanite.org/readyz)

Open Desktop or run `vanite-wallet address`. The default wallet directory is `~/.vanite-v3`. Mine test VNTE or receive it from another participant to fund an opening or pay a claim fee. Desktop displays spendable and held balances. Its wallet files tab creates password-encrypted backups. [Desktop startup](https://github.com/Vanite-VNTE/vanite-tools/blob/v0.7.0/desktop/START.md)

To import a standalone v2 wallet key, stop the old wallet, keep a private backup, and use a new directory. Substitute your original receiving address.

~~~sh
vanite-wallet --directory NEW_DIRECTORY import-v2 OLD_DIRECTORY --expect-address 0xYOUR_ADDRESS
vanite-wallet --directory NEW_DIRECTORY address
~~~

The imported key retains its address. V3 has its own balance and nonce. A v2 signed transaction can only execute on its original chain. [Wallet import and backup](https://github.com/Vanite-VNTE/vanite-tools/blob/v0.7.0/README.md#wallet)

A buyer can post a suffix bounty worth 5 test VNTE with `vanite-wallet post suffix cafe 5 720`. The buyer funds the principal and the quoted opening fee. In Desktop the finder selects the listing, mines for its pattern, then chooses **Claim match**. A single signed finder-bound claim costs one SDK transaction fee. The finder needs spendable VNTE for that fee. The wallet checks the original terms, opening confirmations and time remaining. Use `vanite-wallet recover ID` for a paid address. Unpaid principal becomes refundable at the signed deadline. [Bounty rules](PROTOCOL.md#bounty-transitions)

## Search for a friend

A friend can mine a vanity address for its owner while collecting block rewards at their own address. This direct exchange requires no bounty or chain fee.

1. The owner creates a fresh private request for exactly one address with `vanite-wallet create-request my-request --prefix cafe`. Share only `my-request/public-request.json`.
2. The finder runs `vanite-miner --prefix cafe --public-request public-request.json` with the agreed prefix and the received public file. Return the matching receipt to the owner.
3. The owner runs `vanite-wallet recover-receipt my-request RECEIPT_FILE`. The wallet verifies the approved pattern and writes the spending key in the original private directory. Create a new request directory for the next address.

The owner may also choose a suffix at request creation. For offline copies and recovery, keep one authoritative private request per address. [Miner and wallet guide](https://github.com/Vanite-VNTE/vanite-tools/blob/v0.7.0/README.md)
