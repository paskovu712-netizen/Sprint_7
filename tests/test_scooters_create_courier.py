import pytest
import string
import random
import sys
import os
import allure

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from api_client.scooters_api import ScootersApiClient
from requests.exceptions import HTTPError

class TestCreateCourierAPI:
    @pytest.fixture(scope="function")
    def api_client(self):
        return ScootersApiClient()

    @pytest.fixture
    def registered_courier(self, api_client):
        # Генерация данных
        courier_data = {
            "login": self.generate_random_string(random.randint(2, 10), string.ascii_letters),
            "password": self.generate_random_string(4, string.digits),
            "firstName": self.generate_random_string(random.randint(2, 10), string.ascii_letters)
        }

        # Регистрация курьера
        with allure.step("Регистрация нового курьера"):
            create_response = api_client.create_courier(courier_data)
            assert create_response.status_code == 201
            assert create_response.json() == {"ok": True}

        # Авторизация и получение ID
        with allure.step("Авторизация курьера и получение ID"):
            login_response = api_client.login_courier(
                courier_data["login"],
                courier_data["password"]
            )
            courier_id = login_response.json()["id"]

        # Сохраняем все данные для теста
        courier_info = {
            **courier_data,
            "id": courier_id
        }

        yield courier_info  # Возвращаем данные в тест

        # Очистка после теста
        try:
            with allure.step("Очистка: удаление курьера после теста"):
                api_client.delete_courier(courier_id)
        except Exception as e:
            print(f"Ошибка при удалении курьера: {e}")

    def generate_random_string(self, length: int, charset: str = string.ascii_letters) -> str:
        """Генерация случайной строки заданной длины"""
        return ''.join(random.choices(charset, k=length))

    @allure.feature("Создание курьера")
    @allure.story("Успешное создание курьера")
    @allure.title("Тест успешного создания курьера с валидными данными")
    def test_create_courier_success(self, registered_courier):
        with allure.step("Проверка наличия ID курьера"):
            assert registered_courier["id"] is not None
            assert isinstance(registered_courier["id"], int)

        with allure.step("Проверка валидности созданных данных"):
            assert len(registered_courier["login"]) >= 2 and len(registered_courier["login"]) <= 10
            assert registered_courier["login"].isalpha()
            assert len(registered_courier["password"]) == 4
            assert registered_courier["password"].isdigit()
            assert len(registered_courier["firstName"]) >= 2 and len(registered_courier["firstName"]) <= 10

    @allure.feature("Создание курьера")
    @allure.story("Обработка дубликатов")
    @allure.title("Тест создания курьера с уже существующим логином (ошибка 409)")
    def test_create_duplicate_courier_error(self, api_client):
        courier_data = {
            "login": self.generate_random_string(random.randint(2, 10), string.ascii_letters),
            "password": "1234",
            "firstName": "Test"
        }

        with allure.step("Первое создание курьера (успешно)"):
            response1 = api_client.create_courier(courier_data)
            assert response1.status_code == 201

        with allure.step("Второе создание курьера с тем же логином (ожидается ошибка 409)"):
            response2 = api_client.create_courier(courier_data)
            assert response2.status_code == 409

    @allure.feature("Создание курьера")
    @allure.story("Валидация входных данных")
    @allure.title("Тест создания курьера без логина (ошибка 400)")
    def test_create_missing_login_error(self, api_client):
        invalid_courier_data = {
            "login": "",
            "password": "1234",
            "firstName": "Test"
        }

        with allure.step("Попытка создания курьера с пустым логином"):
            response = api_client.create_courier(invalid_courier_data)
            assert response.status_code == 400

    @allure.feature("Создание курьера")
    @allure.story("Валидация входных данных")
    @allure.title("Тест создания курьера без пароля (ошибка 400)")
    def test_create_missing_password_error(self, api_client):
        invalid_courier_data = {
            "login": self.generate_random_string(random.randint(2, 10), string.ascii_letters),
            "password": "",
            "firstName": "Test"
        }

        with allure.step("Попытка создания курьера с пустым паролем"):
            response = api_client.create_courier(invalid_courier_data)
            assert response.status_code == 400
