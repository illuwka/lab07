"""Integration тести для позитивних сценаріїв API ендпоінтів LOQ Market."""


def test_get_products_empty_v1(client):
    # Arrange & Act
    response = client.get("/api/v1/products")

    # Assert
    assert response.status_code == 200
    assert response.json == []
    assert response.headers.get("X-API-Version") == "1.0"


def test_create_product_v1(client):
    # Arrange
    payload = {
        "weapon": "AK-47",
        "skin": "Redline",
        "quality": "Field-Tested",
        "price": 25.5,
        "stock": 5,
    }

    # Act
    response = client.post("/api/v1/products", json=payload)

    # Assert
    assert response.status_code == 201
    assert "id" in response.json
    assert response.json["weapon"] == "AK-47"
    assert response.json["skin"] == "Redline"
    assert response.json["price"] == 25.5
    assert "Location" in response.headers


def test_create_then_get_product_v1(client):
    # Arrange
    created = client.post(
        "/api/v1/products",
        json={
            "weapon": "AWP",
            "skin": "Asiimov",
            "quality": "Field-Tested",
            "price": 120.0,
            "stock": 3,
        },
    ).json

    # Act
    response = client.get(f"/api/v1/products/{created['id']}")

    # Assert
    assert response.status_code == 200
    assert response.json["id"] == created["id"]
    assert response.json["weapon"] == "AWP"
    assert response.json["skin"] == "Asiimov"


def test_update_and_delete_product_v1(client):
    # Arrange
    created = client.post(
        "/api/v1/products",
        json={
            "weapon": "M4A1-S",
            "skin": "Printstream",
            "quality": "Minimal Wear",
            "price": 180.0,
            "stock": 2,
        },
    ).json
    product_id = created["id"]

    # Act: повне оновлення товару
    update_response = client.put(
        f"/api/v1/products/{product_id}",
        json={
            "weapon": "M4A1-S",
            "skin": "Printstream",
            "quality": "Factory New",
            "price": 250.0,
            "stock": 4,
        },
    )

    # Assert: оновлення успішне
    assert update_response.status_code == 200
    assert update_response.json["quality"] == "Factory New"
    assert update_response.json["price"] == 250.0

    # Act: видалення товару
    delete_response = client.delete(f"/api/v1/products/{product_id}")

    # Assert: видалення успішне
    assert delete_response.status_code == 204


def test_create_then_get_order_v1(client):
    # Arrange
    product = client.post(
        "/api/v1/products",
        json={
            "weapon": "Glock-18",
            "skin": "Fade",
            "quality": "Factory New",
            "price": 100.0,
            "stock": 5,
        },
    ).json
    order_payload = {
        "product_id": product["id"],
        "quantity": 2,
        "customer_name": "Іван Петренко",
        "customer_email": "ivan@example.com",
    }

    # Act
    create_response = client.post("/api/v1/orders", json=order_payload)

    # Assert
    assert create_response.status_code == 201
    assert create_response.json["total_price"] == 200.0
    assert create_response.json["status"] == "pending"

    order_id = create_response.json["id"]
    get_response = client.get(f"/api/v1/orders/{order_id}")
    assert get_response.status_code == 200
    assert get_response.json["customer_email"] == "ivan@example.com"


def test_create_and_get_feedback_v1(client):
    # Arrange
    feedback_payload = {
        "name": "Олена Коваль",
        "email": "olena@example.com",
        "message": "Швидке оформлення та зручний каталог!",
    }

    # Act
    create_response = client.post("/api/v1/feedback", json=feedback_payload)
    list_response = client.get("/api/v1/feedback")

    # Assert
    assert create_response.status_code == 201
    assert create_response.json["name"] == "Олена Коваль"
    assert list_response.status_code == 200
    assert len(list_response.json) == 1
    assert list_response.json[0]["email"] == "olena@example.com"


def test_get_products_v2_search_and_pagination(client):
    # Arrange
    client.post(
        "/api/v2/products",
        json={"weapon": "AWP", "skin": "Dragon Lore", "quality": "Factory New", "price": 1249.0},
    )
    client.post(
        "/api/v2/products",
        json={"weapon": "USP-S", "skin": "Kill Confirmed", "quality": "Minimal Wear", "price": 85.0},
    )

    # Act
    response = client.get("/api/v2/products?q=AWP&page=1&per_page=5")

    # Assert
    assert response.status_code == 200
    assert response.headers.get("X-API-Version") == "2.0"
    assert response.json["api_version"] == "v2"
    assert len(response.json["items"]) == 1
    assert response.json["items"][0]["weapon"] == "AWP"
    assert response.json["pagination"]["total"] == 1
