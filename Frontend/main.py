import argparse
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from Backend.auth import AuthService, PostgresAccountStore
from Backend.Database.data.content_repository import ContentRepository
from Backend.Database.data.repository import JsonSaveRepository, SqliteSaveRepository
from Backend.Controller.session import GameSession
from Frontend.Page.controller import GameController
from Frontend.Page.login_window import LoginWindow


def main():
    load_dotenv(ROOT / ".env")
    p = argparse.ArgumentParser(description="NETWATCH: Operation Blackout")
    p.add_argument("--sqlite", action="store_true", help="simpan progres ke SQLite (default: JSON)")
    p.add_argument("--pg-dsn", default="", help="DSN PostgreSQL untuk akun login/register")
    p.add_argument("--save-dir", default=str(Path.home() / ".netwatch"))
    a = p.parse_args()
    d = Path(a.save_dir)
    d.mkdir(parents=True, exist_ok=True)
    auth = AuthService(PostgresAccountStore(a.pg_dsn or None))
    content = ContentRepository()
    last = d / "last_user.txt"
    while True:
        remembered = last.read_text(encoding="utf-8").strip() if last.exists() else ""
        login = LoginWindow(auth, remembered)
        login.mainloop()
        if login.account is None and not login.guest:
            break
        if login.account:
            if login.remember:
                last.write_text(login.account.username, encoding="utf-8")
            elif last.exists():
                last.unlink()
        name = login.account.save_name if login.account else "tamu"
        shown = login.account.username if login.account else "Tamu"
        udir = d / "users"
        udir.mkdir(exist_ok=True)
        repo = SqliteSaveRepository(udir / f"{name}.db") if a.sqlite else JsonSaveRepository(udir / f"{name}.json")
        ctl = GameController(GameSession(content, repo), repo, shown)
        ctl.run()
        if not ctl.logged_out:
            break


if __name__ == "__main__":
    main()
