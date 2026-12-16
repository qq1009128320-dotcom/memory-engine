#!/usr/bin/env python3
"""
记忆引擎每日备份脚本
- 备份 config.DB_PATH（默认 memory.db）+ config.FAISS_INDEX_PATH（默认 faiss.index）
- 备份前做完整性检查
- 默认保留 30 天历史（可用 BACKUP_RETENTION_DAYS 或 --retention-days N 覆盖）
- 仅清理本脚本产物模式（memory_*.db.gz / memory_*.tmp.db / faiss_*.index）
- 静默成功，异常时输出报警信息
- 支持 --dry-run / --retention-days N / --help

路径随 config 解析（支持 MEMORY_HOME 安装态）；BACKUP_DIR 可由环境变量覆盖
（优先级：BACKUP_DIR 环境变量 > <DATA_DIR>/backups）。
"""
import argparse
import gzip
import os
import re
import shutil
import sqlite3
import sys
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if (ROOT / "config.py").is_file() and str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import config

DB_PATH = Path(config.DB_PATH)
FAISS_PATH = Path(config.FAISS_INDEX_PATH)
DEFAULT_RETENTION_DAYS = 30

# 仅清理本脚本自身生成的备份产物模式，绝不删除共享目录中的无关文件
_MANAGED_BACKUP_PATTERNS = (
    re.compile(r"^memory_\d{8}_\d{6}\.db\.gz$"),
    re.compile(r"^memory_\d{8}_\d{6}\.tmp\.db$"),
    re.compile(r"^faiss_\d{8}_\d{6}\.index$"),
)


def _is_managed_backup_name(name: str) -> bool:
    return any(pattern.match(name) for pattern in _MANAGED_BACKUP_PATTERNS)


def _resolve_backup_dir(env: dict[str, str] | None = None) -> Path:
    """备份目录：BACKUP_DIR 环境变量优先，否则 <DATA_DIR>/backups。"""
    source = os.environ if env is None else env
    raw = (source.get("BACKUP_DIR") or "").strip()
    if raw:
        return Path(raw).expanduser()
    return Path(config.DATA_DIR) / "backups"


def _resolve_retention_days(
    cli_value: int | None = None, env: dict[str, str] | None = None
) -> int:
    """保留天数：--retention-days 优先；否则读 BACKUP_RETENTION_DAYS，非法回退 30 并告警。"""
    if cli_value is not None:
        return int(cli_value)
    source = os.environ if env is None else env
    raw = (source.get("BACKUP_RETENTION_DAYS") or "").strip()
    if not raw:
        return DEFAULT_RETENTION_DAYS
    try:
        days = int(raw)
    except ValueError:
        days = 0
    if days < 1:
        print(
            f"[WARN] BACKUP_RETENTION_DAYS 无效: {raw!r}（需为正整数），"
            f"回退默认值 {DEFAULT_RETENTION_DAYS}",
            file=sys.stderr,
        )
        return DEFAULT_RETENTION_DAYS
    return days


def _positive_int(value: str) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        raise argparse.ArgumentTypeError(f"需为正整数: {value!r}") from None
    if parsed < 1:
        raise argparse.ArgumentTypeError(f"需为正整数: {value!r}")
    return parsed


def _iter_expired_backups(backup_dir: Path, cutoff: datetime) -> list[Path]:
    """返回本脚本产物模式且早于 cutoff 的备份文件列表。"""
    if not backup_dir.is_dir():
        return []
    try:
        entries = sorted(backup_dir.iterdir())
    except OSError:
        return []
    expired: list[Path] = []
    for entry in entries:
        if not entry.is_file() or not _is_managed_backup_name(entry.name):
            continue
        try:
            mtime = datetime.fromtimestamp(entry.stat().st_mtime)
        except OSError:
            continue
        if mtime < cutoff:
            expired.append(entry)
    return expired


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "记忆引擎每日备份脚本：备份 SQLite 数据库与 FAISS 索引，并清理过期备份"
            "（仅清理本脚本产物 memory_*.db.gz / memory_*.tmp.db / faiss_*.index）。"
        )
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="只打印将执行的备份/清理动作，不写入或删除任何文件",
    )
    parser.add_argument(
        "--retention-days",
        type=_positive_int,
        default=None,
        metavar="N",
        help="保留天数（正整数，覆盖 BACKUP_RETENTION_DAYS，默认 30）",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    dry_run = bool(args.dry_run)

    backup_dir = _resolve_backup_dir()
    retention_days = _resolve_retention_days(args.retention_days)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    errors: list[str] = []

    db_exists = DB_PATH.is_file()
    faiss_exists = FAISS_PATH.is_file()

    if dry_run:
        print(f"[DRY-RUN] 备份目录: {backup_dir}")
        print(f"[DRY-RUN] 保留期: {retention_days} 天")
        if not db_exists:
            print(f"[DRY-RUN] 将跳过数据库备份（文件不存在）: {DB_PATH}")
        if not faiss_exists:
            print(f"[DRY-RUN] 将跳过 FAISS 索引备份（文件不存在）: {FAISS_PATH}")
        if not db_exists and not faiss_exists:
            return 0
        if db_exists:
            print(
                f"[DRY-RUN] 将备份数据库: {DB_PATH} -> "
                f"{backup_dir / f'memory_{timestamp}.db.gz'}"
            )
        if faiss_exists:
            print(
                f"[DRY-RUN] 将备份 FAISS 索引: {FAISS_PATH} -> "
                f"{backup_dir / f'faiss_{timestamp}.index'}"
            )
        cutoff = datetime.now() - timedelta(days=retention_days)
        for fpath in _iter_expired_backups(backup_dir, cutoff):
            print(f"[DRY-RUN] 将删除过期备份: {fpath}")
        return 0

    if not db_exists:
        print(f"[SKIP] 数据库文件不存在，跳过数据库备份: {DB_PATH}", file=sys.stderr)
    if not faiss_exists:
        print(f"[SKIP] FAISS 索引不存在，跳过索引备份: {FAISS_PATH}", file=sys.stderr)
    if not db_exists and not faiss_exists:
        return 0

    os.makedirs(backup_dir, exist_ok=True)

    if db_exists:
        # 1. 完整性检查
        try:
            conn = sqlite3.connect(str(DB_PATH))
            result = conn.execute("PRAGMA integrity_check").fetchone()
            conn.close()
            if result[0] != "ok":
                errors.append(f"INTEGRITY_CHECK_FAILED: {result[0]}")
        except Exception as e:
            errors.append(f"INTEGRITY_CHECK_ERROR: {e}")

        # 2. WAL checkpoint
        try:
            conn = sqlite3.connect(str(DB_PATH))
            conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            conn.close()
        except Exception as e:
            errors.append(f"WAL_CHECKPOINT_ERROR: {e}")

        # 3. 备份数据库（使用 SQLite 在线备份 API，保证并发写入下的快照一致性）
        db_backup = backup_dir / f"memory_{timestamp}.db.gz"
        tmp_db = backup_dir / f"memory_{timestamp}.tmp.db"
        try:
            src = sqlite3.connect(str(DB_PATH), timeout=10)
            dst = sqlite3.connect(str(tmp_db))
            try:
                src.backup(dst)
            finally:
                dst.close()
                src.close()

            # 验证备份产物的完整性
            check_conn = sqlite3.connect(str(tmp_db))
            try:
                backup_integrity = check_conn.execute("PRAGMA integrity_check").fetchone()[0]
            finally:
                check_conn.close()
            if backup_integrity != "ok":
                errors.append(f"BACKUP_INTEGRITY_FAILED: {backup_integrity}")

            with open(tmp_db, "rb") as src_f, gzip.open(db_backup, "wb") as dst_f:
                shutil.copyfileobj(src_f, dst_f)
            os.remove(tmp_db)
        except Exception as e:
            errors.append(f"DB_BACKUP_ERROR: {e}")
            if os.path.exists(tmp_db):
                try:
                    os.remove(tmp_db)
                except Exception:
                    pass

    # 4. 备份 FAISS 索引
    if faiss_exists:
        faiss_backup = backup_dir / f"faiss_{timestamp}.index"
        try:
            shutil.copy2(FAISS_PATH, faiss_backup)
        except Exception as e:
            errors.append(f"FAISS_BACKUP_ERROR: {e}")

    # 5. 清理过期备份（仅删除本脚本产物模式，绝不影响共享目录中的其他文件）
    cutoff = datetime.now() - timedelta(days=retention_days)
    for fpath in _iter_expired_backups(backup_dir, cutoff):
        try:
            fpath.unlink()
        except OSError:
            pass

    # 6. 统计（保留供人工排查时启用）
    if errors:
        for e in errors:
            print(f"[ERROR] {e}", file=sys.stderr)
        return 1
    # 静默成功 — cronjob watchdog 模式下空输出 = 正常
    # 如需日志：取消下面注释
    # print(f"Backup OK: {timestamp} | db=... faiss=... | total_backups=...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
