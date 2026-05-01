# NFToken — EIP-712 Signature-Based NFT Mint

An ERC-721 contract that supports gasless minting via EIP-712 typed-data signatures.
The holder signs an off-chain `Mint` message; an authorized minter submits the
signature on-chain to mint the NFT to the holder.

## Structure

This repo contains two iterations of the contract for reference.

| Folder | Description |
|---|---|
| `01-original/` | Initial single-mint version — the simpler contract |
| `03-current/` | Latest version with a Python signature helper, env-driven config, and Remix workspace settings |

Both expose `sigMint(to, uri, nonce, deadline, sig)` that verifies an EIP-712
signature and mints to `to`.

## Quick start

### Compile & deploy

The contract is written for Remix IDE. Open Remix, paste
`contracts/NFToken.sol`, compile with Solidity ^0.8.27 and deploy. Constructor
takes `(minter, name, symbol)`.

### Generate a Mint signature

```bash
cd 03-current
pip install -r requirements.txt
cp .env.example .env   # fill in PRIVATE_KEY, CHAIN_ID, VERIFYING_CONTRACT, URI
python test_signature.py
```

Output is a hex signature you can pass to `sigMint()` from the minter account.

## Flow

```
User (off-chain)                  Minter (on-chain)
  │                                    │
  │ 1. signTypedData(Mint{to, uri,     │
  │                  nonce, deadline}) │
  │ ─────────────────────────────────▶ │
  │                                    │
  │                              2. sigMint(...) verifies:
  │                                    - msg.sender == minter
  │                                    - block.timestamp ≤ deadline
  │                                    - nonce == nonces[to]
  │                                    - ECDSA.recover(digest, sig) == to
  │                                    - mint NFT to `to`
```

Replay protection via per-`to` `nonces[]`. Deadline guards against stale
signatures. The minter role is single-address and transferable
(`transferMintership` / `renounceMinter`).

## Dependencies

- OpenZeppelin Contracts ^5.4.0 (`ERC721`, `EIP712`, `ECDSA`)
- Python: `eth-abi`, `eth-keys`, `eth-utils`

## License

MIT
