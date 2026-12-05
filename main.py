"""Punto de entrada principal del sistema bancario de escritorio."""

import argparse
from pathlib import Path

from src.database import DatabaseManager
from src.repository import SQLiteAccountRepository
from src.service import BankingService
from src.ui import BankingApp


DEFAULT_DB_PATH = Path(__file__).resolve().parent / "data" / "banking.db"


def parse_args() -> argparse.Namespace:
    """Interpreta los argumentos opcionales de línea de comandos."""
    parser = argparse.ArgumentParser(
        description="Aplicación bancaria de escritorio con Tkinter y SQLite."
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB_PATH,
        help="Ruta personalizada al archivo de base de datos SQLite.",
    )
    return parser.parse_args()


def main() -> None:
    """Inicializa la base de datos, ensambla las capas y ejecuta la interfaz gráfica."""
    args = parse_args()
    db_manager = DatabaseManager(args.db)
    db_manager.initialize_database()

    repository = SQLiteAccountRepository(db_manager)
    service = BankingService(repository)

    app = BankingApp(service)
    app.mainloop()


if __name__ == "__main__":
    main()
