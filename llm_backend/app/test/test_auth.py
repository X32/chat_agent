import pytest
import sys
import os

# 添加项目根目录到Python路径
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
sys.path.insert(0, project_root)

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.database import Base, get_db
from main import app
from app.services.user_service import UserService

# 测试数据库配置
TEST_DATABASE_URL = "sqlite:///./test.db"

# 创建测试数据库引擎
engine = create_engine(
    TEST_DATABASE_URL, connect_args={"check_same_thread": False}
)

# 创建测试会话
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建测试数据库表
Base.metadata.create_all(bind=engine)

# 覆盖依赖项
@pytest.fixture
def db():
    """创建测试数据库会话"""
    # 在每个测试前创建新的表
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    
    database = TestingSessionLocal()
    try:
        yield database
    finally:
        database.close()

@pytest.fixture
def client(db):
    """创建测试客户端"""
    def override_get_db():
        try:
            yield db
        finally:
            db.close()
    
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    del app.dependency_overrides[get_db]

@pytest.fixture
def test_user(db):
    """创建测试用户"""
    user = UserService.create_user(db, "test@example.com", "password123")
    return user

class TestAuth:
    """用户认证模块测试"""
    
    def test_register(self, client):
        """测试用户注册"""
        response = client.post(
            "/api/v1/auth/register?email=newuser@example.com&password=newpassword123"
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "注册成功"
        assert data["email"] == "newuser@example.com"
    
    def test_register_existing_user(self, client, test_user):
        """测试注册已存在的用户"""
        response = client.post(
            f"/api/v1/auth/register?email={test_user.email}&password=password123"
        )
        
        assert response.status_code == 400
        data = response.json()
        assert data["detail"] == "邮箱已被注册"
    
    def test_login(self, client, test_user):
        """测试用户登录"""
        response = client.post(
            "/api/v1/auth/token",
            data={"username": "test@example.com", "password": "password123"},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["email"] == "test@example.com"
    
    def test_login_invalid_credentials(self, client):
        """测试使用无效凭据登录"""
        response = client.post(
            "/api/v1/auth/token",
            data={"username": "invalid@example.com", "password": "invalidpassword"},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        assert response.status_code == 401
    
    def test_get_current_user(self, client, test_user):
        """测试获取当前用户信息"""
        # 先登录获取令牌
        login_response = client.post(
            "/api/v1/auth/token",
            data={"username": "test@example.com", "password": "password123"},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        assert login_response.status_code == 200
        token = login_response.json()["access_token"]
        
        # 使用令牌获取用户信息
        user_response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert user_response.status_code == 200
        data = user_response.json()
        assert data["email"] == "test@example.com"
        assert data["is_active"] == True
