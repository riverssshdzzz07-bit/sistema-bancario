"""Gestión de conexiones y esquema de base de datos SQLite."""

import sqlite3
from pathlib import Path

from src.exceptions import PersistenceError


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS accounts (
    account_number TEXT PRIMARY KEY,
    holder_name TEXT NOT NULL,
    balance_cents INTEGER NOT NULL CHECK (balance_cents >= 0),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_number TEXT NOT NULL,
    operation_type TEXT NOT NULL CHECK (operation_type IN ('Depósito', 'Retiro')),
    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
    balance_after_cents INTEGER NOT NULL CHECK (balance_after_cents >= 0),
    created_at TEXT NOT NULL,
    FOREIGN KEY (account_number) REFERENCES accounts (account_number) ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_transactions_account_id
    ON transactions (account_number, id DESC);
"""


class DatabaseManager:
    """Encapsula la conexión y la inicialización del esquema SQLite."""

    def __init__(self, db_path: str | Path) -> None:
        """Inicializa el administrador con la ruta al archivo SQLite."""
        self.db_path = Path(db_path)

    def connect(self) -> sqlite3.Connection:
        """Abre una conexión SQLite configurada con claves foráneas y transacciones explícitas."""
        try:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            connection = sqlite3.connect(
                self.db_path,
                isolation_level=None,
                timeout=10.0,
            )
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA foreign_keys = ON;")
            return connection
        except sqlite3.Error as exc:
            raise PersistenceError(
                f"No se pudo conectar con la base de datos SQLite: {exc}"
            ) from exc

    def initialize_database(self) -> None:
        """Crea las tablas e índices requeridos si aún no existen."""
        conn: sqlite3.Connection | None = None
        try:
            conn = self.connect()
            conn.executescript(SCHEMA_SQL)
        except sqlite3.Error as exc:
            raise PersistenceError(
                f"No se pudo inicializar el esquema de la base de datos: {exc}"
            ) from exc
        finally:
            if conn is not None:
                conn.close()
