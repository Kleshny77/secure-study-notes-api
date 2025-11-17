"""Tests for MVP Study Notes API."""

import uuid


def get_unique_username():
    """Generate unique username for tests."""
    return f"user_{uuid.uuid4().hex[:8]}"


def test_register_user(client):
    """Test user registration."""
    username = get_unique_username()
    response = client.post(
        "/api/v1/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "testpassword123",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == username
    assert "id" in data


def test_login(client):
    """Test user login."""
    username = get_unique_username()
    # First register
    client.post(
        "/api/v1/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "testpassword123",
        },
    )

    # Then login
    response = client.post(
        "/api/v1/login", data={"username": username, "password": "testpassword123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_create_note(client):
    """Test creating a note."""
    username = get_unique_username()
    # Register and login
    client.post(
        "/api/v1/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "testpassword123",
        },
    )
    login_response = client.post(
        "/api/v1/login", data={"username": username, "password": "testpassword123"}
    )
    token = login_response.json()["access_token"]

    # Create note
    response = client.post(
        "/api/v1/notes",
        json={
            "title": "Test Note",
            "body": "This is a test note",
            "tag_names": ["test", "example"],
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Note"
    assert data["body"] == "This is a test note"
    assert len(data["tags"]) == 2


def test_get_notes(client):
    """Test getting notes."""
    username = get_unique_username()
    # Register and login
    client.post(
        "/api/v1/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "testpassword123",
        },
    )
    login_response = client.post(
        "/api/v1/login", data={"username": username, "password": "testpassword123"}
    )
    token = login_response.json()["access_token"]

    # Create a note
    client.post(
        "/api/v1/notes",
        json={"title": "Note 1", "body": "Body 1", "tag_names": ["tag1"]},
        headers={"Authorization": f"Bearer {token}"},
    )

    # Get notes
    response = client.get("/api/v1/notes", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert data[0]["title"] == "Note 1"


def test_get_notes_by_tag(client):
    """Test getting notes filtered by tag."""
    username = get_unique_username()
    # Register and login
    client.post(
        "/api/v1/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "testpassword123",
        },
    )
    login_response = client.post(
        "/api/v1/login", data={"username": username, "password": "testpassword123"}
    )
    token = login_response.json()["access_token"]

    # Create notes with different tags
    client.post(
        "/api/v1/notes",
        json={"title": "Note with tag1", "body": "Body", "tag_names": ["tag1"]},
        headers={"Authorization": f"Bearer {token}"},
    )
    client.post(
        "/api/v1/notes",
        json={"title": "Note with tag2", "body": "Body", "tag_names": ["tag2"]},
        headers={"Authorization": f"Bearer {token}"},
    )

    # Get notes by tag
    response = client.get(
        "/api/v1/notes?tag=tag1", headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Note with tag1"


def test_update_note(client):
    """Test updating a note."""
    username = get_unique_username()
    # Register and login
    register_response = client.post(
        "/api/v1/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "testpassword123",
        },
    )
    assert (
        register_response.status_code == 201
    ), f"Registration failed: {register_response.text}"
    # Ensure registration is committed before login
    login_response = client.post(
        "/api/v1/login", data={"username": username, "password": "testpassword123"}
    )
    assert (
        login_response.status_code == 200
    ), f"Login failed: {login_response.status_code} - {login_response.text}"
    token = login_response.json()["access_token"]
    assert token, "Token is empty"

    # Create note
    create_response = client.post(
        "/api/v1/notes",
        json={"title": "Original Title", "body": "Original Body", "tag_names": []},
        headers={"Authorization": f"Bearer {token}"},
    )
    if create_response.status_code != 201:
        print(f"Failed to create note: {create_response.status_code}")
        print(f"Response: {create_response.text}")
        print(f"Token used: {token[:20]}...")
    assert (
        create_response.status_code == 201
    ), f"Failed to create note: {create_response.text}"
    response_data = create_response.json()
    assert "id" in response_data, f"Response missing 'id': {response_data}"
    note_id = response_data["id"]

    # Update note
    response = client.put(
        f"/api/v1/notes/{note_id}",
        json={"title": "Updated Title", "body": "Updated Body"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Title"
    assert data["body"] == "Updated Body"


def test_delete_note(client):
    """Test deleting a note."""
    username = get_unique_username()
    # Register and login
    register_response = client.post(
        "/api/v1/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "testpassword123",
        },
    )
    assert (
        register_response.status_code == 201
    ), f"Registration failed: {register_response.text}"
    # Ensure registration is committed before login
    login_response = client.post(
        "/api/v1/login", data={"username": username, "password": "testpassword123"}
    )
    assert (
        login_response.status_code == 200
    ), f"Login failed: {login_response.status_code} - {login_response.text}"
    token = login_response.json()["access_token"]
    assert token, "Token is empty"

    # Create note
    create_response = client.post(
        "/api/v1/notes",
        json={"title": "To Delete", "body": "Body", "tag_names": []},
        headers={"Authorization": f"Bearer {token}"},
    )
    if create_response.status_code != 201:
        print(f"Failed to create note: {create_response.status_code}")
        print(f"Response: {create_response.text}")
        print(f"Token used: {token[:20]}...")
    assert (
        create_response.status_code == 201
    ), f"Failed to create note: {create_response.text}"
    response_data = create_response.json()
    assert "id" in response_data, f"Response missing 'id': {response_data}"
    note_id = response_data["id"]

    # Delete note
    response = client.delete(
        f"/api/v1/notes/{note_id}", headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 204

    # Verify deleted
    get_response = client.get(
        f"/api/v1/notes/{note_id}", headers={"Authorization": f"Bearer {token}"}
    )
    assert get_response.status_code == 404


def test_create_tag(client):
    """Test creating a tag."""
    response = client.post("/api/v1/tags", json={"name": "newtag"})
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "newtag"
    assert "id" in data


def test_get_tags(client):
    """Test getting all tags."""
    # Create some tags
    client.post("/api/v1/tags", json={"name": "tag1"})
    client.post("/api/v1/tags", json={"name": "tag2"})

    response = client.get("/api/v1/tags")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 2


def test_owner_only_access(client):
    """Test that users can only access their own notes."""
    username1 = get_unique_username()
    username2 = get_unique_username()
    # Create two users
    register1 = client.post(
        "/api/v1/register",
        json={
            "username": username1,
            "email": f"{username1}@example.com",
            "password": "password123",
        },
    )
    assert register1.status_code == 201, f"Registration 1 failed: {register1.text}"
    register2 = client.post(
        "/api/v1/register",
        json={
            "username": username2,
            "email": f"{username2}@example.com",
            "password": "password123",
        },
    )
    assert register2.status_code == 201, f"Registration 2 failed: {register2.text}"

    # Login as user1
    login1 = client.post(
        "/api/v1/login", data={"username": username1, "password": "password123"}
    )
    assert login1.status_code == 200, f"Login 1 failed: {login1.text}"
    token1 = login1.json()["access_token"]

    # Create note as user1
    create_response = client.post(
        "/api/v1/notes",
        json={"title": "User1 Note", "body": "Body", "tag_names": []},
        headers={"Authorization": f"Bearer {token1}"},
    )
    assert (
        create_response.status_code == 201
    ), f"Failed to create note: {create_response.text}"
    response_data = create_response.json()
    assert "id" in response_data, f"Response missing 'id': {response_data}"
    note_id = response_data["id"]

    # Login as user2
    login2 = client.post(
        "/api/v1/login", data={"username": username2, "password": "password123"}
    )
    assert login2.status_code == 200, f"Login 2 failed: {login2.text}"
    token2 = login2.json()["access_token"]

    # Try to access user1's note as user2
    response = client.get(
        f"/api/v1/notes/{note_id}", headers={"Authorization": f"Bearer {token2}"}
    )
    assert response.status_code == 404  # Should not find note (owner-only)


def test_size_limits(client):
    """Test size limits for note body."""
    username = get_unique_username()
    # Register and login
    register_response = client.post(
        "/api/v1/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "testpassword123",
        },
    )
    assert (
        register_response.status_code == 201
    ), f"Registration failed: {register_response.text}"
    login_response = client.post(
        "/api/v1/login", data={"username": username, "password": "testpassword123"}
    )
    assert (
        login_response.status_code == 200
    ), f"Login failed: {login_response.status_code} - {login_response.text}"
    token = login_response.json()["access_token"]
    assert token, "Token is empty"

    # Try to create note with body exceeding limit (10000 chars)
    large_body = "x" * 10001
    response = client.post(
        "/api/v1/notes",
        json={"title": "Test", "body": large_body, "tag_names": []},
        headers={"Authorization": f"Bearer {token}"},
    )
    # Should be 422 (validation error) or 400 (bad request), not 401 (unauthorized)
    assert response.status_code in [
        400,
        422,
    ], f"Expected 400 or 422, got {response.status_code}: {response.text}"
