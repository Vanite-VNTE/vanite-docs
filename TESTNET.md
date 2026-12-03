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

The reference programs use a local node by default. Install the reference tools, then use `vanite-wallet address` to create a testnet account locally. To use an existing reference wallet, pass `--directory` pointing to its participant data directory. Back up this directory privately. It contains the account secret, independent buyer job keys and any saved finder offsets. Knowledge of an account address alone does not restore those secrets. [Tools and installation](https://github.com/Vanite-VNTE/vanite-tools)

`vanite-miner --gui` opens the desktop miner. Start mining with personal address search off for block rewards alone. To find a bounty while mining, open the marketplace, select an open listing and start its search. After a match, use **Claim match** while the wallet still has time to reserve, confirm and deliver. Fund the finder wallet for both transaction fees. Confirm payment on your own selected chain.

A buyer can open a suffix bounty worth 5 test VNTE for 720 blocks with `vanite-wallet post suffix cafe 5 720`. The reference wallet uses a 1 VNTE opening fee in addition to the principal. The buyer can recover the final key after payment with `vanite-wallet recover ID`. Keep the recovered key file private. An unpaid bounty automatically unlocks at its refund height.
