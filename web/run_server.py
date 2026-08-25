# =====================================
# run_server.py
# 髢狗匱繧ｵ繝ｼ繝占ｵｷ蜍包ｼ・B繝代せ縺ｯ config.ini 蝗ｺ螳夲ｼ・
# 譁ｹ驥晢ｼ・
# - 迺ｰ蠅・､画焚 ERP_DB 縺ｯ菴ｿ繧上↑縺・ｼ上そ繝・ヨ縺励↑縺・
# - DB繝代せ縺ｯ web/config.py(load_settings) 竊・config.ini 縺ｧ豎ｺ螳・
# =====================================

# =====================================
# import
# =====================================
import sys
import time
import atexit
import signal
import threading
from contextlib import suppress
from pathlib import Path
import shutil
import datetime
from werkzeug.serving import make_server
from config import load_settings

import os

print("CWD =", os.getcwd())

STOP_EVENT = threading.Event()
KEEP_BACKUPS = 7  # 譛譁ｰ7荳紋ｻ｣縺縺第ｮ九☆


# =====================================
# 繝舌ャ繧ｯ繧｢繝・・菫晏ｭ伜・
# =====================================
def _backup_dir() -> Path:
    root = Path(__file__).resolve().parents[1]  # ERP_HTML
    d = root / "backup"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _list_backups_sorted(d: Path):
    # erp.db_YYYYMMDD_HHMMSS.bak 繧呈Φ螳・
    return sorted(d.glob("erp.db_*.bak"), key=lambda p: p.name)


def _prune_old_backups(d: Path, keep: int) -> None:
    files = _list_backups_sorted(d)
    if len(files) <= keep:
        return
    for p in files[: len(files) - keep]:
        with suppress(Exception):
            pass
            p.unlink()


def backup_db_daily(db_path: str) -> None:
    p = Path(db_path)
    if not p.exists():
        return

    d = _backup_dir()
    stamp = datetime.date.today().strftime("%Y%m%d")

    # 蜷梧律蛻・′譌｢縺ｫ縺ゅｌ縺ｰ菴輔ｂ縺励↑縺・ｼ・譌･1蝗橸ｼ・
    if list(d.glob(f"erp.db_{stamp}_*.bak")):
        _prune_old_backups(d, KEEP_BACKUPS)
        return

    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    dst = d / f"erp.db_{ts}.bak"
    shutil.copy2(p, dst)

    # 菴懊▲縺溷ｾ後↓荳紋ｻ｣謨ｰ繧呈純縺医ｋ
    _prune_old_backups(d, KEEP_BACKUPS)


# =====================================
# 繧ｵ繝ｼ繝舌せ繝ｬ繝・ラ
# =====================================
class ServerThread(threading.Thread):
    def __init__(self, host: str, port: int, wsgi_app):
        super().__init__(daemon=True)
        self.server = make_server(host, port, wsgi_app)

    def run(self):
        self.server.serve_forever()

    def shutdown(self):
        self.server.shutdown()


# =====================================
# main
# =====================================
def main() -> int:
    settings = load_settings()

    # 閾ｪ蜍輔ヰ繝・け繧｢繝・・・・譌･1蝗・+ 譛譁ｰ7荳紋ｻ｣菫晄戟
    backup_db_daily(settings.db_path)

    # 縺薙％縺ｧ import・磯・分蝗ｺ螳夲ｼ・
    # app.py 蜀・Κ縺・ERP_DB 繧貞盾辣ｧ縺励※縺・※繧ゅ〉un_server 蛛ｴ縺ｧ縺ｯ繧ｻ繝・ヨ縺励↑縺・
    from app import app;  # noqa: E402

    # 笘・Ο繝・け蟇ｾ雎｡DB縺ｯ config.ini縺ｧ豎ｺ繧√◆繧ゅ・縺ｫ蝗ｺ螳・
    

    def cleanup():
        if STOP_EVENT.is_set():
            return
        STOP_EVENT.set()
        with suppress(Exception):
            pass
    atexit.register(cleanup)

    server = ServerThread(settings.host, settings.port, app)
    server.start()

    print(f"ERP Web running: http://{settings.host}:{settings.port}", flush=True)
    print("DB:", settings.db_path, flush=True)
    print("LANG:", settings.default_lang, flush=True)
    print("Backup: daily (keep latest 7)", flush=True)
    print("Press Ctrl+C to stop...", flush=True)

    def handle_stop(signum=None, frame=None):
        if STOP_EVENT.is_set():
            return
        STOP_EVENT.set()
        with suppress(Exception):
            pass
            server.shutdown()
        cleanup()

    signal.signal(signal.SIGINT, handle_stop)
    with suppress(Exception):
        signal.signal(signal.SIGTERM, handle_stop)

    try:
        while not STOP_EVENT.is_set():
            time.sleep(0.2)
    except KeyboardInterrupt:
        handle_stop()
    finally:
        with suppress(Exception):
            pass
            server.join(timeout=5)

    return 0


if __name__ == "__main__":
    sys.exit(main())




