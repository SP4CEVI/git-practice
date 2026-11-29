"""Консольный калькулятор с системой авторизации."""

from getpass import getpass
from pathlib import Path

from auth import AuthService
from config import APP_NAME, VERSION, PRECISION
from operations import (
    add,
    subtract,
    multiply,
    divide,
    power,
    percent
)


OPERATIONS = {
    "+": add,
    "-": subtract,
    "*": multiply,
    "/": divide,
    "**": power,
    "%": percent
}


def main():
    """Выполняет одну арифметическую операцию."""

    print(f"{APP_NAME} v{VERSION}")

    a = float(input("Первое число: "))
    op = input("Операция (+, -, *, /, **, %): ")
    b = float(input("Второе число: "))

    if op not in OPERATIONS:
        raise ValueError("Неизвестная операция")

    result = round(
        OPERATIONS[op](a, b),
        PRECISION
    )

    print("Результат:", result)

    return f"{a} {op} {b} = {result}"


def run_calculator(auth):
    """Запускает калькулятор после проверки авторизации."""

    auth.require_user()

    return main()


def guest_menu():
    """Отображает меню неавторизованного пользователя."""

    print("\n" + "=" * 35)
    print(f"{APP_NAME} v{VERSION}")
    print("=" * 35)

    print("1. Войти в систему")
    print("2. Зарегистрироваться")
    print("0. Завершить программу")

    return input("Выберите действие: ")


def user_menu(username):
    """Отображает меню авторизованного пользователя."""

    print("\n" + "=" * 35)
    print(f"Добро пожаловать, {username}!")
    print("=" * 35)

    print("1. Калькулятор")
    print("2. История вычислений")
    print("3. Мой профиль")
    print("4. Изменить пароль")
    print("5. Удалить учётную запись")
    print("6. Выйти из аккаунта")
    print("0. Завершить программу")

    return input("Выберите действие: ")


def register_user(auth):
    """Получает данные для регистрации пользователя."""

    username = input("Введите логин: ")
    password = getpass("Введите пароль: ")
    confirmation = getpass("Повторите пароль: ")

    if password != confirmation:
        raise ValueError("Пароли не совпадают")

    auth.register(username, password)

    print("Регистрация выполнена успешно!")


def login_user(auth):
    """Получает данные для входа пользователя."""

    username = input("Введите логин: ")
    password = getpass("Введите пароль: ")

    auth.login(username, password)

    print("Вход выполнен успешно!")


def show_profile(auth):
    """Отображает профиль текущего пользователя."""

    profile = auth.get_profile()

    print("\nМой профиль")
    print("Логин:", profile["username"])


def update_password(auth):
    """Получает данные для смены пароля."""

    current_password = getpass("Текущий пароль: ")
    new_password = getpass("Новый пароль: ")
    confirmation = getpass("Повторите новый пароль: ")

    if new_password != confirmation:
        raise ValueError("Пароли не совпадают")

    auth.change_password(
        current_password,
        new_password
    )

    print("Пароль успешно изменён!")


def remove_account(auth):
    """Запрашивает подтверждение удаления аккаунта."""

    confirmation = input(
        "Удалить учётную запись? (y/n): "
    )

    if confirmation.lower() != "y":
        print("Удаление отменено")
        return False

    password = getpass("Подтвердите пароль: ")

    auth.delete_account(password)

    print("Учётная запись удалена")

    return True


def run_app():
    """Основная точка входа приложения."""

    database = Path(__file__).with_name("users.db")

    auth = AuthService(database)

    # История разделяется между пользователями
    # и хранится в рамках текущего запуска программы.
    user_histories = {}

    try:
        while True:
            try:
                # Меню гостя.
                if auth.current_user is None:

                    choice = guest_menu()

                    if choice == "1":
                        login_user(auth)

                    elif choice == "2":
                        register_user(auth)

                    elif choice == "0":
                        break

                    else:
                        print("Неизвестная команда")

                # Меню авторизованного пользователя.
                else:
                    username = auth.current_user
                    choice = user_menu(username)

                    history = user_histories.setdefault(
                        username,
                        []
                    )

                    if choice == "1":
                        result = run_calculator(auth)
                        history.append(result)

                    elif choice == "2":
                        if not history:
                            print("История вычислений пуста")
                        else:
                            for record in history:
                                print(record)

                    elif choice == "3":
                        show_profile(auth)

                    elif choice == "4":
                        update_password(auth)

                    elif choice == "5":
                        if remove_account(auth):
                            user_histories.pop(
                                username,
                                None
                            )

                    elif choice == "6":
                        auth.logout()
                        print("Вы вышли из аккаунта")

                    elif choice == "0":
                        break

                    else:
                        print("Неизвестная команда")

            except (ValueError, PermissionError) as error:
                print(f"Ошибка: {error}")

    finally:
        auth.close()

    print("Программа завершена")


if __name__ == "__main__":
    run_app()