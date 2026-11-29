import pytest

from auth import AuthService


def test_register_user():
    auth = AuthService()

    auth.register("student", "Password123")

    assert auth.user_exists("student")