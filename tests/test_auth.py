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