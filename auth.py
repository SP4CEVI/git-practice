"""Система аутентификации и управления пользователями."""

import sqlite3


class AuthService:
    """Сервис управления учётными записями."""

    def __init__(self):
        self._db = sqlite3.connect(":memory:")

        self._db.execute("""
            CREATE TABLE users (
                username TEXT PRIMARY KEY,
                password_hash TEXT
            )
        """)

    def register(self, username, password):
        """Регистрирует нового пользователя."""

        if self.user_exists(username):
            raise ValueError("Пользователь уже существует")

        self._db.execute(
            "INSERT INTO users (username) VALUES (?)",
            (username,)
        )

        self._db.commit()

    def user_exists(self, username):
        """Проверяет существование пользователя."""

        row = self._db.execute(
            "SELECT username FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        return row is not None