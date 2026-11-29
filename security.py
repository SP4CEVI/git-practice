"""Функции безопасной обработки паролей."""

import hashlib
import secrets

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