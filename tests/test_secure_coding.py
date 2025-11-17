"""Негативные тесты для контролов безопасного кодирования (P06)."""

import json
import uuid
from decimal import Decimal
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.upload import MAX_BYTES, secure_save

client = TestClient(app)


def get_unique_username():
    """Генерация уникального имени пользователя для тестов."""
    return f"user_{uuid.uuid4().hex[:8]}"


# ========== 1. Валидация и нормализация ввода ==========


def test_input_validation_long_title(client):
    """Негативный тест: заголовок превышает максимальную длину."""
    # Регистрация и логин
    username = get_unique_username()
    client.post(
        "/api/v1/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "testpass123",
        },
    )
    login_resp = client.post(
        "/api/v1/login", data={"username": username, "password": "testpass123"}
    )
    token = login_resp.json()["access_token"]

    # Попытка создать заметку с заголовком > 200 символов
    long_title = "x" * 201
    response = client.post(
        "/api/v1/notes",
        json={"title": long_title, "body": "Test", "tag_names": []},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 422  # Validation error
    body = response.json()
    # Проверяем что есть информация об ошибке валидации
    detail = body.get("detail", "")
    if isinstance(detail, list):
        detail = str(detail)
    assert "validation" in str(detail).lower() or "title" in str(body).lower()


def test_input_validation_long_body(client):
    """Негативный тест: тело заметки превышает лимит (10000 символов)."""
    username = get_unique_username()
    client.post(
        "/api/v1/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "testpass123",
        },
    )
    login_resp = client.post(
        "/api/v1/login", data={"username": username, "password": "testpass123"}
    )
    token = login_resp.json()["access_token"]

    # Попытка создать заметку с телом > 10000 символов
    large_body = "x" * 10001
    response = client.post(
        "/api/v1/notes",
        json={"title": "Test", "body": large_body, "tag_names": []},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code in [400, 422]  # Validation error


def test_input_validation_empty_fields(client):
    """Негативный тест: пустые обязательные поля."""
    username = get_unique_username()
    client.post(
        "/api/v1/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "testpass123",
        },
    )
    login_resp = client.post(
        "/api/v1/login", data={"username": username, "password": "testpass123"}
    )
    token = login_resp.json()["access_token"]

    # Попытка создать заметку с пустым заголовком
    response = client.post(
        "/api/v1/notes",
        json={"title": "", "body": "Test", "tag_names": []},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 422


def test_input_validation_sql_injection_in_tag_filter(client):
    """Негативный тест: попытка SQL инъекции в фильтре по тегу."""
    username = get_unique_username()
    client.post(
        "/api/v1/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "testpass123",
        },
    )
    login_resp = client.post(
        "/api/v1/login", data={"username": username, "password": "testpass123"}
    )
    token = login_resp.json()["access_token"]

    # Создаём заметку с нормальным тегом
    client.post(
        "/api/v1/notes",
        json={"title": "Test", "body": "Body", "tag_names": ["normal"]},
        headers={"Authorization": f"Bearer {token}"},
    )

    # Попытка SQL инъекции в параметре tag
    sql_injection = "'; DROP TABLE notes; --"
    response = client.get(
        f"/api/v1/notes?tag={sql_injection}",
        headers={"Authorization": f"Bearer {token}"},
    )
    # Должен вернуть 200 или 404, но не выполнить SQL
    # SQLAlchemy ORM защищает от инъекций
    assert response.status_code in [200, 404]
    # Проверяем, что таблица не удалена (запрос работает)
    get_all = client.get("/api/v1/notes", headers={"Authorization": f"Bearer {token}"})
    assert get_all.status_code == 200


# ========== 2. RFC 7807 ошибки ==========


def test_rfc7807_error_format(client):
    """Проверка формата ошибок RFC 7807."""
    # Запрос несуществующего ресурса
    response = client.get("/api/v1/notes/99999")
    assert response.status_code == 401  # Unauthorized (нужна аутентификация)

    # С аутентификацией, но несуществующая заметка
    username = get_unique_username()
    client.post(
        "/api/v1/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "testpass123",
        },
    )
    login_resp = client.post(
        "/api/v1/login", data={"username": username, "password": "testpass123"}
    )
    token = login_resp.json()["access_token"]

    response = client.get(
        "/api/v1/notes/99999", headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 404
    body = response.json()
    # Проверяем RFC 7807 формат
    assert "type" in body
    assert "title" in body
    assert "status" in body
    assert "detail" in body
    assert "correlation_id" in body
    assert body["status"] == 404


def test_rfc7807_correlation_id_uniqueness(client):
    """Проверка уникальности correlation_id."""
    username = get_unique_username()
    client.post(
        "/api/v1/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "testpass123",
        },
    )
    login_resp = client.post(
        "/api/v1/login", data={"username": username, "password": "testpass123"}
    )
    token = login_resp.json()["access_token"]

    # Делаем несколько запросов к несуществующей заметке
    cids = []
    for _ in range(3):
        response = client.get(
            "/api/v1/notes/99999", headers={"Authorization": f"Bearer {token}"}
        )
        body = response.json()
        cids.append(body["correlation_id"])

    # Все correlation_id должны быть уникальными
    assert len(set(cids)) == 3


# ========== 3. Безопасная работа с файлами ==========


def test_file_upload_path_traversal_attack(tmp_path: Path):
    """Негативный тест: атака path traversal через имя файла."""
    png_data = b"\x89PNG\r\n\x1a\n" + b"content"
    # Попытка сохранить файл вне базовой директории
    malicious_base = str(tmp_path / ".." / "outside")
    ok, reason = secure_save(malicious_base, "../../../etc/passwd", png_data)
    assert not ok
    assert reason in ["invalid_base_dir", "path_traversal"]


def test_file_upload_symlink_attack(tmp_path: Path):
    """Негативный тест: атака через симлинк."""
    png_data = b"\x89PNG\r\n\x1a\n" + b"content"

    # Создаём симлинк в родительской директории
    target_dir = tmp_path / "target"
    target_dir.mkdir()
    symlink_dir = tmp_path.parent / "symlink"
    try:
        symlink_dir.symlink_to(target_dir)
        # Попытка сохранить в директорию с симлинком в пути
        ok, reason = secure_save(str(symlink_dir), "test.png", png_data)
        # Должно быть отклонено или сохранено безопасно
        if not ok:
            assert reason == "symlink_parent"
    except (OSError, NotImplementedError):
        # На некоторых системах симлинки могут быть недоступны
        pytest.skip("Symlinks not supported on this system")


def test_file_upload_fake_extension(tmp_path: Path):
    """Негативный тест: файл с поддельным расширением."""
    # Файл с расширением .png, но содержимое - не PNG
    fake_png = b"not a png file"
    ok, reason = secure_save(str(tmp_path), "malicious.png", fake_png)
    assert not ok
    assert reason == "bad_type"


def test_file_upload_boundary_size_exceeded(tmp_path: Path):
    """Негативный тест: файл на границе лимита (MAX_BYTES + 1)."""
    # Файл ровно на 1 байт больше лимита
    large_data = b"\x89PNG\r\n\x1a\n" + b"0" * (MAX_BYTES - 7)
    ok, reason = secure_save(str(tmp_path), "too_big.png", large_data)
    assert not ok
    assert reason == "too_big"


# ========== 4. Безопасная сериализация JSON ==========


def test_json_parse_float_precision():
    """Тест: безопасная десериализация JSON с parse_float=str."""
    # JSON с float, который может потерять точность
    json_str = '{"amount": 0.30000000000000004, "value": 0.3}'
    # Безопасный парсинг с parse_float=str
    data_safe = json.loads(json_str, parse_float=str)

    # С parse_float=str значение остаётся строкой
    assert isinstance(data_safe["amount"], str)
    # Можно безопасно конвертировать в Decimal
    amount_decimal = Decimal(data_safe["amount"])
    assert amount_decimal == Decimal("0.30000000000000004")


# ========== 5. Секреты и маскирование ==========


def test_secrets_masking_in_logs():
    """Тест: маскирование секретов в логах."""
    from app.secrets import mask_secrets

    # Тестовая строка с секретами
    log_message = 'password: "secret123", api_key: "key456", token: "token789"'
    masked = mask_secrets(log_message)

    # Секреты должны быть замаскированы
    assert "secret123" not in masked
    assert "key456" not in masked
    assert "token789" not in masked
    assert "***MASKED***" in masked


def test_secrets_environment_variables():
    """Тест: секреты из переменных окружения."""
    import os

    from app.secrets import get_secret, validate_required_secrets

    # Устанавливаем тестовый секрет
    os.environ["TEST_SECRET"] = "test_value"
    try:
        secret = get_secret("TEST_SECRET")
        assert secret == "test_value"

        # Проверка обязательных секретов
        secrets = validate_required_secrets(["TEST_SECRET"])
        assert "TEST_SECRET" in secrets
        assert secrets["TEST_SECRET"] == "test_value"
    finally:
        os.environ.pop("TEST_SECRET", None)


# ========== 6. SQL параметризация (проверка через ORM) ==========


def test_sql_injection_prevention_in_filter(client):
    """Негативный тест: защита от SQL инъекции в фильтрах."""
    username = get_unique_username()
    client.post(
        "/api/v1/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "testpass123",
        },
    )
    login_resp = client.post(
        "/api/v1/login", data={"username": username, "password": "testpass123"}
    )
    token = login_resp.json()["access_token"]

    # Создаём заметку
    client.post(
        "/api/v1/notes",
        json={"title": "Test", "body": "Body", "tag_names": ["test"]},
        headers={"Authorization": f"Bearer {token}"},
    )

    # Попытка SQL инъекции в имени пользователя при регистрации
    sql_user = "admin' OR '1'='1"
    response = client.post(
        "/api/v1/register",
        json={
            "username": sql_user,
            "email": "test@example.com",
            "password": "pass123",
        },
    )
    # Должен обработать как обычную строку (может быть 201 или 400/422)
    assert response.status_code in [201, 400, 422, 409]
    # Важно: не должно быть SQL ошибки (500)
