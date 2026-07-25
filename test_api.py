import requests

BASE_URL = "http://127.0.0.1:8000"

# Step 1: Login
login_response = requests.post(f"{BASE_URL}/login", json={
    "email": "test2@example.com",
    "password": "test123"
})
token = login_response.json()["access_token"]
print("Logged in! Token received.\n")

# Step 2: Upload a PDF (using the token)
headers = {"Authorization": f"Bearer {token}"}
file_path = "C:\\Users\\visha\\Downloads\\DATA ANALYTICS NOTES .pdf"  # change if needed

with open(file_path, "rb") as f:
    files = {"file": f}
    upload_response = requests.post(f"{BASE_URL}/upload", headers=headers, files=files)

print("Upload response:", upload_response.json())
document_id = upload_response.json()["document_id"]

# Step 3: Ask a question about the uploaded document
ask_response = requests.post(f"{BASE_URL}/ask", headers=headers, json={
    "document_id": document_id,
    "question": "Summarize this document in 2 lines"
})
print("\nAnswer:", ask_response.json())