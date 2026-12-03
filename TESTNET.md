# Join the Vanite testnet

Download the node archive for your operating system from the node repository's Releases page. Compare its SHA-256 with the accompanying checksums. Extract the archive and start the executable in a terminal. The chain specification and bootnode are built in. [Node releases](https://github.com/Vanite-VNTE/vanite-node/releases)

~~~sh
./vanite-node --chain testnet --database paritydb --sync full
~~~

On Windows use `.\vanite-node.exe` with the same arguments. An existing v2 node can reuse its chain database with its original `--base-path`. Stop the existing process before a new process opens that directory. A fresh node verifies the same history by syncing from peers. The embedded genesis includes the original runtime.

Allow inbound **TCP 30333** to accept P2P connections. Wallets, miners and the explorer use **HTTP JSON-RPC on loopback port 9944**. Keep this operator interface local, or provide a restricted, TLS-protected gateway for remote clients. The node learns additional peers through SDK discovery. A first-time node needs a reachable peer. The current default specification lists one public bootnode. Operators can supply additional independent bootstrap addresses with `--bootnodes /dns4/HOST/tcp/30333/p2p/PEER_ID`.

## Verify your node

Query `chain_getBlockHash` with `[0]`. Expect `0x695032bed18c99235e1f373a0621dadaebf0bbbcfc51e863dfbb26c58f50c290`. `system_health` reports `peers` and `isSyncing`. Use `vanity_tip` for the selected height, block hash and cumulative work. PoW networks can report genesis as the finalized head while the selected chain advances.

| RPC method | Positional parameters | Result |
|---|---|---|
| `vanity_account` | Address, block hash or null | Spendable atoms, held atoms and next nonce |
| `vanity_bounty` | Opening ID, block hash or null | Job key, pattern, principal, deadlines and state |
| `vanity_issuance` | Subsidy height, block hash or null | Subsidy at that height and total issuance at the queried state |
| `vanity_getWork` | Object containing recipient, compressed base and 16-byte extra nonce | Proposed block, preheader and target |
| `vanity_submitWork` | Hex-encoded proposal, u64 counter | Imported block hash |
| `vanity_encodeTransaction` | Signed wire in hex | SCALE extrinsic for submission |
| `author_submitExtrinsic` | Encoded extrinsic | Submission acknowledgment |

## Wallets and bounties

Install the release kit with `python -m pip install .` in an active Python virtual environment. The kit installs the native worker alongside the miner, wallet and explorer commands. All three programs default to a local node. For a new account, run `vanite-wallet address`. [Tools and installation](https://github.com/Vanite-VNTE/vanite-tools)

For an existing desktop wallet, back up the whole participant directory privately, then run `vanite-wallet --directory OLD_DIRECTORY address` and compare the result with your original receiving address. A desktop directory contains `wallet/buyer-key.json`. A standalone v2 wallet instead contains a JSON file named for the genesis hash directly in its directory. Stop the old wallet, back it up, and import it into a fresh directory with the following commands. Substitute your original receiving address for `0xYOUR_ADDRESS`.

~~~sh
vanite-wallet --directory NEW_DIRECTORY import-v2 OLD_DIRECTORY --expect-address 0xYOUR_ADDRESS
vanite-wallet --directory NEW_DIRECTORY address
~~~

The offline import preserves the participant key, buyer job keys, saved finder offsets and pending signed transaction. Use the new directory with the miner and wallet. A pending transaction is sent only when you choose `resume`. Protect the wallet and backup with owner-only permissions. Both contain plaintext secrets.

`vanite-miner --gui` opens the desktop miner. Start mining with personal address search off for block rewards alone. To find a bounty while mining, open the marketplace, select an open listing and start its search. After a match, use **Claim match** while the wallet still has time to reserve, confirm and deliver. Fund the finder wallet for both transaction fees. Confirm payment on your own selected chain.

A buyer can open a suffix bounty worth 5 test VNTE for 720 blocks with `vanite-wallet post suffix cafe 5 720`. The reference wallet charges a 1 VNTE opening fee in addition to the principal. Consensus accepts 6–1,440 blocks. Reference finders need at least 16 blocks remaining just to start a claim, and a busy transaction pool raises that minimum. Allow additional blocks for the search itself.

As soon as the reservation reaches an RPC node or peer, its recipient can compute the address. A recipient of the reveal can read the offset before inclusion. Only a successful delivery on the selected branch pays the finder. The buyer can recover the final key after payment with `vanite-wallet recover ID`. Keep the recovered key file private. An unpaid bounty unlocks at its refund height.

## Search for a friend

You can search for a friend's vanity address while mining blocks. The finder receives block rewards at their usual address. The friend owns the vanity address. They can arrange the search directly without a bounty, transaction or fee.

1. The owner runs `vanite-wallet create-request my-request` offline and keeps the new folder private. They send the finder only `public-request.json` and their desired hexadecimal prefix.
2. The finder runs `vanite-miner --prefix cafe --public-request public-request.json`, substituting the agreed prefix and path. On a match, the miner prints the path to a receipt JSON file. The finder sends that file to the owner.
3. The owner runs `vanite-wallet recover-receipt my-request RECEIPT_FILE` offline. The wallet verifies the match and writes the spending key inside the original request folder.

The desktop miner offers **My requests** for creation and recovery. The finder can select **Choose file…**, enter the prefix and start mining. Use **Copy receipt path** on the matching row under **Vanity matches** to locate the file to return. [Miner and wallet guide](https://github.com/Vanite-VNTE/vanite-tools#search-for-a-friend)
