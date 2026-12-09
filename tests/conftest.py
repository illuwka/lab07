"""Спільні fixtures для тестів застосунку LOQ Market."""
import pytest

import models
from app import app as flask_app


@pytest.fixture
def client(tmp_path):
    """Тестовий клієнт Flask з ізольованою тимчасовою базою даних."""
    flask_app.config["TESTING"] = True
    flask_app.config["DATABASE"] = str(tmp_path / "test.sqlite3")
    with flask_app.app_context():
        models.init_db()
    with flask_app.test_client() as test_client:
        yield test_client
