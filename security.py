"""
security.py
-----------
Password hashing helpers, reused from the same secure pattern as the other
projects in this series: PBKDF2-HMAC-SHA256 with a random salt per user.
"""

import hashlib
import hmac
import os

PBKDF2_ITERATIONS = 200_000


def hash_password(password: str, salt: bytes = None):
    if salt is None:
        salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return digest.hex(), salt.hex()


def verify_password(stored_hash_hex: str, salt_hex: str, attempt: str) -> bool:
    salt = bytes.fromhex(salt_hex)
    attempt_hash, _ = hash_password(attempt, salt)
    return hmac.compare_digest(attempt_hash, stored_hash_hex)
