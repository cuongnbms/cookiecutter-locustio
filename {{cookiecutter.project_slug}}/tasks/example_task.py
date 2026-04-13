from lib.config import settings


def create_item(client):
    """Create an item and return response."""
    payload = {"name": "test-item", "description": "created by load test"}
    response = client.post(
        "/api/items",
        json=payload,
        headers={"Authorization": f"Bearer {settings.token}"},
    )
    return response


def get_item(client, item_id):
    """Get an item by ID."""
    response = client.get(
        f"/api/items/{item_id}",
        headers={"Authorization": f"Bearer {settings.token}"},
    )
    return response


def delete_item(client, item_id):
    """Delete an item by ID."""
    response = client.delete(
        f"/api/items/{item_id}",
        headers={"Authorization": f"Bearer {settings.token}"},
    )
    return response
