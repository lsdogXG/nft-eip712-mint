"""
EIP-712 signature generation example for NFToken.sigMint().

This script demonstrates how a holder signs a typed Mint message,
which the on-chain minter can then submit to mint an NFT to the holder.

Usage:
    cp .env.example .env
    # Fill in PRIVATE_KEY, CHAIN_ID, VERIFYING_CONTRACT, URI
    python test_signature.py
"""

import os
import time
from eth_abi import encode
from eth_keys import keys
from eth_utils import keccak, to_checksum_address

# ====== Read from environment ======
PRIVATE_KEY = os.environ.get("PRIVATE_KEY", "")
EIP712_NAME = "NFToken"
EIP712_VERSION = "1"
CHAIN_ID = int(os.environ.get("CHAIN_ID", "0"))
VERIFYING_CONTRACT = os.environ.get("VERIFYING_CONTRACT", "")
URI = os.environ.get("URI", "ipfs://example.json")
NONCE = int(os.environ.get("NONCE", "0"))
DEADLINE = int(time.time()) + 3600


def hex0x(b: bytes) -> str:
    return "0x" + b.hex()


def main() -> None:
    if not PRIVATE_KEY or not VERIFYING_CONTRACT or not CHAIN_ID:
        raise SystemExit(
            "Set PRIVATE_KEY, CHAIN_ID and VERIFYING_CONTRACT in your environment."
        )

    verifying_contract = to_checksum_address(VERIFYING_CONTRACT)
    priv = keys.PrivateKey(bytes.fromhex(PRIVATE_KEY[2:] if PRIVATE_KEY.startswith("0x") else PRIVATE_KEY))
    to_addr = priv.public_key.to_checksum_address()

    EIP712DOMAIN_TYPEHASH = keccak(
        text="EIP712Domain(string name,string version,uint256 chainId,address verifyingContract)"
    )
    domain_separator = keccak(
        encode(
            ["bytes32", "bytes32", "bytes32", "uint256", "address"],
            [
                EIP712DOMAIN_TYPEHASH,
                keccak(text=EIP712_NAME),
                keccak(text=EIP712_VERSION),
                CHAIN_ID,
                verifying_contract,
            ],
        )
    )

    MINT_TYPEHASH = keccak(text="Mint(address to,string uri,uint256 nonce,uint256 deadline)")
    uri_hash = keccak(text=URI)
    struct_hash = keccak(
        encode(
            ["bytes32", "address", "bytes32", "uint256", "uint256"],
            [MINT_TYPEHASH, to_addr, uri_hash, NONCE, DEADLINE],
        )
    )
    digest = keccak(b"\x19\x01" + domain_separator + struct_hash)
    sig = priv.sign_msg_hash(digest)
    sig_bytes = sig.to_bytes()
    v = sig_bytes[-1]
    sig_hex = hex0x(sig_bytes[:-1] + bytes([v + 27])) if v in (0, 1) else hex0x(sig_bytes)

    print("to (signer)       :", to_addr)
    print("chainId           :", CHAIN_ID)
    print("verifyingContract :", verifying_contract)
    print("uri               :", URI)
    print("nonce             :", NONCE)
    print("deadline          :", DEADLINE)
    print("digest            :", hex0x(digest))
    print("signature         :", sig_hex)


if __name__ == "__main__":
    main()
