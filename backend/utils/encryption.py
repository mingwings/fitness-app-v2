"""Simple Fernet encryption for sensitive fields (OAuth tokens)."""
from __future__ import annotations

import base64
import hashlib

from cryptography.fernet import Fernet

from config import settings


def _derive_key(secret: str) -> bytes:
    """Derive a 32-byte Fernet key from the app SECRET_KEY."""
    digest = hashlib.sha256(secret.encode()).digest()
    return base64.urlsafe_b64encode(digest)


_fernet = Fernet(_derive_key(settings.SECRET_KEY))


def encrypt(plaintext: str) -> str:
    """Encrypt a string and return base64-encoded ciphertext."""
    if not plaintext:
        return ""
    return _fernet.encrypt(plaintext.encode()).decode()


def decrypt(ciphertext: str) -> str:
    """Decrypt a base64-encoded ciphertext back to plaintext."""
    if not ciphertext:
        return ""
    return _fernet.decrypt(ciphertext.encode()).decode()
