"""Функции безопасной обработки паролей."""

import hashlib
import secrets
import hmac

from config import PASSWORD_HASH_ITERATIONS


def hash_password(password):
    """Создаёт хеш пароля со случайной солью."""

    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_HASH_ITERATIONS
    )

    return f"{salt.hex()}:{password_hash.hex()}"

def verify_password(password, stored_hash):
    """Проверяет соответствие пароля сохранённому хешу."""

    salt_hex, expected_hash = stored_hash.split(":")

    salt = bytes.fromhex(salt_hex)

    actual_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_HASH_ITERATIONS
    )

    return hmac.compare_digest(
        actual_hash.hex(),
        expected_hash
    )