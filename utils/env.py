"""
环境变量加载模块
确保所有页面都能正确加载 .env 文件
"""
import os
from dotenv import load_dotenv

_env_loaded = False

def ensure_env_loaded():
    """
    确保环境变量已加载（幂等操作）
    在每个页面的开头调用此函数
    """
    global _env_loaded
    
    if not _env_loaded:
        # 加载 .env 文件
        load_dotenv()
        _env_loaded = True
