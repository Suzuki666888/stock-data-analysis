# 使用Python 3.11官方镜像
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 设置环境变量
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 复制应用代码
COPY . .

# 安装uv包管理器
RUN pip install --no-cache-dir uv

# 安装Python依赖
RUN uv pip install --system -e .

# 创建必要的目录
RUN mkdir -p .streamlit

# 暴露端口
EXPOSE 5000

# 健康检查
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:5000/_stcore/health || exit 1

# 启动命令
CMD ["streamlit", "run", "app.py", "--server.port=5000", "--server.address=0.0.0.0"]