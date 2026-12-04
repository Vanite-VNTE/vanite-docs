# Vanite local testnet v3

The local node starts from an empty genesis with eight VNTE decimal places, H160 secp256k1 accounts and the existing PoW subsidy schedule. Build the `testnet-v3` branches of `vanite-node` and `vanite-tools`. Run the archive node on loopback port 9946. Mine on that node to obtain the first funds. The local rehearsal genesis is `0x0dbc02ba297bf231e33bb7bd4f37a89812d1f666536efa8f8efc90eff796e804`. Its initial target is intentionally easy for CPU testing.

## Transactions and fees

The outer transaction is a signed SDK v4 extrinsic. Its signed extensions cover the runtime spec and transaction versions, genesis, era, nonce, dispatch weight and transaction payment. The reference wallet signs mortal transactions using a 64-block era and a zero tip. Its trusted validator checks the fixed eight-decimal denomination. Other participants can sign a tip. Transaction payment charges for encoded length and execution weight, and the PoW author receives the fees. A dispatched failure still pays the SDK fee. The wallet and explorer use the block's dispatch events to report the outcome.

## Bounty work and delivery

An opening locks at least one VNTE and specifies a buyer point, prefix or suffix, reward, and lifetime of 6–1,440 blocks. The bounty ID hashes the genesis, funder, SCALE opening terms and signed account nonce. A finder generates a private blinding scalar and adds its public point to the buyer point. The 16-byte extra nonce commits to the domain `Vanite/v3/finder-work\0`, genesis, bounty ID, finder account and compressed blinded base using the first 16 bytes of SHA-256. The existing CPU and GPU workers search the usual PoW preheader and counter.

The signed claim contains the bounty ID, nonzero offset, full 205-byte preheader and 64-bit counter. The runtime recomputes the finder tag and the complete curve point, checks that the buyer point plus the offset gives that same point, and checks the approved pattern. Successful dispatch transfers the held reward to the signer and records the scalar in the same transaction. The buyer adds the scalar to the private job key and verifies the derived address before exporting.

Claims get a per-bounty pool conflict tag and reserved operational block capacity. At the refund height, claim validity ends. The chain clears up to 32 due records per block in deadline order. Any signed account may request settlement during a cleanup backlog. The buyer wallet recovers paid receipts from the canonical block immediately before the actual refund height, including when a reorganization moved the opening.

## Original security findings

| # | Severity | Finding | Local v3 change |
|---|---|---|---|
| 1 | High | Selected RPC can induce premature offset disclosure | The validating loopback node handles signing, fee queries, retries and submission. The signed claim binds the finder. |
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

PoW settlement is probabilistic. A buyer can learn a broadcast scalar even if the claim is later censored, expires, or is removed by a reorganization. The finder binding prevents another signer from collecting the reward with that same proof. Block producers control inclusion, and independent valid claims can still compete.

A split-key request copied before consumption is the same underlying secret on both machines. Keep one authoritative private request and use a fresh request for another address. Previously exported v2 keys that shared a base retain their original exposure. The local-v3 genesis starts a separate ledger.

The explorer's proxied deployment requires the actual ingress IP and one trusted hop that replaces forwarded client addresses. The local rehearsal uses provisional call weights and an easy PoW target. Public-network fee calibration, network parameters and rollout are separate release decisions.

## Local verification

Run `cargo test --locked --workspace` in the node repository. In the tools repository, `python -m unittest discover -v -s tests` runs the client tests. Set `VANITE_WORKER` to the native executable to include worker recovery. For the two-node rehearsal, run two local archive nodes with separate databases on RPC ports 9946 and 9947 and connect them over loopback. Set `VANITE_V3_INTEGRATION=1` and `VANITE_V3_SECOND_NODE=1` to include mining, transfer, claim, retry, refund, archive recovery, explorer indexing and peer synchronization checks. These integration tests create disposable wallets and mine blocks on the local genesis.
