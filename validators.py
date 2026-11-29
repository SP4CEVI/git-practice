"""Проверка ввода пользователя"""
from config import MIN_PASSWORD_LENGTH


def is_number(text):
    try:
        float(text)
        return True
    except ValueError:
        return False


def is_operation(text):
    return text in ("+", "-", "*", "/")


def is_positive(value):
    """Проверяет, что число положительное"""
    return value > 0


def validate_password(password):
    """Проверяет соответствие пароля требованиям."""

    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError(
            f"Пароль должен содержать минимум "
            f"{MIN_PASSWORD_LENGTH} символов"
        )