# Join Vanite public testnet v3

Download the x86-64 Desktop or CLI archive for your operating system. Desktop includes an optional full node for solo mining and independent validation. A standalone node is also available for CLI users. Verify each archive against the SHA-256 manifest on its release page. V3 starts with zero issuance and a fresh database. Existing private keys still derive the same addresses. V2 balances, open jobs and pending transactions belong to the v2 chain. [Node 0.3.0](https://github.com/Vanite-VNTE/vanite-node/releases/tag/v0.3.0) · [Desktop and tools 0.8.0](https://github.com/Vanite-VNTE/vanite-tools/releases/tag/v0.8.0)

## Mine with the public pool

In Desktop, choose **Miner → Pool (TLS)** and press **Start mining**. With the Reference Miner, run `vanite-miner --mode tls`. Both connect to `stratum+tls://pool.vanite.org:3443` and use your wallet’s receiving address by default. The pool charges a 0% fee. [Connection settings and payouts](POOL.md) · [Pool dashboard](https://pool.vanite.org/)

To search while earning shares, choose **Pool + search (TLS)** or run `vanite-miner --mode search --prefix cafe`. Port 3444 also accepts your friend’s public request and finder-bound bounty jobs. [Search while earning pool shares](POOL.md#search-while-earning-pool-shares)

## Public wallet RPC

Desktop and the CLI default to `https://rpc.vanite.org` on public v3. You can read balances, send VNTE, browse or post bounties and claim pool search matches without installing a node. Signing happens on your machine. The gateway supplies the chain view and forwards signed transfers, bounty openings and finder claims. [Wallet RPC status](https://rpc.vanite.org/readyz)

Send one JSON-RPC 2.0 request per HTTPS POST. This read-only example returns the indexed height, block hash and genesis.

~~~sh
curl -sS https://rpc.vanite.org/ -H 'Content-Type: application/json' --data '{"jsonrpc":"2.0","id":1,"method":"vanity_tip","params":[]}'
~~~

| Wallet operation | RPC request |
|---|---|
| Read an account | `vanity_account` with an address and a canonical block hash |
| Browse bounties | `vanity_listBounties` with `[null, null]` for the first page. To continue, pass the returned `head.hash` and `next` cursor. |
| Look up a bounty | `vanity_bounty` with its opening ID and a canonical block hash |
| Quote a transaction fee | `vanity_fee` with the locally signed transaction and a canonical block hash |
| Submit a transaction | `author_submitExtrinsic` with the signed transfer, bounty opening or claim |

A signed claim contains the finder's offset. The wallet RPC receives it with the fee quote, before the transaction is broadcast. To check the chain yourself and obtain the quote locally, start Desktop’s bundled node and wait for **Synced**, configure an external node under **Full node → Connections…**, or use `vanite-wallet --wallet-rpc http://127.0.0.1:9946 status` with your own synced node. [Bounty disclosure and payment](PROTOCOL.md#bounty-transitions)

## Run your own node

In Desktop, open **Full node → Start node**. Once it shows **Synced**, Desktop uses it for wallet operations, bounties and solo mining. Pool work continues through the selected Stratum endpoint. Stopping the bundled node returns wallet requests to the configured RPC.

For a standalone node, extract the node archive and run the following command.

~~~sh
./vanite-node --chain public-v3 --base-path ./public-v3-data --database paritydb --sync full --no-mdns
~~~

On Windows run `.\vanite-node.exe` with the same arguments. The default public seed is `seed.vanite.org:30333`. Allow inbound TCP 30333 to accept peers. The node keeps archive state and serves JSON-RPC on loopback port 9946. Solo mining connects to this node for work. [Seed operator cutover](https://github.com/Vanite-VNTE/vanite-node/blob/v0.3.0/SEED-V3.md)

### Verify your node

Query your node's loopback RPC with `chain_getBlockHash` and `[0]`. Expect `0x0d07c2c24eba3c6adebcfa2145a63edcf60dc0a573f5483560eeedcfacfe49d1`. Check peers and sync with `system_health`. The node's `vanity_tip` includes the selected height, hash and cumulative work. This PoW chain can report genesis as the finalized head while its selected chain advances. The methods below are served by the full node.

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

Open Desktop or run `vanite-wallet address` to get your receiving address. The default wallet directory is `~/.vanite-v3`. To fund a bounty or a claim fee, request test VNTE from the faucet, mine it, or receive it from another participant. Under **Wallet → Manage addresses**, create an address, import a private key from text or a file, or export the selected address’s key. The raw `.hex` export is unencrypted and grants spending access. **Wallet files → Back up wallet…** creates a password-encrypted backup for all your addresses. Existing v3 wallets open with their original address and history. [Testnet faucet](https://explorer.vanite.org/faucet) · [Desktop startup](https://github.com/Vanite-VNTE/vanite-tools/blob/v0.8.0/desktop/START.md)

To import a standalone v2 wallet key, stop the old wallet, keep a private backup, and use a new directory. Substitute your original receiving address.

~~~sh
vanite-wallet --directory NEW_DIRECTORY import-v2 OLD_DIRECTORY --expect-address 0xYOUR_ADDRESS
vanite-wallet --directory NEW_DIRECTORY address
~~~

The imported key retains its address. V3 has its own balance and nonce. A v2 signed transaction can only execute on its original chain. [Wallet import and backup](https://github.com/Vanite-VNTE/vanite-tools/blob/v0.8.0/README.md#wallet)

A buyer can post a suffix bounty worth 5 test VNTE with `vanite-wallet post suffix cafe 5 720`. The buyer funds the principal and the quoted opening fee. In Desktop the finder selects the listing, mines for its pattern, then chooses **Claim match**. A single signed finder-bound claim costs one SDK transaction fee. The finder needs spendable VNTE for that fee. The wallet checks the original terms, opening confirmations and time remaining. Use `vanite-wallet recover ID` for a paid address. Unpaid principal becomes refundable at the signed deadline. [Bounty rules](PROTOCOL.md#bounty-transitions)

For automatic claims while mining, enable **Bounties → Auto-claim matches** for the finder address, or add `--auto-claim` to a Reference Miner solo or TLS pool search using `--bounty`. Auto-claim is off by default. Each claim can spend up to 1 test VNTE in network fees. Switching the selected Desktop address during mining keeps the current search and claim with the original finder.

## Search for a friend

A friend can search for the owner's vanity address while earning pool shares or solo block rewards at the finder's own payout address. This direct exchange requires no bounty or chain fee.

1. The owner creates a fresh private request for exactly one address with `vanite-wallet create-request my-request --prefix cafe`. Share only `my-request/public-request.json`.
2. The finder runs `vanite-miner --mode search --prefix cafe --public-request public-request.json` with the agreed prefix and public file. To solo mine through a local node, use `--mode solo` in the same command. Return the matching receipt to the owner.
3. The owner runs `vanite-wallet recover-receipt my-request RECEIPT_FILE`. The wallet verifies the approved pattern and writes the spending key in the original private directory. Create a new request directory for the next address.

The owner may also choose a suffix at request creation. For offline copies and recovery, keep one authoritative private request per address. [Miner and wallet guide](https://github.com/Vanite-VNTE/vanite-tools/blob/v0.8.0/README.md)
