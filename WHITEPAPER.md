# Vanite

## VanityPoW and split-key address bounties

Vanite contributors · Public testnet · December 2026

### Abstract

Vanite is a standalone proof-of-work blockchain whose mining loop produces secp256k1 addresses. Each candidate can satisfy a network difficulty target, a buyer's vanity pattern, both conditions, or neither. The network validates a block from one counter and its committed header. A buyer can offer VNTE for a prefix or suffix and keep sole control of the resulting spending key. The miner can switch between ordinary block mining and bounty search without changing the rules for validating blocks.

### What the buyer and miner exchange

A buyer generates a fresh secret scalar and publishes its public point, an address pattern, the reward, and a block deadline. A finder searches using a blinded point. On a match, the finder reserves the bounty by proving knowledge of a secret offset. A later transaction reveals that offset and moves the locked principal to the recorded finder. Combining the offset with the original secret gives the buyer the private key.

The address becomes public at reservation. The buyer can spend from it after learning the offset. Settlement depends on inclusion in the selected proof-of-work chain. A finder who reveals near expiry, or whose payment disappears in a reorganization, can lose payment after disclosure. The protocol and the reference wallet address different parts of this risk.

### Network parameters

The public testnet denominates VNTE in 100,000,000 atoms. It starts with zero issuance, targets a 60-second block interval, and pays an initial subsidy of 50 VNTE. Each era lasts 2,100,000 blocks. A node derives its network identity from genesis and independently validates the history it receives. A bootnode supplies a route to potential peers and has no voting weight.

---

## The work behind a block

### Candidate construction

Let G generate the secp256k1 group of order n. A miner chooses a valid compressed curve point B and a 16-byte extra nonce. The 205-byte preheader P commits to the chain, parent, proposed SDK block, timestamp, reward recipient, B, extra nonce, and numeric target T. Two domain-separated SHA-256 digests produce the starting scalar s. SHA-256 outputs are read as unsigned big-endian integers.

~~~text
C   = SHA256("VanityPoW/v0.1/preheader" || 0x00 || P)
s   = 1 + int(SHA256("VanityPoW/v0.1/scalar" || 0x00 || C)) mod (n-1)
Q_i = B + ((s + i) mod n) G                 0 <= i < 2^64
A_i = last20(Keccak256(x(Q_i) || y(Q_i)))
~~~

Each coordinate occupies exactly 32 bytes. Infinity is ineligible. The address hash uses the original Keccak-256 padding. A candidate wins a block if its unsigned 160-bit address is at most T. Changing the reward recipient, search base or proposed header changes the challenge. Validators recompute one candidate. A miner may calculate adjacent points by repeatedly adding G and batch the field arithmetic across CPU or GPU lanes.

### Probability and incentives

Under the uniform-address model, block success has probability (T+1)/2^160 per candidate. An exact pattern of k hex digits has probability 16^(-k). For rate R candidates per second, the expected wait is 16^k/R seconds. The chance of still searching after m independent candidates is (1-16^(-k))^m. A ten-digit pattern at 300 million candidates per second averages about 61 minutes. No difficulty guarantees a minimum completion time.

Both predicates inspect the same address. A prefix rich in leading zeroes can overlap strongly with the network target. Expected block work and expected vanity work can each be calculated from their own predicate. Multiplying the two probabilities would additionally require independence. Security relies on the curve discrete-log assumption, the hash functions, and the cost of finding valid work. These assumptions give no hardware-neutrality guarantee.

---

## Address ownership and payment

### A split key

The buyer keeps x and opens a job for X=xG. The finder chooses an independent random scalar r for a search stream and uses B=X+rG. For candidate i, the finder knows t=(r+s+i) mod n. A usable match requires a nonzero t and a finite point. A node can check the resulting address from the public offset point U=tG.

~~~text
X + U = X + tG = B + (s + i)G
z     = (x + t) mod n                 buyer's final spending scalar
~~~

The finder knows the offset and the final public point. Recovering z from that information requires recovering the buyer's secret. The buyer knows x and can verify a reservation, but recovering t from U is a discrete-log problem when the offset has sufficient entropy. An independent secret blind keeps an enumerable counter from exposing the offset. Participants generate fresh job keys and keep wallet signing keys independent of offsets.

### Who gets paid

A reservation carries the finder's compressed payout public key F, the full point U, and a BIP340 proof under U's x-only key. The proof signs a SHA-256 digest binding the chain genesis, bounty ID, F and U, including U's parity. An ordinary transaction signature also authenticates the sender. The first valid reservation included on the selected branch wins exclusivity. Copying it carries the same payee. Anyone who knows t can relay delivery, and the ledger pays the address derived from F.

At opening height O the chain locks the principal until H=O+L, where 6 <= L <= 1440. A reservation at R must satisfy O < R <= H-5. Delivery at D requires R < D < H and exact equality between the full encodings of tG and U. At the beginning of H the chain refunds an unsettled bounty. Each successful delivery or refund consumes the hold once on that branch.

### Disclosure policy

The reference wallet waits for three confirmations including the reservation block, checks an active peer and a synchronized head, and preserves at least twelve blocks of delivery margin with an allowance for pending traffic. It checks again before broadcasting a reveal, including when resuming a saved submission. A sufficiently deep reorganization, delayed inclusion or a misleading RPC endpoint can still separate disclosure from payment. Running a validating node lets a participant make that decision from its own selected chain.

---

## Consensus, issuance and participation

### Selecting a history

A validating node executes the FRAME runtime, checks the block's timestamp and PoW seal, and assigns the block integer work floor(2^160/(T+1)). It follows the valid branch with the greatest cumulative work and keeps its incumbent on equal work. New peer announcements and block downloads can bring a shorter branch with greater cumulative work. Block depth is a confidence measure. There is no independent finality vote in this testnet.

The testnet derives each target from an absolute schedule anchored in genesis. An interval ahead of schedule decreases the target. A delay increases it. A schedule error of 600 seconds corresponds to one factor of two before clipping and integer rounding. Each timestamp must exceed its parent's timestamp, and an importing node rejects a timestamp more than 120 seconds ahead of its clock.

### Issuance and fees

For height h >= 1, era e=floor((h-1)/2,100,000). The subsidy in atoms is floor(5,000,000,000/2^e). Block 2,100,000 still earns 50 VNTE. Block 2,100,001 earns 25 VNTE. With integer rounding the complete schedule issues 209,999,999.769 VNTE, below the 210,000,000 VNTE ceiling. The last one-atom subsidy is paid at height 69,300,000. Fees move existing coins to the block recipient. A bounty moves the buyer's previously issued coins to its finder.

### Participant software

The node implements networking, archive storage, PoW verification and the native ledger. The reference miner can work for a block reward alone, search a personal pattern, or select an on-chain bounty. The wallet signs locally and stores the buyer's job secret before submitting an opening. The read-only explorer queries blocks, accounts and bounties from a selected node. The v2 testnet supports literal lowercase hexadecimal prefixes and suffixes of one to forty digits.

### Further reading

The companion protocol specification gives the byte layout, exact integer target adjustment, transaction encoding, genesis identifier and RPC methods. The node source pins the Polkadot SDK revision used by the implementation. SEC 2 defines secp256k1 and BIP340 defines the reservation signature algorithm.

[Vanite protocol specification](PROTOCOL.md) · [Vanite node](https://github.com/Vanite-VNTE/vanite-node) · [Reference software](https://github.com/Vanite-VNTE/vanite-tools) · [SEC 2](https://www.secg.org/sec2-v2.pdf) · [BIP340](https://bips.dev/340/)
