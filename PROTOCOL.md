# Vanite public testnet v3 protocol

Vanite is a standalone Polkadot SDK chain with probabilistic proof-of-work settlement. The public genesis is `0x0d07c2c24eba3c6adebcfa2145a63edcf60dc0a573f5483560eeedcfacfe49d1`. The spec version and transaction version are both 3. Each release node embeds the raw genesis storage and runtime Wasm. The peer protocol ID is `vanite-public-v3`. The difficulty anchor is December 4, 2026 at 16:00 UTC. [Public network files](https://github.com/Vanite-VNTE/vanite-node/tree/v0.3.0/network)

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

Use secp256k1 and the candidate equations in the whitepaper. The domain strings have a single trailing zero byte. Validate the curve point, the counter, the parent-derived target and the full SDK block. A timestamp must strictly exceed the parent time and may be at most 120 seconds ahead of the importer's wall clock. The address `a` is eligible when `int(a) <= T`. The work credited to that block is `floor(2^160/(T+1))`. The greatest cumulative work wins, with the incumbent retained on ties. [Work verifier](https://github.com/Vanite-VNTE/vanite-node/blob/v0.3.0/node/src/pow.rs)

## Target and issuance

Genesis contains time `1796400000` and a 20-byte target derived from 500,000,000 launch candidates per second. At parent height `h` and parent timestamp `p`, compute the following with signed integers. At genesis use the anchor time for `p`. `trunc0` truncates toward zero, arithmetic right shift rounds toward negative infinity, and the upper clipping bound is `2^160-1`.

~~~text
T0     = floor(2^160 / (500000000 * 60)) - 1
e      = trunc0((p - 1796400000 - 60*h) * 65536 / 600)
k      = e >> 16
f      = e - k*65536
factor = 65536 + ((195766423245049*f + 971821376*f^2
                   + 5127*f^3 + 2^47) >> 48)
T      = clip(floor(T0 * factor * 2^(k-16)), 1, 2^160-1)
~~~

Balances are unsigned 64-bit atom amounts. One VNTE is 100,000,000 atoms. Genesis issuance is zero. Height zero has no subsidy. For height `h >= 1`, shift `5,000,000,000` right by `floor((h-1)/2,100,000)` and interpret shifts beyond the available bits as zero. At block finalization the runtime credits the job recipient with the subsidy and the fees charged to included transactions, including dispatch failures. Its supply ceiling is `21,000,000,000,000,000` atoms. The integer subsidy schedule sums to `20,999,999,976,900,000` atoms. [Monetary rules](https://github.com/Vanite-VNTE/vanite-node/blob/v0.3.0/pallets/vanity-bounties/src/issuance.rs)

## Signed transactions and fees

V3 uses SDK signed version-4 extrinsics. The signer is an H160 account derived from the last 20 bytes of Keccak-256 of the 64 bytes encoding the uncompressed secp256k1 x and y coordinates. The signature is 65-byte recoverable ECDSA with canonical low S. The signed payload binds the runtime and transaction versions, genesis, era, checkpoint, nonce, tip and call. The reference wallet uses a mortal 64-block era and zero tip. [Runtime and signed extensions](https://github.com/Vanite-VNTE/vanite-node/blob/v0.3.0/runtime/src/lib.rs) · [Reference signer](https://github.com/Vanite-VNTE/vanite-tools/blob/v0.8.0/vanite/sdk_tx.py)

The SDK validates weight, nonce and ability to pay. Inclusion consumes the account nonce and incurs an SDK fee even if the call fails during dispatch. The fee includes the base extrinsic charge, encoded length and execution weight, plus any tip. The author receives collected fees. `vanity_fee` quotes an encoded extrinsic at a specified block. `vanity_outcomes` reports success and the charged fee for included extrinsics. The reference wallet caps its approved fee at one VNTE.

| Pallet 2 call index | Call | SCALE arguments in order |
|---|---|---|
| 0 | Transfer | Recipient H160, amount u64 |
| 1 | Open | Compressed 33-byte buyer point, kind u8, bounded ASCII pattern vector, principal u64, lifetime u32 |
| 2 | Claim | Bounty ID H256, 32-byte scalar, 205-byte preheader, counter u64 |
| 3 | Refund | Bounty ID H256 |

Fixed-width SCALE integers are little-endian. Curve scalars and the numeric fields *inside* the PoW preheader use big-endian encoding. The SDK extrinsic hash is Blake2b-256 of the complete SCALE extrinsic. The bounty ID is Blake2b-256 over the ASCII domain `Vanite/v3/bounty` followed by one zero byte, the genesis hash, the funder's 20-byte address, the SCALE opening arguments and the signed account nonce encoded as a little-endian u64. [Bounty calls](https://github.com/Vanite-VNTE/vanite-node/blob/v0.3.0/pallets/vanity-bounties/src/lib.rs)

## Bounty transitions

At opening height O the runtime holds at least one VNTE and sets H = O + lifetime. Lifetimes span 6 to 1,440 blocks. Pattern kind 1 is a prefix and kind 2 is a suffix. Each pattern contains one to forty lowercase hexadecimal digits and matches the address displayed without its `0x` prefix.

| State | Condition | Ledger result |
|---|---|---|
| Absent | Funded signed opening succeeds | Hold the principal and index the identifier at H. |
| Open | O < claim height < H and the signed finder's proof matches | Pay the signer from the hold. Store the offset and receipt in the paid record. |
| Open, due | Height reaches H and the record is processed | Release the held principal to the funder and remove the record and deadline entry. |
| Paid, due | Height reaches H and the record is processed | Remove the receipt and deadline entry. The historical receipt remains in archive state. |

The miner chooses a secret blind r and searches with B = X + rG, where X is the buyer's public point. The preheader extra nonce is the first 16 bytes of SHA-256 of the domain `Vanite/v3/finder-work` followed by one zero byte, the genesis hash, bounty ID, signing finder H160 and compressed B. The claim supplies the nonzero scalar t, preheader and counter. The runtime recomputes the mined point and requires equality with X + tG, then checks the approved pattern. The vanity match can be valid independently of whether that address also wins a block. [Work and claim verification](https://github.com/Vanite-VNTE/vanite-node/blob/v0.3.0/pallets/vanity-bounties/src/wire.rs)

Each block processes up to 32 due records in deadline order. Any signed account can request settlement of a due record. The transaction pool tags competing valid claims by bounty ID. Consensus pays the first valid claim included on the selected branch. The buyer recovers from the paid record, including the archive state immediately before H after cleanup.

The reference finder waits for three confirmations of the canonical opening and checks that more than three blocks remain before H. It reads eligibility from the configured wallet RPC before signing locally and rechecks before submission or retry. With the public RPC, the finder relies on the gateway's view of the chain. The SDK fee request contains the signed claim, so the gateway sees its offset before broadcast. Broadcasting the claim discloses the offset to peers. Delay, exclusion or a later reorganization can leave the buyer with the address key and the finder unpaid. [Wallet RPC and local-node settings](TESTNET.md#public-wallet-rpc) · [V3 security findings](TESTNET-V3.md)
