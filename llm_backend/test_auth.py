import requests

# 测试用户注册
print("Testing user registration...")
register_response = requests.post(
    "http://localhost:8000/api/v1/auth/register",
    params={
        "email": "test@example.com",
        "password": "password123"
    }
)
print(f"Register status: {register_response.status_code}")
print(f"Register response: {register_response.json()}")

# 测试用户登录
print("\nTesting user login...")
login_response = requests.post(
    "http://localhost:8000/api/v1/auth/token",
    data={
        "username": "test@example.com",
        "password": "password123"
    },
    headers={"Content-Type": "application/x-www-form-urlencoded"}
)
print(f"Login status: {login_response.status_code}")
print(f"Login response: {login_response.json()}")

# 如果登录成功，测试获取用户信息
if login_response.status_code == 200:
    access_token = login_response.json()["access_token"]
    print("\nTesting get current user...")
    user_response = requests.get(
        "http://localhost:8000/api/v1/auth/me",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    print(f"Get user status: {user_response.status_code}")
    print(f"Get user response: {user_response.json()}")
