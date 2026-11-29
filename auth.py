"""Система аутентификации и управления пользователями."""

import sqlite3

from security import hash_password, verify_password
from validators import validate_password


class AuthService:
    """Сервис управления учётными записями."""

    def __init__(self, database=":memory:"):
        """Инициализирует сервис и хранилище пользователей."""

        self._current_user = None

        self._db = sqlite3.connect(database)

        self._db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password_hash TEXT
            )
        """)

        self._db.commit()

    def register(self, username, password):
        """Регистрирует нового пользователя."""
        username = username.strip()

        if not username:
            raise ValueError("Логин не может быть пустым")

        validate_password(password)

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

    def change_password(self, current_password, new_password):
        """Изменяет пароль текущего пользователя."""

        username = self.require_user()

        self.authenticate(username, current_password)

        validate_password(new_password)

        new_hash = hash_password(new_password)

        self._db.execute(
            """
            UPDATE users
            SET password_hash = ?
            WHERE username = ?
            """,
            (new_hash, username)
        )

        self._db.commit()

    def delete_account(self, password):
        """Удаляет учётную запись текущего пользователя."""

        username = self.require_user()

        self.authenticate(username, password)

        self._db.execute(
            "DELETE FROM users WHERE username = ?",
            (username,)
        )

        self._db.commit()

        self.logout()

    def close(self):
        """Закрывает соединение с базой данных."""

        self._db.close()

    @property
    def current_user(self):
        """Возвращает логин текущего пользователя."""

        return self._current_user