#!/bin/bash
# 记忆引擎一键部署脚本
# 适用于轻量级部署（FAISS + SQLite）
set -euo pipefail

# P3-5: 版本常量（单一来源）
VERSION="2.3.0"  # P3-5: 与 pyproject.toml 和 SKILL.md 统一

# P3-2: 备份目录（用于回滚）
BACKUP_DIR="/tmp/memory-engine-backup-$(date +%Y%m%d_%H%M%S)"
BACKUP_FILES="memory.db faiss.index faiss_id_map.json .env .metrics.json .memory_server.pid"
# 数据库路径（与 config.py 优先级一致: ENTERPRISE_MEMORY_DB > MEMORY_DB_PATH > memory.db）
DB_PATH="${ENTERPRISE_MEMORY_DB:-${MEMORY_DB_PATH:-memory.db}}"

echo "========================================"
echo "  记忆引擎 ${VERSION} 一键部署"
echo "  FAISS + SQLite 轻量级架构"
echo "========================================"
echo ""

# P3-⑩ 修复: 部署失败回滚机制，更精确的错误处理
cleanup_on_error() {
    trap - ERR
    echo ""
    echo "❌ 部署失败！"
    if [ -d "$BACKUP_DIR" ] && [ "$(ls -A "$BACKUP_DIR" 2>/dev/null)" ]; then
        echo "🔄 尝试回滚到备份..."
        db_base="$(basename "$DB_PATH")"
        # 数据库按备份时记录的原始路径恢复（含 -wal/-shm），避免子目录路径被平铺到 ./
        if [ -f "$BACKUP_DIR/.db_path" ]; then
            saved_db="$(cat "$BACKUP_DIR/.db_path")"
            saved_dir="$(dirname "$saved_db")"
            [ "$saved_dir" != "." ] && mkdir -p "$saved_dir" 2>/dev/null || true
            # m5: 恢复前清理目标位置陈旧的 WAL/SHM/journal，避免部署期新数据通过 WAL 回灌旧库
            rm -f "${saved_db}-wal" "${saved_db}-shm" "${saved_db}-journal" 2>/dev/null || true
            for suffix in "" "-wal" "-shm"; do
                src="$BACKUP_DIR/$(basename "$saved_db")${suffix}"
                [ -f "$src" ] && cp "$src" "${saved_db}${suffix}" 2>/dev/null || true
            done
        fi
        # 只复制非空文件，避免覆盖现有文件（已在原路径恢复的数据库文件跳过）
        for f in "$BACKUP_DIR"/*; do
            [ -e "$f" ] || continue
            case "$(basename "$f")" in
                "$db_base"|"${db_base}-wal"|"${db_base}-shm") continue ;;
            esac
            cp -r "$f" ./ 2>/dev/null || true
        done
        echo "✅ 回滚完成（可能需要手动检查）"
    else
        echo "⚠️ 无有效备份可回滚"
    fi
    exit 1
}
# P3-2: 备份当前版本（如果存在）
if [ -d "venv" ] || [ -f "$DB_PATH" ]; then
    echo "[0/6] 备份当前版本..."
    mkdir -p "$BACKUP_DIR"
    [ -d "venv" ] && cp -r venv "$BACKUP_DIR/" || true
    # 热库备份：先 WAL checkpoint(TRUNCATE) 合并已提交数据，同时复制 -wal/-shm 防止并发写入丢提交
    if [ -f "$DB_PATH" ]; then
        python3 -c "
import sqlite3, sys
conn = sqlite3.connect(sys.argv[1], timeout=10)
try:
    conn.execute('PRAGMA wal_checkpoint(TRUNCATE)')
finally:
    conn.close()
" "$DB_PATH" 2>/dev/null || echo "⚠️ WAL checkpoint 跳过（python3 不可用或数据库繁忙），已保留 -wal/-shm 副本"
        cp "$DB_PATH" "$BACKUP_DIR/"
        for suffix in -wal -shm; do
            [ -f "${DB_PATH}${suffix}" ] && cp "${DB_PATH}${suffix}" "$BACKUP_DIR/" || true
        done
        # 记录数据库原始路径，供失败回滚时恢复到原路径
        printf '%s' "$DB_PATH" > "$BACKUP_DIR/.db_path"
    fi
    # P3-2: 备份更多关键文件（数据库及其 -wal/-shm 已单独处理，避免重复复制）
    for f in $BACKUP_FILES; do
        if [ "$f" != "memory.db" ]; then
            [ -f "$f" ] && cp "$f" "$BACKUP_DIR/" || true
        fi
    done
    echo "✅ 备份完成: $BACKUP_DIR"
fi

# 备份完成后注册 ERR trap：set -e/pipefail 下任一关键步骤失败都会触发回滚
trap cleanup_on_error ERR

# 1. 检查 Python 版本
echo "[1/6] 检查 Python 环境..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
REQUIRED_VERSION="3.10"
if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "❌ Python 版本不足：需要 >= $REQUIRED_VERSION，当前是 $PYTHON_VERSION"
    exit 1
fi
echo "✅ Python $PYTHON_VERSION"

# 2. 创建虚拟环境
echo ""
echo "[2/6] 创建虚拟环境..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ venv 创建完成"
else
    echo "✅ venv 已存在"
fi

# 3. 激活虚拟环境并安装依赖
echo ""
echo "[3/6] 安装依赖..."
source venv/bin/activate
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo "✅ 依赖安装完成"

# 4. 运行迁移脚本（幂等，安全）
echo ""
echo "[4/6] 检查数据库迁移..."
python3 -c "
import os
os.environ.setdefault('DEEPSEEK_API_KEY', 'deploy-check')
from memory_server import _init_db
_init_db()
" || python3 -c "
import os
os.environ.setdefault('DEEPSEEK_API_KEY', 'deploy-check')
from config import DB_PATH as CONFIG_DB_PATH
from db_migrations import run_migrations
applied = run_migrations(CONFIG_DB_PATH)
print('已应用迁移:', applied or '无')
"
echo "✅ 数据库检查完成"

# 5. 重建 FAISS 索引（如果存在旧数据）
echo ""
echo "[5/6] 重建 FAISS 索引..."
if [ -f "faiss.index" ]; then
    if python3 -c "
import os
os.environ.setdefault('DEEPSEEK_API_KEY', 'deploy-check')
from memory_server import memory_tree_reindex
result = memory_tree_reindex()
print(f'索引重建: {result}')
" 2>/dev/null; then
        echo "✅ FAISS 索引重建完成"
    else
        echo "⚠️ 索引重建跳过（可能已有有效索引或无数据）"
    fi
else
    echo "✅ 无旧索引，跳过重建"
fi

# 6. 验证安装
echo ""
echo "[6/6] 验证安装..."
python3 -c "
import os
os.environ.setdefault('DEEPSEEK_API_KEY', 'deploy-check')
from memory_server import memory_health, memory_stats
health = memory_health()
stats = memory_stats()
print(f'✅ 健康状态: {health[\"status\"]}')
print(f'✅ Memory Tree: {stats[\"memory_tree_chunks\"]} 条')
print(f'✅ 偏好记忆: {stats[\"preferences\"]} 条')
print(f'✅ 知识图谱: {stats[\"entities\"]} 实体, {stats[\"relationships\"]} 关系')
"

# 核心部署验证通过，解除失败回滚 trap
trap - ERR

echo ""
echo "========================================"
echo "  🎉 部署完成！"
echo "========================================"
echo ""
echo "启动命令:"
echo "  source venv/bin/activate"
echo "  python3 memory_server.py"
echo ""
echo "或作为 systemd 服务:"
echo "  sudo cp memory-engine.service /etc/systemd/system/"
echo "  sudo systemctl enable --now memory-engine.service"
echo ""
# 仅打印提示，不自动执行；重启需 systemd 环境且 memory-engine.service 已安装
echo "若 systemd 服务已安装，部署完成后请重启以加载新版本（需要 systemd 环境）:"
echo "  sudo systemctl restart memory-engine"
echo ""
