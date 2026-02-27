def create_user_and_login(client, username="user1", password="password123"):
    # signup
    client.post(
        "/users/signup",
        json={"username": username, "password": password},
    )

    # login
    response = client.post(
        "/users/login",
        data={"username": username, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )

    return response.json()["access_token"]


def create_admin_and_login(client, db_session):
    # signup admin
    client.post(
        "/users/signup",
        json={"username": "admin", "password": "adminpass"},
    )

    # promote to admin USING TEST DB
    from app.models.db_models import UserDB

    admin = db_session.query(UserDB).filter(UserDB.username == "admin").first()
    admin.role = "admin"
    db_session.commit()

    # login admin
    response = client.post(
        "/users/login",
        data={"username": "admin", "password": "adminpass"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )

    return response.json()["access_token"]


def create_flight(client, admin_token):
    response = client.post(
        "/flights/",
        json={
            "source": "NYC",
            "destination": "LON",
            "total_seats": 5,
            "price": 500,
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    return response.json()["id"]

def test_booking_decreases_available_seats(client,db_session):
    # 1️⃣ Admin creates flight
    admin_token = create_admin_and_login(client,db_session)
    flight_id = create_flight(client, admin_token)

    # 2️⃣ User signs up & logs in
    user_token = create_user_and_login(client, "user1", "password123")

    # 3️⃣ Fetch flight BEFORE booking
    flight_before = client.get(f"/flights/{flight_id}")
    seats_before = flight_before.json()["available_seats"]

    # 4️⃣ Book the flight
    response = client.post(
        "/bookings",
        json={
            "flight_id": flight_id,
            "passenger_name": "John Doe",
        },
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert response.status_code == 201

    # 5️⃣ Fetch flight AFTER booking
    flight_after = client.get(f"/flights/{flight_id}")
    seats_after = flight_after.json()["available_seats"]

    # 6️⃣ Seat count must decrease by 1
    assert seats_after == seats_before - 1
    

def test_duplicate_booking_is_rejected(client, db_session):
    # 1️⃣ Admin creates flight
    admin_token = create_admin_and_login(client, db_session)
    flight_id = create_flight(client, admin_token)

    # 2️⃣ User logs in
    user_token = create_user_and_login(client, "user2", "password123")

    # 3️⃣ First booking (should succeed)
    first_response = client.post(
        "/bookings",
        json={
            "flight_id": flight_id,
            "passenger_name": "Alice",
        },
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert first_response.status_code == 201

    # 4️⃣ Second booking (should FAIL)
    second_response = client.post(
        "/bookings",
        json={
            "flight_id": flight_id,
            "passenger_name": "Alice",
        },
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert second_response.status_code == 409
    
def test_cancel_booking_restores_seat(client, db_session):
    # 1️⃣ Admin creates flight
    admin_token = create_admin_and_login(client, db_session)
    flight_id = create_flight(client, admin_token)

    # 2️⃣ User logs in
    user_token = create_user_and_login(client, "user3", "password123")

    # 3️⃣ Book the flight
    booking_response = client.post(
        "/bookings",
        json={
            "flight_id": flight_id,
            "passenger_name": "Bob",
        },
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert booking_response.status_code == 201
    booking_id = booking_response.json()["id"]

    # 4️⃣ Seats after booking
    flight_after_booking = client.get(f"/flights/{flight_id}")
    seats_after_booking = flight_after_booking.json()["available_seats"]

    # 5️⃣ Cancel booking
    cancel_response = client.delete(
        f"/bookings/{booking_id}",
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert cancel_response.status_code == 200

    # 6️⃣ Seats after cancellation
    flight_after_cancel = client.get(f"/flights/{flight_id}")
    seats_after_cancel = flight_after_cancel.json()["available_seats"]

    # 7️⃣ Seat must be restored
    assert seats_after_cancel == seats_after_booking + 1


