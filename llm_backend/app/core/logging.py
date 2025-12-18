import logging
import os
from logging.handlers import RotatingFileHandler
from app.core.config import settings

class LoggingConfig:
    """日志系统配置"""
    
    @staticmethod
    def setup_logging():
        """设置日志系统"""
        # 创建日志目录
        os.makedirs(settings.LOG_DIR, exist_ok=True)
        
        # 根日志记录器
        root_logger = logging.getLogger()
        root_logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper()))
        
        # 格式化器
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        root_logger.addHandler(console_handler)
        
        # 普通日志文件处理器
        info_file_handler = RotatingFileHandler(
            os.path.join(settings.LOG_DIR, settings.LOG_FILE),
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5
        )
        info_file_handler.setFormatter(formatter)
        info_file_handler.setLevel(logging.INFO)
        root_logger.addHandler(info_file_handler)
        
        # 错误日志文件处理器
        error_file_handler = RotatingFileHandler(
            os.path.join(settings.LOG_DIR, settings.ERROR_LOG_FILE),
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5
        )
        error_file_handler.setFormatter(formatter)
        error_file_handler.setLevel(logging.ERROR)
        root_logger.addHandler(error_file_handler)
        
        # 禁用一些第三方库的日志
        logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
        logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)

# 初始化日志系统
LoggingConfig.setup_logging()
