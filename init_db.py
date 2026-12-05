"""Script independiente para inicializar (y opcionalmente poblar) la base de datos SQLite."""

import argparse
from pathlib import Path

from src.database import DatabaseManager
from src.repository import SQLiteAccountRepository
from src.service import BankingService


DEFAULT_DB_PATH = Path(__file__).resolve().parent / "data" / "banking.db"


def seed_demo_data(service: BankingService) -> None:
    """Inserta datos ficticios de demostración si aún no existen cuentas."""
    existing = service.list_accounts()
    if existing:
        print(
            f"La base de datos ya contiene {len(existing)} cuenta(s); "
            "no se insertaron datos duplicados."
        )
        return

    ana = service.open_account("Ana López")
    service.deposit(ana.account_number, "1000.00")
    service.withdraw(ana.account_number, "350.00")

    carlos = service.open_account("Carlos Mendoza")
    service.deposit(carlos.account_number, "2500.00")

    print("Datos ficticios creados correctamente:")
    for account in service.list_accounts():
        print(
            f"  - Cuenta {account.account_number} | {account.holder_name} | "
            f"Saldo: {account.formatted_balance}"
        )


def main() -> None:
    """Inicializa el esquema SQLite y ejecuta acciones opcionales de reinicio o semilla."""
    parser = argparse.ArgumentParser(
        description="Inicialización de la base de datos del Sistema Bancario."
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB_PATH,
        help="Ruta al archivo SQLite (por defecto: data/banking.db).",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Elimina el archivo SQLite existente antes de recrear las tablas.",
    )
    parser.add_argument(
        "--seed",
        action="store_true",
        help="Inserta clientes y movimientos ficticios de demostración.",
    )
    args = parser.parse_args()

    if args.reset and args.db.exists():
        args.db.unlink()
        print(f"Base de datos anterior eliminada: {args.db}")

    db_manager = DatabaseManager(args.db)
    db_manager.initialize_database()
    print(f"Esquema SQLite inicializado en: {args.db}")

    if args.seed:
        repository = SQLiteAccountRepository(db_manager)
        service = BankingService(repository)
        seed_demo_data(service)


if __name__ == "__main__":
    main()
