def test_user_signup(client):
    response = client.post(
        "/users/signup",
        json={
            "username":"testuser",
            "password":"strongpassword123",
        },
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "testuser"
    assert "id" in data
    
    
def test_user_login(client):
    response = client.post(
        "/users/login",
        data = {
            "username":"testuser",
            "password":"strongpassword123",
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    
def test_protected_route_requires_auth(client):
    response = client.get("/users/me")
    assert response.status_code == 401
    
def test_protected_route_with_auth(client):
    login = client.post(
        "/users/login",
        data={
            "username": "testuser",
            "password": "strongpassword123",
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )

    token = login.json()["access_token"]

    response = client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["username"] == "testuser"
