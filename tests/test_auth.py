import pytest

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