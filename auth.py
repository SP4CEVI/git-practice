"""Система аутентификации и управления пользователями."""

import sqlite3

from config import MIN_PASSWORD_LENGTH
from security import hash_password, verify_password


class AuthService:
    """Сервис управления учётными записями."""

    def __init__(self):
        self._current_user = None
        self._db = sqlite3.connect(":memory:")

        self._db.execute("""
            CREATE TABLE users (
                username TEXT PRIMARY KEY,
                password_hash TEXT
            )
        """)

    def register(self, username, password):
        """Регистрирует нового пользователя."""
        username = username.strip()

        if not username:
            raise ValueError("Логин не может быть пустым")

        if len(password) < MIN_PASSWORD_LENGTH:
            raise ValueError(
                f"Пароль должен содержать минимум "
                f"{MIN_PASSWORD_LENGTH} символов"
            )

        if self.user_exists(username):
            raise ValueError("Пользователь уже существует")

        password_hash = hash_password(password)

        self._db.execute(
            """
            INSERT INTO users (username, password_hash)
            VALUES (?, ?)
            """,
            (username, password_hash)
        )

        self._db.commit()

    def user_exists(self, username):
        """Проверяет существование пользователя."""

        row = self._db.execute(
            "SELECT username FROM users WHERE username = ?",
            (username.strip(),)
        ).fetchone()

        return row is not None

    def authenticate(self, username, password):
        """Проверяет логин и пароль пользователя."""

        row = self._db.execute(
            "SELECT password_hash FROM users WHERE username = ?",
            (username.strip(),)
        ).fetchone()

        if row is None or not verify_password(password, row[0]):
            raise ValueError("Неверный логин или пароль")

        return True

    def login(self, username, password):
        """Выполняет вход и создаёт пользовательскую сессию."""

        self._current_user = None

        self.authenticate(username, password)

        self._current_user = username.strip()

    def require_user(self):
        """Проверяет наличие активной сессии."""

        if self._current_user is None:
            raise PermissionError(
                "Необходимо войти в систему"
            )

        return self._current_user

    def logout(self):
        """Завершает текущую пользовательскую сессию."""

        self._current_user = None

    def get_profile(self):
        """Возвращает данные текущего пользователя."""

        username = self.require_user()

        return {
            "username": username
        }

    @property
    def current_user(self):
        """Возвращает логин текущего пользователя."""

        return self._current_user