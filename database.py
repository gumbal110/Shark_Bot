import sqlite3
from pathlib import Path
from typing import Any


DB_PATH = Path("data/shark_core.db")


class Database:
    def __init__(self, path: Path = DB_PATH) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()
        self._ensure_warning_schema()

    def connect(self) -> sqlite3.Connection:
        con = sqlite3.connect(self.path)
        con.row_factory = sqlite3.Row
        return con

    def _init_schema(self) -> None:
        with self.connect() as con:
            con.executescript(
                """
                CREATE TABLE IF NOT EXISTS guild_config (
                    guild_id INTEGER PRIMARY KEY,
                    welcome_channel_id INTEGER,
                    goodbye_channel_id INTEGER,
                    logs_channel_id INTEGER,
                    ticket_category_id INTEGER,
                    ticket_staff_role_id INTEGER,
                    ticket_logs_channel_id INTEGER,
                    announce_role_id INTEGER,
                    prefix TEXT DEFAULT '!',
                    embed_color INTEGER DEFAULT 1752220,
                    welcome_message TEXT DEFAULT '🦈 Bienvenido {mention} a {server}.\\nAhora somos {membercount} miembros.',
                    goodbye_message TEXT DEFAULT '🌊 {user} salió de {server}.\\nAhora somos {membercount} miembros.'
                );

                CREATE TABLE IF NOT EXISTS command_permissions (
                    guild_id INTEGER NOT NULL,
                    command_name TEXT NOT NULL,
                    role_id INTEGER NOT NULL,
                    PRIMARY KEY (guild_id, command_name, role_id)
                );

                CREATE TABLE IF NOT EXISTS tickets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    guild_id INTEGER NOT NULL,
                    channel_id INTEGER NOT NULL UNIQUE,
                    owner_id INTEGER NOT NULL,
                    ticket_type TEXT NOT NULL,
                    status TEXT DEFAULT 'open',
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    closed_at TEXT,
                    closed_by INTEGER
                );

                CREATE TABLE IF NOT EXISTS warnings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    guild_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    moderator_id INTEGER NOT NULL,
                    reason TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

    def ensure_guild(self, guild_id: int) -> None:
        with self.connect() as con:
            con.execute("INSERT OR IGNORE INTO guild_config (guild_id) VALUES (?)", (guild_id,))

    def _ensure_warning_schema(self) -> None:
        with self.connect() as con:
            columns = [row[1] for row in con.execute("PRAGMA table_info(warnings)")]
            if "role_id" not in columns:
                con.execute("ALTER TABLE warnings ADD COLUMN role_id INTEGER")

    def get_config(self, guild_id: int) -> sqlite3.Row:
        self.ensure_guild(guild_id)
        with self.connect() as con:
            row = con.execute("SELECT * FROM guild_config WHERE guild_id = ?", (guild_id,)).fetchone()
            if row is None:
                raise RuntimeError("No se pudo crear la configuración del servidor.")
            return row

    def set_config(self, guild_id: int, key: str, value: Any) -> None:
        allowed = {
            "welcome_channel_id",
            "goodbye_channel_id",
            "logs_channel_id",
            "ticket_category_id",
            "ticket_staff_role_id",
            "ticket_logs_channel_id",
            "announce_role_id",
            "prefix",
            "embed_color",
            "welcome_message",
            "goodbye_message",
        }
        if key not in allowed:
            raise ValueError(f"Clave de configuración no permitida: {key}")
        self.ensure_guild(guild_id)
        with self.connect() as con:
            con.execute(f"UPDATE guild_config SET {key} = ? WHERE guild_id = ?", (value, guild_id))

    def add_permission(self, guild_id: int, command_name: str, role_id: int) -> None:
        with self.connect() as con:
            con.execute(
                "INSERT OR IGNORE INTO command_permissions (guild_id, command_name, role_id) VALUES (?, ?, ?)",
                (guild_id, command_name.lower(), role_id),
            )

    def remove_permission(self, guild_id: int, command_name: str, role_id: int) -> None:
        with self.connect() as con:
            con.execute(
                "DELETE FROM command_permissions WHERE guild_id = ? AND command_name = ? AND role_id = ?",
                (guild_id, command_name.lower(), role_id),
            )

    def list_permissions(self, guild_id: int) -> list[sqlite3.Row]:
        with self.connect() as con:
            return list(
                con.execute(
                    "SELECT command_name, role_id FROM command_permissions WHERE guild_id = ? ORDER BY command_name",
                    (guild_id,),
                )
            )

    def command_roles(self, guild_id: int, command_name: str) -> list[int]:
        with self.connect() as con:
            rows = con.execute(
                "SELECT role_id FROM command_permissions WHERE guild_id = ? AND command_name = ?",
                (guild_id, command_name.lower()),
            ).fetchall()
        return [int(row["role_id"]) for row in rows]

    def create_ticket(self, guild_id: int, channel_id: int, owner_id: int, ticket_type: str) -> int:
        with self.connect() as con:
            cur = con.execute(
                "INSERT INTO tickets (guild_id, channel_id, owner_id, ticket_type) VALUES (?, ?, ?, ?)",
                (guild_id, channel_id, owner_id, ticket_type),
            )
            return int(cur.lastrowid)

    def get_ticket(self, channel_id: int) -> sqlite3.Row | None:
        with self.connect() as con:
            return con.execute("SELECT * FROM tickets WHERE channel_id = ?", (channel_id,)).fetchone()

    def close_ticket(self, channel_id: int, closed_by: int) -> None:
        with self.connect() as con:
            con.execute(
                "UPDATE tickets SET status = 'closed', closed_at = CURRENT_TIMESTAMP, closed_by = ? WHERE channel_id = ?",
                (closed_by, channel_id),
            )

    def add_warning(self, guild_id: int, user_id: int, moderator_id: int, reason: str, role_id: int | None = None) -> int:
        with self.connect() as con:
            cur = con.execute(
                "INSERT INTO warnings (guild_id, user_id, moderator_id, reason, role_id) VALUES (?, ?, ?, ?, ?)",
                (guild_id, user_id, moderator_id, reason, role_id),
            )
            return int(cur.lastrowid)

    def get_warning(self, guild_id: int, warning_id: int) -> sqlite3.Row | None:
        with self.connect() as con:
            return con.execute(
                "SELECT * FROM warnings WHERE guild_id = ? AND id = ?",
                (guild_id, warning_id),
            ).fetchone()

    def remove_warning(self, guild_id: int, warning_id: int) -> bool:
        with self.connect() as con:
            cur = con.execute(
                "DELETE FROM warnings WHERE guild_id = ? AND id = ?",
                (guild_id, warning_id),
            )
            return cur.rowcount > 0

    def get_warnings(self, guild_id: int, user_id: int) -> list[sqlite3.Row]:
        with self.connect() as con:
            return list(
                con.execute(
                    "SELECT * FROM warnings WHERE guild_id = ? AND user_id = ? ORDER BY created_at DESC",
                    (guild_id, user_id),
                )
            )
