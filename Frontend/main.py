import argparse
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from Backend.auth import AuthService, PostgresAccountStore
from Backend.Database.data.content_repository import ContentRepository
from Backend.Database.data.repository import JsonSaveRepository, MemorySaveRepository, SqliteSaveRepository
from Backend.Controller.session import GameSession
from Frontend.Page.attack_app import AttackApp
from Frontend.Page.controller import GameController
from Frontend.Page.login_window import LoginWindow
from Frontend.Page.mode_select import ModeSelectWindow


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
    session_file = d / "active_session.txt"
    while True:
        cached_user = session_file.read_text(encoding="utf-8").strip() if session_file.exists() else ""
        account = auth.find_account(cached_user) if cached_user else None
        guest = False
        if account is None:
            if session_file.exists():
                session_file.unlink()
            remembered = last.read_text(encoding="utf-8").strip() if last.exists() else ""
            login = LoginWindow(auth, remembered)
            login.mainloop()
            if login.account is None and not login.guest:
                break
            account = login.account
            guest = login.guest
            if account:
                session_file.write_text(account.username, encoding="utf-8")
                if login.remember:
                    last.write_text(account.username, encoding="utf-8")
                elif last.exists():
                    last.unlink()

        if guest or account is None:
            shown = "Tamu"
            repo = MemorySaveRepository()
        else:
            shown = account.username
            udir = d / "users"
            udir.mkdir(exist_ok=True)
            repo = SqliteSaveRepository(udir / f"{account.save_name}.db") if a.sqlite else JsonSaveRepository(udir / f"{account.save_name}.json")

        exit_app = False
        while True:
            mode_win = ModeSelectWindow(
                player=shown,
                defend_stars=sum(repo.best_stars().values()),
                attack_flags=len(repo.load_attack_flags()),
            )
            mode_win.mainloop()
            if mode_win.logged_out:
                if session_file.exists():
                    session_file.unlink()
                break
            if mode_win.selected_mode is None:
                exit_app = True
                break

            if mode_win.selected_mode == "attack":
                atk = AttackApp(repo=repo, player=shown)
                atk.mainloop()
                if atk.switch_mode:
                    continue
                if atk.logged_out:
                    if session_file.exists():
                        session_file.unlink()
                    break
                exit_app = True
                break

            ctl = GameController(GameSession(content, repo), repo, shown)
            ctl.run()
            if ctl.switch_mode:
                continue
            if ctl.logged_out:
                if session_file.exists():
                    session_file.unlink()
                break
            exit_app = True
            break

        if exit_app:
            break


if __name__ == "__main__":
    main()
