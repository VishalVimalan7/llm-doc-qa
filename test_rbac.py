import requests

BASE_URL = "http://127.0.0.1:8000"

# Create a second user
signup_response = requests.post(f"{BASE_URL}/signup", json={
    "email": "hacker@example.com",
    "password": "test123",
    "role": "member"
})
print("Signup:", signup_response.json())

# Login as the second user
login_response = requests.post(f"{BASE_URL}/login", json={
    "email": "hacker@example.com",
    "password": "test123"
})
token = login_response.json()["access_token"]
print("Logged in as second user!\n")

# Try to access the FIRST user's document (document_id=2, from your earlier upload)
headers = {"Authorization": f"Bearer {token}"}
ask_response = requests.post(f"{BASE_URL}/ask", headers=headers, json={
    "document_id": 2,
    "question": "What is this document about?"
})
print("Attempt to access another user's doc:")
print("Status code:", ask_response.status_code)
print("Response:", ask_response.json())