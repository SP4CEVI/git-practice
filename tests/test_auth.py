import pytest

import main

from auth import AuthService


def test_register_user():
    auth = AuthService()

    auth.register("student", "Password123")

    assert auth.user_exists("student")

def test_duplicate_username():
    auth = AuthService()

    auth.register("student", "Password123")

    with pytest.raises(
        ValueError,
        match="Пользователь уже существует"
    ):
        auth.register("student", "AnotherPassword")

def test_empty_username():
    auth = AuthService()

    for username in ("", "   "):
        with pytest.raises(
            ValueError,
            match="Логин не может быть пустым"
        ):
            auth.register(username, "Password123")

def test_short_password():
    auth = AuthService()

    with pytest.raises(
        ValueError,
        match="Пароль должен содержать минимум 8 символов"
    ):
        auth.register("student", "123")

def test_password_is_hashed():
    auth = AuthService()

    password = "Password123"

    auth.register("student", password)
    auth.register("teacher", password)

    first_hash = auth._db.execute(
        "SELECT password_hash FROM users WHERE username = ?",
        ("student",)
    ).fetchone()[0]

    second_hash = auth._db.execute(
        "SELECT password_hash FROM users WHERE username = ?",
        ("teacher",)
    ).fetchone()[0]

    assert first_hash is not None
    assert first_hash != password
    assert password not in first_hash
    assert first_hash != second_hash

def test_authenticate_user():
    auth = AuthService()

    auth.register("student", "Password123")

    assert auth.authenticate(
        "student",
        "Password123"
    ) is True

def test_invalid_password():
    auth = AuthService()

    auth.register("student", "Password123")

    with pytest.raises(
        ValueError,
        match="Неверный логин или пароль"
    ):
        auth.authenticate(
            "student",
            "WrongPassword"
        )

def test_unknown_user():
    auth = AuthService()

    with pytest.raises(
        ValueError,
        match="Неверный логин или пароль"
    ):
        auth.authenticate(
            "unknown",
            "Password123"
        )

def test_login_creates_session():
    auth = AuthService()

    auth.register("student", "Password123")

    assert auth.current_user is None

    auth.login("student", "Password123")

    assert auth.current_user == "student"

def test_calculator_requires_login(monkeypatch):
    auth = AuthService()

    calls = []

    monkeypatch.setattr(
        main,
        "main",
        lambda: calls.append("calculation")
    )

    with pytest.raises(
        PermissionError,
        match="Необходимо войти в систему"
    ):
        main.run_calculator(auth)

    assert calls == []

    auth.register("student", "Password123")
    auth.login("student", "Password123")

    main.run_calculator(auth)

    assert calls == ["calculation"]

def test_logout():
    auth = AuthService()

    auth.register("student", "Password123")
    auth.login("student", "Password123")

    auth.logout()

    assert auth.current_user is None

    with pytest.raises(PermissionError):
        auth.require_user()

def test_get_profile():
    auth = AuthService()

    with pytest.raises(PermissionError):
        auth.get_profile()

    auth.register("student", "Password123")
    auth.login("student", "Password123")

    profile = auth.get_profile()

    assert profile == {
        "username": "student"
    }

    assert "password_hash" not in profile

def test_change_password():
    auth = AuthService()

    auth.register("student", "Password123")
    auth.login("student", "Password123")

    # Неправильный текущий пароль.
    with pytest.raises(ValueError):
        auth.change_password(
            "WrongPassword",
            "NewPassword456"
        )

    # Новый пароль не соответствует требованиям.
    with pytest.raises(ValueError):
        auth.change_password(
            "Password123",
            "123"
        )

    # Успешная смена пароля.
    auth.change_password(
        "Password123",
        "NewPassword456"
    )

    # Старый пароль больше не работает.
    with pytest.raises(ValueError):
        auth.authenticate(
            "student",
            "Password123"
        )

    # Новый пароль работает.
    assert auth.authenticate(
        "student",
        "NewPassword456"
    )

def test_delete_account():
    auth = AuthService()

    auth.register("student", "Password123")
    auth.login("student", "Password123")

    # Удаление с неправильным паролем запрещено.
    with pytest.raises(ValueError):
        auth.delete_account("WrongPassword")

    assert auth.user_exists("student")

    # Удаление с правильным паролем.
    auth.delete_account("Password123")

    assert not auth.user_exists("student")
    assert auth.current_user is None

    with pytest.raises(ValueError):
        auth.authenticate(
            "student",
            "Password123"
        )

def test_users_persist_after_restart(tmp_path):
    database = tmp_path / "users.db"

    # Первый запуск программы.
    first_auth = AuthService(database)

    first_auth.register(
        "student",
        "Password123"
    )

    first_auth.close()

    # Повторный запуск программы.
    second_auth = AuthService(database)

    try:
        assert second_auth.user_exists("student")

        assert second_auth.authenticate(
            "student",
            "Password123"
        )

        # Учётная запись сохраняется,
        # но активная сессия не восстанавливается.
        assert second_auth.current_user is None

    finally:
        second_auth.close()
