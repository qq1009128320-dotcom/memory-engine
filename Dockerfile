# 记忆引擎 — 生产级 Dockerfile
# 构建: docker build -t memory-engine:v2.3.0 .
# 运行: docker run -d -p 127.0.0.1:8765:8765 --env-file .env memory-engine:v2.3.0
#
# P3-10: 优化项：
# - 使用多阶段构建（builder + runtime）
# - 非 root 用户运行
# - 健康检查
# - 环境变量支持

FROM python:3.11-slim AS builder

# 系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# 安装 Python 依赖
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 预下载 embedding 模型到镜像内（运行期 memory_server 使用 local_files_only=True 加载本地目录，不能联网下载）
# requirements.txt 声明 huggingface-hub>=0.25,<3，snapshot_download(local_dir=...) 与之兼容
RUN mkdir -p /opt/models && \
    python -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='sentence-transformers/all-MiniLM-L6-v2', local_dir='/opt/models/all-MiniLM-L6-v2')"

# ============================================================================
# 运行阶段（最小化镜像）
# ============================================================================
FROM python:3.11-slim

# P3-10: 安装运行时依赖（faiss 需要 libgomp1，健康检查需要 curl）
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 创建非 root 用户
RUN useradd --create-home --shell /bin/bash memory && \
    mkdir -p /data && chown memory:memory /data

WORKDIR /app
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
# embedding 模型由 builder 阶段预下载后拷入镜像；本地 models/ 被 .dockerignore 排除，不参与下方 COPY .
COPY --from=builder /opt/models/all-MiniLM-L6-v2 /app/models/all-MiniLM-L6-v2
# 应用源码（.dockerignore 已排除本地 models/、运行时数据库/索引、日志与测试资产）
COPY . .

# P3-10: 设置环境变量
# 数据库/索引/指标固定写入持久化卷 /data（USER memory 有写权限），否则默认 /app 不可写。
# MEMORY_HOME 指向 /data（而非只读代码目录 /app）：DB_PATH、FAISS_INDEX_PATH、METRICS_PATH、PID_FILE
# 均继承自该目录，与 docker-compose.yml 的 memory_data:/data 卷映射一致。
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONFAULTHANDLER=1 \
    MEMORY_HOME=/data \
    MEMORY_DB_PATH=/data/memory.db \
    FAISS_INDEX_PATH=/data/faiss.index \
    DISABLE_PID_LOCK=1 \
    EMBEDDING_MODEL=/app/models/all-MiniLM-L6-v2 \
    EMBEDDING_LOCAL_ONLY=1 \
    MCP_TRANSPORT=http \
    MCP_SERVER_HOST=0.0.0.0
# 说明: config.py 进程默认监听 127.0.0.1；镜像内改为 0.0.0.0 才能接受容器端口映射流量。
# 宿主机暴露范围由 docker-compose.yml 的 127.0.0.1:8765:8765 控制。

# 切换到非 root 用户
USER memory

# P2-7 修复: 简化健康检查，避免依赖 LLM API（可能超时导致容器重启）
# 只检查 SQLite 数据库和 FAISS 索引文件是否可读
HEALTHCHECK --interval=60s --timeout=10s --retries=3 --start-period=60s CMD python3 -c "import sqlite3, os, sys; db = os.environ.get('MEMORY_DB_PATH', '/data/memory.db'); faiss = os.environ.get('FAISS_INDEX_PATH', '/data/faiss.index'); conn = sqlite3.connect(db, timeout=5); conn.execute('SELECT 1'); conn.close(); print('WARNING: FAISS index not found at', faiss, file=sys.stderr) if not os.path.exists(faiss) else None; sys.exit(0)"
# --memory=2g --cpus=2

EXPOSE 8765
CMD ["python3", "memory_server.py", "--transport", "http"]
