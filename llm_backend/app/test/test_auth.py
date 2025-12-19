import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os
import sys

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(project_root)

from main import app
from app.core.database import Base, get_db
from app.services.user_service import UserService

# 使用内存数据库进行测试
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建测试数据库
Base.metadata.create_all(bind=engine)

# 重写依赖项
def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

# 创建测试客户端
client = TestClient(app)


class TestAuth:
    """测试用户认证功能"""

    def setup_method(self):
        """在每个测试方法前执行"""
        # 创建测试数据库表
        Base.metadata.create_all(bind=engine)
        
        # 创建测试用户
        db = TestingSessionLocal()
        test_user = UserService.create_user(db, "test@example.com", "password123")
        db.close()

    def teardown_method(self):
        """在每个测试方法后执行"""
        # 删除测试数据库表
        Base.metadata.drop_all(bind=engine)

    def test_register_user(self):
        """测试用户注册"""
        response = client.post(
            "/api/v1/auth/register",
            params={
                "email": "newuser@example.com",
                "password": "newpassword123"
            }
        )
        
        assert response.status_code == 200
        assert response.json()["message"] == "User registered successfully"
        assert response.json()["email"] == "newuser@example.com"

    def test_register_existing_user(self):
        """测试注册已存在的用户"""
        response = client.post(
            "/api/v1/auth/register",
            params={
                "email": "test@example.com",
                "password": "password123"
            }
        )
        
        assert response.status_code == 400
        assert response.json()["detail"] == "Email already registered"

    def test_login_user(self):
        """测试用户登录"""
        response = client.post(
            "/api/v1/auth/token",
            data={
                "username": "test@example.com",
                "password": "password123"
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        assert response.status_code == 200
        assert "access_token" in response.json()
        assert response.json()["token_type"] == "bearer"

    def test_login_invalid_credentials(self):
        """测试使用无效凭证登录"""
        response = client.post(
            "/api/v1/auth/token",
            data={
                "username": "test@example.com",
                "password": "wrongpassword"
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        assert response.status_code == 401
        assert response.json()["detail"] == "Incorrect email or password"

    def test_get_current_user(self):
        """测试获取当前用户信息"""
        # 先登录获取令牌
        login_response = client.post(
            "/api/v1/auth/token",
            data={
                "username": "test@example.com",
                "password": "password123"
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        access_token = login_response.json()["access_token"]
        
        # 使用令牌获取用户信息
        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {access_token}"}
        )
        
        assert response.status_code == 200
        assert response.json()["email"] == "test@example.com"
        assert response.json()["is_active"] == True

    def test_get_current_user_with_invalid_token(self):
        """测试使用无效令牌获取用户信息"""
        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer invalidtoken"}
        )
        
        assert response.status_code == 401
        assert response.json()["detail"] == "Could not validate credentials"


if __name__ == "__main__":
    pytest.main([__file__])
