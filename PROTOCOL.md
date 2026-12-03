# Vanite public testnet protocol

The network is a standalone Polkadot SDK chain with probabilistic proof-of-work settlement. The genesis block hash is `0x695032bed18c99235e1f373a0621dadaebf0bbbcfc51e863dfbb26c58f50c290`. The runtime spec version is 2 and the transaction version is 1. Each release node embeds the raw genesis storage, including its original runtime Wasm. The display name and VNTE ticker are chain-spec properties outside storage. The peer protocol ID is `vanitypow-bounty-v2`. [Network files](https://github.com/Vanite-VNTE/vanite-node/tree/main/network)

## Block and work verification

The SDK hashes SCALE headers with Blake2b-256. A work proposal includes exactly one pre-runtime digest with engine ID `pow_`. The SCALE-encoded job consists of a little-endian u64 timestamp, a 20-byte reward address, a 33-byte compressed secp256k1 base and a 16-byte extra nonce. The winner appends a seal with the same engine ID containing one SCALE u64 counter. An unsealed header commits to the state root, extrinsics root and existing digests.

Consensus constructs the following 205 bytes. Multi-byte integers in this table are unsigned big-endian. The parent height starts at zero for genesis.

| Offset | Bytes | Value |
|---:|---:|---|
| 0 | 4 | Puzzle version 1 |
| 4 | 32 | Genesis block hash |
| 36 | 8 | Parent height plus one |
| 44 | 32 | Parent block hash |
| 76 | 32 | Hash of the unsealed SDK header |
| 108 | 8 | Candidate timestamp in Unix seconds |
| 116 | 20 | Native reward recipient |
| 136 | 33 | Compressed base B |
| 169 | 16 | Extra nonce |
| 185 | 20 | Current target T |

Use secp256k1 and the candidate equations in the whitepaper. The domain strings have a single trailing zero byte. Validate the curve point, the counter, the parent-derived target and the full SDK block. A timestamp must strictly exceed the parent time and may be at most 120 seconds ahead of the importer's wall clock. The address `a` is eligible when `int(a) <= T`. The work credited to that block is `floor(2^160/(T+1))`. The greatest cumulative work wins, with the incumbent retained on ties. [Work verifier](https://github.com/Vanite-VNTE/vanite-node/blob/main/node/src/pow.rs)

## Target and issuance

Genesis contains time `1796249768` and a 20-byte target derived from 500,000,000 launch candidates per second. At parent height `h` and parent timestamp `p`, compute the following with signed integers. At genesis use the anchor time for `p`. `trunc0` truncates toward zero, arithmetic right shift rounds toward negative infinity, and the upper clipping bound is `2^160-1`.

~~~text
T0     = floor(2^160 / (500000000 * 60)) - 1
e      = trunc0((p - 1796249768 - 60*h) * 65536 / 600)
k      = e >> 16
f      = e - k*65536
factor = 65536 + ((195766423245049*f + 971821376*f^2
                   + 5127*f^3 + 2^47) >> 48)
T      = clip(floor(T0 * factor * 2^(k-16)), 1, 2^160-1)
~~~

Balances are unsigned 64-bit atom amounts. One VNTE is 100,000,000 atoms. Genesis issuance is zero. Height zero has no subsidy. For height `h >= 1`, shift `5,000,000,000` right by `floor((h-1)/2,100,000)` and interpret shifts beyond the available bits as zero. At block finalization the runtime credits the job recipient with the subsidy and the fees collected from successful transactions. Its supply ceiling is `21,000,000,000,000,000` atoms. The integer subsidy schedule sums to `20,999,999,976,900,000` atoms. [Monetary rules](https://github.com/Vanite-VNTE/vanite-node/blob/main/pallets/vanity-bounties/src/issuance.rs)

## Native transactions

`||` concatenates bytes. `uN` means an unsigned big-endian integer of width N bits. `genesis` and `id` are 32 bytes each. Public-key fields use compressed SEC1. An ordinary account is the last 20 bytes of Keccak-256 of its uncompressed coordinates, excluding the SEC1 prefix. Nonces begin at zero, must equal the sender's stored next nonce, and increment on success. The signed fee field determines the fee. The reference wallet selects one VNTE per transaction.

| Operation | Unsigned payload in signing order |
|---|---|
| Transfer | Transfer domain, genesis, sender key, 20-byte recipient, amount u64, fee u64, nonce u64 |
| Open | Bounty domain, genesis, tag `01`, sender key, fee u64, nonce u64, buyer job key, kind u8, pattern length u16, ASCII pattern, principal u64, lifetime u32 |
| Reserve | Bounty domain, genesis, tag `02`, sender key, fee u64, nonce u64, bounty ID, compressed offset point, 64-byte proof |
| Reveal | Bounty domain, genesis, tag `03`, sender key, fee u64, nonce u64, bounty ID, 32-byte offset scalar |

The transfer domain is the ASCII literal `VanityPoW/labchain-v1/transaction` followed by `00` hex. The bounty domain is `VanityPoW/bounty-v1/transaction` followed by `00` hex. Sign SHA-256 of the unsigned payload using secp256k1 ECDSA. Append one byte containing the DER signature length and the canonical low-S DER signature itself. Transaction and opening IDs are SHA-256 of the complete signed wire. The pallet accepts at most 512 wire bytes. SDK submission wraps the wire as a bounded SCALE byte vector in `Bounties::submit` (pallet 2, call 0), in a general version-5 extrinsic with extension version zero. [Wire format](https://github.com/Vanite-VNTE/vanite-node/blob/main/pallets/vanity-bounties/src/wire.rs)

## Bounty transitions

| Current state | Condition | New state and ledger effect |
|---|---|---|
| Absent | Positive principal, 6–1,440 block lifetime, expiry bucket has capacity | Open. Hold the principal against the funder and index it at refund height H. |
| Open | Opening height < R <= H−5, match and finder proof verify | Reserved. Store the finder key, offset point and height R. |
| Reserved | R < D < H, nonzero canonical scalar t with compressed tG equal to the reserved point | Paid. Transfer or release the held amount to the recorded finder. Remove the expiry entry. |
| Open or reserved | Beginning of block H | Expired. Release the full principal to the funder. |

At most 32 unresolved bounties may share a refund height. Pattern kind 1 is a prefix and kind 2 is a suffix. Match one to forty lowercase ASCII hex digits against the 40-digit address with no `0x` prefix. BIP340 verifies the offset proof under the x-coordinate of U over `SHA256(domain || genesis || id || F || U)`, where the domain is `VanityPoW/bounty-v1/reservation` plus the trailing zero. The message binds both compressed parity bytes. The finder's reservation envelope and the delivery envelope each have their own ordinary signature and fee. A delivery signer may differ from the payee. [Ledger transitions](https://github.com/Vanite-VNTE/vanite-node/blob/main/pallets/vanity-bounties/src/lib.rs)

Nodes run the native authorization check against chain state and validate transactions again at execution. A recipient of a reservation can immediately compute the vanity address from X and U. A recipient of a delivery can read t before inclusion, and the buyer can then derive the spending key. The finder receives the principal only when delivery succeeds on the selected branch. Late delivery, exclusion or a reorganization can leave the buyer with the key and the finder unpaid.

The reference finder requires at least 16 blocks remaining to begin a claim with an empty pool. Its reservation check requires remaining blocks greater than its three confirmations plus a margin of at least twelve blocks. Its reveal check includes head, reservation, peer and sync information reported by its node. Pool traffic can extend the margin. These are participant policies. The block validity limits are given in the table above.
