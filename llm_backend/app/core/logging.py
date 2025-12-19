import logging
import os
from dotenv import load_dotenv
from logging.handlers import RotatingFileHandler

# 加载环境变量
load_dotenv()

# 日志配置
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
LOG_DIR = os.getenv("LOG_DIR", "logs")
INFO_LOG_FILE = os.getenv("INFO_LOG_FILE", "info.log")
ERROR_LOG_FILE = os.getenv("ERROR_LOG_FILE", "error.log")
MAX_LOG_SIZE = int(os.getenv("MAX_LOG_SIZE", "10485760"))  # 10MB
BACKUP_COUNT = int(os.getenv("BACKUP_COUNT", "5"))

# 创建日志目录
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

# 配置日志格式
formatter = logging.Formatter(
    "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

# 配置信息日志处理器
info_handler = RotatingFileHandler(
    os.path.join(LOG_DIR, INFO_LOG_FILE),
    maxBytes=MAX_LOG_SIZE,
    backupCount=BACKUP_COUNT
)
info_handler.setLevel(logging.INFO)
info_handler.setFormatter(formatter)

# 配置错误日志处理器
error_handler = RotatingFileHandler(
    os.path.join(LOG_DIR, ERROR_LOG_FILE),
    maxBytes=MAX_LOG_SIZE,
    backupCount=BACKUP_COUNT
)
error_handler.setLevel(logging.ERROR)
error_handler.setFormatter(formatter)

# 配置控制台日志处理器
console_handler = logging.StreamHandler()
console_handler.setLevel(LOG_LEVEL)
console_handler.setFormatter(formatter)


def get_logger(name: str) -> logging.Logger:
    """获取日志记录器"""
    logger = logging.getLogger(name)
    logger.setLevel(LOG_LEVEL)

    # 避免重复添加处理器
    if not logger.handlers:
        logger.addHandler(info_handler)
        logger.addHandler(error_handler)
        logger.addHandler(console_handler)

    return logger
