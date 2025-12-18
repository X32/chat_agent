from fastapi import APIRouter
from app.api.v1.auth import router as auth_router

# 创建API v1路由
router = APIRouter(prefix="/api/v1")

# 注册各个模块的路由
router.include_router(auth_router, prefix="/auth", tags=["auth"])
