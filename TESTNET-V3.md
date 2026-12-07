# Vanite public testnet v3

The public genesis is `0x0d07c2c24eba3c6adebcfa2145a63edcf60dc0a573f5483560eeedcfacfe49d1`. Its difficulty anchor is December 4, 2026 at 16:00 UTC. The bootstrap peer is `seed.vanite.org:30333`. Public v3 starts with zero issuance, eight VNTE decimal places and H160 secp256k1 accounts. Miners earn the first test VNTE. V2 balances, nonces and open bounties belong to the v2 ledger. Existing private keys still derive the same addresses.

Desktop and Reference Miner v0.8.0 use `https://rpc.vanite.org` for public wallet and bounty operations by default. Transactions are signed on your machine. In Desktop, choose **Full node → Start node** to validate the chain yourself. Once synced, the bundled v0.3.0 node serves wallets, bounties and solo mining. A standalone node is also available. [Desktop and Reference Miner v0.8.0](https://github.com/Vanite-VNTE/vanite-tools/releases/tag/v0.8.0) · [Node v0.3.0](https://github.com/Vanite-VNTE/vanite-node/releases/tag/v0.3.0) · [Wallet and node settings](TESTNET.md)

The 0% fee pool serves ordinary jobs on ports 3443 (TLS) and 3333 (TCP) using `vanite/1`. The dedicated TLS search port 3444 uses `vanite/search/1` so miners can earn pool shares while searching a personal pattern, a friend's request or a bounty. [Pool guide](POOL.md) · [Live pool dashboard](https://pool.vanite.org/)

## Transactions and fees

The outer transaction is a signed SDK v4 extrinsic. Its signed extensions cover the runtime spec and transaction versions, genesis, era, nonce, dispatch weight and transaction payment. The reference wallet checks the network's eight-decimal denomination and signs mortal transactions using a 64-block era and a zero tip. Other participants can sign a tip. Transaction payment charges for encoded length and execution weight, and the PoW author receives the fees. A dispatched failure still pays the SDK fee. The wallet and explorer use the block's dispatch events to report the outcome.

## Bounty work and delivery

An opening locks at least one VNTE and specifies a buyer point, prefix or suffix, reward, and lifetime of 6–1,440 blocks. The bounty ID hashes the genesis, funder, SCALE opening terms and signed account nonce. A finder generates a private blinding scalar and adds its public point to the buyer point. The 16-byte extra nonce commits to the domain `Vanite/v3/finder-work\0`, genesis, bounty ID, finder account and compressed blinded base using the first 16 bytes of SHA-256. The existing CPU and GPU workers search the usual PoW preheader and counter.

The signed claim contains the bounty ID, nonzero offset, full 205-byte preheader and 64-bit counter. The runtime recomputes the finder tag and the complete curve point, checks that the buyer point plus the offset gives that same point, and checks the approved pattern. Successful dispatch transfers the held reward to the signer and records the scalar in the same transaction. The buyer adds the scalar to the private job key and verifies the derived address before exporting.

Claims get a per-bounty pool conflict tag and reserved operational block capacity. At the refund height, claim validity ends. The chain clears up to 32 due records per block in deadline order. Any signed account may request settlement during a cleanup backlog. The buyer wallet recovers paid receipts from the canonical block immediately before the actual refund height, including when a reorganization moved the opening.

## Original security findings

The table records the v3 launch behavior. Desktop and Reference Miner v0.7.0 added the public wallet RPC option described below.

| # | Severity | Finding | V3 change |
|---|---|---|---|
| 1 | High | Selected RPC can induce premature offset disclosure | The launch wallet signed locally and used the participant's loopback node for eligibility, fee queries and submission. The signed claim binds the finder. |
| 2 | High | Untrusted decimals change signed transfer amounts or fees | The wallet requires eight decimals and converts amounts locally. |
| 3 | Medium | Cheap openings fill a shared 32-slot expiry bucket | Each funded opening gets a separately keyed deadline. Refunds also have a permissionless settlement call. |
| 4 | Medium | A replacement reservation can redirect a disclosed offset | The mined work commits to the finder and the specific bounty terms. |
| 5 | Medium | Zero-fee bounties leave lasting state | Openings pay SDK fees, hold a minimum principal and are removed after their deadline. |
| 6 | Medium | Zero-fee activity creates permanent nonce entries | The runtime uses funded FRAME accounts and SDK nonce checks. |
| 7 | Medium | Reusing a direct buyer secret links multiple exported keys | Personal searches rotate secrets. Direct requests bind one delivery before export. Portable backups carry completed personal keys. |
| 8 | Medium | A single explorer client can exhaust shared lookups | Address and bounty routes share a per-client allowance ahead of the global upstream budget. |
| 9 | Medium | Expired listings accumulate indefinitely in live state | Bounded cleanup removes both the record and its deadline index. Archive state retains history. |
| 10 | Medium | Encrypted backups inherit readable POSIX permissions | POSIX archives are published from a 0600 inode. Windows archives use a protected owner ACL. |
| 11 | Medium | Conflicting reservations crowd block proposals | Reservations are removed. The pool tags competing claims by bounty and checks current eligibility. |
| 12 | Medium | A finder can withhold delivery and lock a listing | A listing stays available until a successful claim or expiry. |
| 13 | Medium | Fee-free transfers crowd deadline-bound claims | Transfers pay SDK fees. Claims have reserved capacity and the wallet uses a fixed block margin. |
| 14 | Medium | Stalled fork peers serialize recovery | Up to eight peers progress independently. FIFO waiting, bounded downloads and cooldowns preserve other peers' turns. |
| 15 | Low | A finder controls the pattern used during recovery | The private request stores the owner's mask. Recovery checks the derived address against it. |

## Remaining assumptions

The public wallet RPC supplies the chain view used to check a bounty. It receives the signed claim and its offset when the wallet requests a fee quote, before broadcast. To verify the chain yourself and keep the offset on your machine until broadcast, select your synced local node as the wallet RPC. [Wallet RPC settings](TESTNET.md#public-wallet-rpc)

PoW settlement is probabilistic. A buyer can learn a broadcast scalar even if the claim is later censored, expires, or is removed by a reorganization. The finder binding prevents another signer from collecting the reward with that same proof. Block producers control inclusion, and independent valid claims can still compete.

A split-key request copied before consumption contains the same secret on both machines. Keep one authoritative private request and use a fresh request for another address. Previously exported v2 keys that shared a base retain their original exposure.

The explorer's proxied deployment requires the actual ingress IP and one trusted hop that replaces forwarded client addresses. The opening public mining target uses the v2 launch estimate of 500 million candidates per second and a 60-second block interval. The network retargets as mining proceeds.

## Release verification

### Desktop and Reference Miner v0.8.0

The redesigned Desktop includes an optional full node, multiple wallet addresses, private-key import and export, and encrypted backups for the whole wallet. Desktop and the Reference Miner can automatically submit a bounty match found during solo mining or a TLS pool search. [v0.8.0 release and checksums](https://github.com/Vanite-VNTE/vanite-tools/releases/tag/v0.8.0) · [Wallet and node guide](TESTNET.md)

### Desktop and Reference Miner v0.7.0

All 43 client tests passed. A separate two-node rehearsal verified a transfer, bounty opening, TLS pool shares, claim, finder payment and buyer key recovery with the wallet's local node port closed. [v0.7.0 release](https://github.com/Vanite-VNTE/vanite-tools/releases/tag/v0.7.0)

### Public v3 launch rehearsal

The packaged Windows and Linux nodes synchronized across two machines. The 27 client tests covered mining, payment, claiming, wallet restart, key recovery, explorer indexing and peer synchronization. In a separate settlement run, 36 funded bounties had the same deadline. The nodes released 32 principals in the first block and four in the next. Both nodes agreed on the block hash and final held balance.

On the rehearsal's Xeon Gold 5215, the SDK charged 0.00432770 VNTE for a transfer, 0.45184770 for a one-character opening, and 0.40207670 for a finder claim. Each charge matched its prior quote. Eleven warm, loopback RPC replays of each accepted block gave median execution response times of 2.04 ms for an empty block, 2.98 ms for the transfer, 3.35 ms for the opening, 4.53 ms for the claim and 4.13 ms for the 32 refunds. These whole-block observations include database and RPC overhead. They establish a testnet baseline for these workloads. Full FRAME weight benchmarking and sustained public throughput remain unmeasured.

To repeat the checks, run `cargo test --locked --workspace` in the node repository. Use the explicit `--chain local-v3` profile for disposable nodes. Its easy target and genesis `0x0dbc02ba297bf231e33bb7bd4f37a89812d1f666536efa8f8efc90eff796e804` support CPU testing. Run two nodes with separate databases and connect them. Set `VANITE_NETWORK=local-v3`, `VANITE_WORKER` to the native worker, `VANITE_V3_INTEGRATION=1` and `VANITE_V3_SECOND_NODE=1`, then run `python -m unittest discover -v -s tests` in the tools repository. The primary wallet RPC is loopback port 9946. The second RPC defaults to loopback port 9947 and can be selected with `VANITE_V3_SECOND_RPC`.
