"""Sao lưu SQL trên máy chủ và khôi phục vào cơ sở dữ liệu kiểm tra riêng."""
import os
import re
import shutil
import subprocess
import threading
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

LOCK = threading.Lock()
BACKUP_ID = re.compile(r"\d{8}T\d{6}Z-[0-9a-f]{12}\.sql")
IDENTIFIER = re.compile(r"[A-Za-z0-9_]{1,64}")


def backup_directory():
    path = Path(os.getenv("DENTAL_BACKUP_DIR", ".admin-backups")).resolve()
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    return path


def list_backups():
    return [
        {"backup_id": path.name, "bytes": path.stat().st_size}
        for path in sorted(backup_directory().iterdir(), reverse=True)
        if BACKUP_ID.fullmatch(path.name) and not path.is_symlink() and path.is_file()
    ][:100]


def database_names():
    source = os.getenv("DB_NAME", "dental_clinic")
    target = os.getenv("DENTAL_RESTORE_DB", "")
    if not IDENTIFIER.fullmatch(source):
        raise ValueError("Tên cơ sở dữ liệu nguồn không hợp lệ.")
    return source, target


def run_client(tool, candidates, database, options, **streams):
    executable = os.getenv(tool) or next(
        (path for name in candidates if (path := shutil.which(name))), None
    )
    if not executable:
        raise ValueError(f"Máy chủ chưa cấu hình công cụ {tool}.")
    env = os.environ.copy()
    env["MYSQL_PWD"] = os.getenv("DB_PASSWORD", "")
    command = [
        executable, "--no-defaults",
        "--host=" + os.getenv("DB_HOST", "127.0.0.1"),
        "--port=" + str(int(os.getenv("DB_PORT", "3306"))),
        "--user=" + os.getenv("DB_USER", "root"),
        "--default-character-set=utf8mb4",
        *options, database,
    ]
    try:
        subprocess.run(command, env=env, stderr=subprocess.DEVNULL,
                       check=True, timeout=240, **streams)
    except (OSError, subprocess.SubprocessError) as exc:
        raise RuntimeError("Công cụ sao lưu hoặc phục hồi MySQL thất bại.") from exc


def create_backup():
    source, _ = database_names()
    directory = backup_directory()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    name = f"{stamp}-{uuid4().hex[:12]}.sql"
    with LOCK:
        with NamedTemporaryFile(dir=directory, suffix=".tmp", delete=False) as output:
            pending = Path(output.name)
            try:
                run_client("DENTAL_DUMP_BIN", ("mariadb-dump", "mysqldump"),
                           source, ["--single-transaction", "--quick", "--skip-lock-tables",
                                    "--skip-add-drop-table", "--skip-triggers"],
                           stdout=output)
            except BaseException:
                output.close()
                pending.unlink(missing_ok=True)
                raise
        pending.replace(directory / name)
    return {"backup_id": name}


def restore_backup(cursor, backup_id, confirmation):
    source, target = database_names()
    if not IDENTIFIER.fullmatch(target) or target.casefold() == source.casefold():
        raise ValueError("Cấu hình DENTAL_RESTORE_DB phải trỏ tới một cơ sở dữ liệu riêng.")
    if confirmation != target or not BACKUP_ID.fullmatch(backup_id):
        raise ValueError("Mã bản sao hoặc tên cơ sở dữ liệu xác nhận không hợp lệ.")
    path = backup_directory() / backup_id
    with LOCK:
        if path.is_symlink() or not path.is_file():
            raise ValueError("Không tìm thấy bản sao lưu.")
        cursor.execute("SELECT COUNT(*) AS total FROM information_schema.tables "
                       "WHERE table_schema=%s", (target,))
        if cursor.fetchone()["total"]:
            raise ValueError("Cơ sở dữ liệu phục hồi phải trống.")
        with path.open("rb") as backup:
            run_client("DENTAL_MYSQL_BIN", ("mariadb", "mysql"), target, ["--binary-mode", "--local-infile=0"],
                       stdin=backup, stdout=subprocess.DEVNULL)
    return {"backup_id": backup_id, "database": target}


def disk_free_bytes():
    return shutil.disk_usage(backup_directory()).free
