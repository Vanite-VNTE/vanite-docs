# Vanite

## VanityPoW and split-key address bounties

Vanite contributors · Public testnet v3 · December 2026

### Abstract

Vanite is a standalone proof-of-work blockchain whose mining loop produces secp256k1 addresses. Each candidate can satisfy a network difficulty target, a buyer's vanity pattern, both conditions, or neither. The network validates a block from one counter and its committed header. A buyer can offer VNTE for a prefix or suffix and keep sole control of the resulting spending key. The miner can switch between ordinary block mining and bounty search without changing the rules for validating blocks.

### What the buyer and miner exchange

A buyer generates a fresh secret scalar and publishes its public point, an address pattern, the reward and a lifetime in blocks. A finder searches using a blinded point and binds the work to the bounty and the finder's payout account. On a match the finder signs one claim containing the work and its secret offset. The runtime checks the claim and pays the signer from the buyer's held funds. The buyer combines the offset with the original secret to recover the private key.

Anyone who receives a broadcast claim can read the offset before a block includes it. The buyer can then derive the spending key. A late or excluded claim can give the buyer the key without paying the finder. A chain reorganization can also reverse a payment after disclosure.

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

The finder knows the offset and the final public point. Recovering z from that information requires recovering the buyer's secret. An independent secret blind keeps an enumerable counter from exposing the offset during a search. The reference wallet generates a fresh buyer secret for every bounty and every personal vanity address. Use one private request for each direct delivery. Copies of a request contain the same secret.

### Who gets paid

The search preheader carries a 16-byte tag derived from the chain genesis, bounty ID, finder's account and blinded base B. A signed claim supplies the offset t, the preheader and the candidate counter. The runtime recomputes the tag for the signer, checks that the mined curve point equals X+tG and verifies the resulting address against the buyer's pattern. Relaying the same signed claim preserves its payee.

At opening height O the chain holds at least one VNTE. A claim can succeed after O and before H=O+L, where 6 <= L <= 1440. The first valid claim included on the selected branch pays its signer. At H an unpaid bounty becomes refundable. Each block clears up to 32 due records in deadline order. Any signed account may settle an overdue record during a backlog.

### Disclosure policy

The reference wallet counts three confirmations including the opening block. It checks the approved terms, chain head, sync status and a three-block inclusion margin using the configured wallet RPC. The wallet signs locally and rechecks eligibility before submission or retry. A public gateway sees the claim offset in the signed fee request, before broadcast. A finder using their own synced node obtains that quote locally. Delayed inclusion and reorganizations can still leave a finder unpaid after disclosure.

---

## Consensus, issuance and participation

### Selecting a history

A validating node executes the FRAME runtime, checks the block's timestamp and PoW seal, and assigns the block integer work floor(2^160/(T+1)). It follows the valid branch with the greatest cumulative work and keeps its incumbent on equal work. New peer announcements and block downloads can bring a shorter branch with greater cumulative work. Block depth is a confidence measure. There is no independent finality vote in this testnet.

The testnet derives each target from an absolute schedule anchored in genesis. An interval ahead of schedule decreases the target. A delay increases it. A schedule error of 600 seconds corresponds to one factor of two before clipping and integer rounding. Each timestamp must exceed its parent's timestamp, and an importing node rejects a timestamp more than 120 seconds ahead of its clock.

### Issuance and fees

For height h >= 1, era e=floor((h-1)/2,100,000). The subsidy in atoms is floor(5,000,000,000/2^e). Block 2,100,000 still earns 50 VNTE. Block 2,100,001 earns 25 VNTE. With integer rounding the complete schedule issues 209,999,999.769 VNTE, below the 210,000,000 VNTE ceiling. The last one-atom subsidy is paid at height 69,300,000. Fees move existing coins to the block recipient. A bounty moves the buyer's previously issued coins to its finder.

### Participant software

The node validates work and archives the ledger. Solo miners request work from a node. Pool miners can earn shares while searching a personal pattern, a friend's request or a bounty on the TLS search port. The pool distributes block rewards by the difficulty of shares in its pay-per-last-N-shares window. A successful bounty claim pays the signing finder. The wallet stores the buyer's secret before submitting an opening. It signs locally and uses the public wallet RPC by default. The explorer indexes included transactions and their fees. V3 bounties accept lowercase hexadecimal prefixes and suffixes of one to forty digits.

### Further reading

The protocol specification gives the preheader layout, target adjustment, SDK transaction encoding and genesis identifier. The testnet guide lists the RPC methods. The node source pins the Polkadot SDK revision. SEC 2 defines the secp256k1 curve.

[Protocol specification](PROTOCOL.md) · [Testnet and RPC guide](TESTNET.md) · [Pool guide](POOL.md) · [Node source](https://github.com/Vanite-VNTE/vanite-node/tree/v0.3.0) · [Reference software](https://github.com/Vanite-VNTE/vanite-tools/tree/v0.8.0) · [SEC 2](https://www.secg.org/sec2-v2.pdf)
