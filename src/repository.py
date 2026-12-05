"""Repositorio SQLite para persistencia transaccional de cuentas y movimientos."""

import sqlite3
from typing import Protocol

from src.database import DatabaseManager
from src.exceptions import (
    AccountNotFoundError,
    InsufficientFundsError,
    PersistenceError,
)
from src.models import Account, OperationType, Transaction, format_currency


class AccountRepository(Protocol):
    """Contrato de acceso a datos para cuentas bancarias y movimientos."""

    def create_account(self, holder_name: str, created_at: str) -> Account:
        """Crea y persiste una cuenta nueva con saldo inicial en cero."""

    def get_account(self, account_number: str) -> Account | None:
        """Obtiene una cuenta por su número o None si no existe."""

    def list_accounts(self) -> list[Account]:
        """Retorna todas las cuentas ordenadas por número ascendente."""

    def apply_movement(
        self,
        account_number: str,
        operation_type: OperationType,
        amount_cents: int,
        created_at: str,
    ) -> tuple[Account, Transaction]:
        """Actualiza el saldo y registra el movimiento dentro de una misma transacción."""

    def get_transactions(self, account_number: str) -> list[Transaction]:
        """Lista los movimientos de una cuenta en orden cronológico."""


class SQLiteAccountRepository:
    """Implementación en SQLite del repositorio de cuentas y movimientos."""

    def __init__(self, db_manager: DatabaseManager) -> None:
        """Inicializa el repositorio con un administrador de base de datos."""
        self._db = db_manager

    @staticmethod
    def _row_to_account(row: sqlite3.Row) -> Account:
        """Mapea una fila SQLite de la tabla accounts al modelo Account."""
        return Account(
            account_number=str(row["account_number"]),
            holder_name=str(row["holder_name"]),
            balance_cents=int(row["balance_cents"]),
            created_at=str(row["created_at"]),
        )

    @staticmethod
    def _row_to_transaction(row: sqlite3.Row) -> Transaction:
        """Mapea una fila SQLite de la tabla transactions al modelo Transaction."""
        return Transaction(
            transaction_id=int(row["id"]),
            account_number=str(row["account_number"]),
            operation_type=OperationType(str(row["operation_type"])),
            amount_cents=int(row["amount_cents"]),
            balance_after_cents=int(row["balance_after_cents"]),
            created_at=str(row["created_at"]),
        )

    def create_account(self, holder_name: str, created_at: str) -> Account:
        """Genera un número de cuenta único y guarda la cuenta con saldo $0.00."""
        conn: sqlite3.Connection | None = None
        try:
            conn = self._db.connect()
            conn.execute("BEGIN IMMEDIATE;")

            row = conn.execute(
                "SELECT COALESCE(MAX(CAST(account_number AS INTEGER)), 0) AS max_num FROM accounts;"
            ).fetchone()
            candidate = int(row["max_num"]) + 1 if row is not None else 1

            while True:
                account_number = f"{candidate:04d}"
                exists = conn.execute(
                    "SELECT 1 FROM accounts WHERE account_number = ?;",
                    (account_number,),
                ).fetchone()
                if exists is None:
                    break
                candidate += 1

            conn.execute(
                """
                INSERT INTO accounts (account_number, holder_name, balance_cents, created_at)
                VALUES (?, ?, ?, ?);
                """,
                (account_number, holder_name, 0, created_at),
            )
            conn.commit()
            return Account(
                account_number=account_number,
                holder_name=holder_name,
                balance_cents=0,
                created_at=created_at,
            )
        except sqlite3.Error as exc:
            if conn is not None:
                conn.rollback()
            raise PersistenceError(f"Error al crear la cuenta en SQLite: {exc}") from exc
        finally:
            if conn is not None:
                conn.close()

    def get_account(self, account_number: str) -> Account | None:
        """Busca una cuenta por su número exacto usando consulta parametrizada."""
        conn: sqlite3.Connection | None = None
        try:
            conn = self._db.connect()
            row = conn.execute(
                """
                SELECT account_number, holder_name, balance_cents, created_at
                FROM accounts
                WHERE account_number = ?;
                """,
                (account_number,),
            ).fetchone()
            return self._row_to_account(row) if row is not None else None
        except sqlite3.Error as exc:
            raise PersistenceError(f"Error al consultar la cuenta: {exc}") from exc
        finally:
            if conn is not None:
                conn.close()

    def list_accounts(self) -> list[Account]:
        """Obtiene todas las cuentas registradas ordenadas por número."""
        conn: sqlite3.Connection | None = None
        try:
            conn = self._db.connect()
            rows = conn.execute(
                """
                SELECT account_number, holder_name, balance_cents, created_at
                FROM accounts
                ORDER BY account_number ASC;
                """
            ).fetchall()
            return [self._row_to_account(row) for row in rows]
        except sqlite3.Error as exc:
            raise PersistenceError(f"Error al listar cuentas: {exc}") from exc
        finally:
            if conn is not None:
                conn.close()

    def apply_movement(
        self,
        account_number: str,
        operation_type: OperationType,
        amount_cents: int,
        created_at: str,
    ) -> tuple[Account, Transaction]:
        """Ejecuta actualización de saldo e inserción del movimiento de forma atómica."""
        conn: sqlite3.Connection | None = None
        try:
            conn = self._db.connect()
            conn.execute("BEGIN IMMEDIATE;")

            account_row = conn.execute(
                """
                SELECT account_number, holder_name, balance_cents, created_at
                FROM accounts
                WHERE account_number = ?;
                """,
                (account_number,),
            ).fetchone()

            if account_row is None:
                conn.rollback()
                raise AccountNotFoundError(
                    f"No existe una cuenta con el número '{account_number}'."
                )

            current_balance_cents = int(account_row["balance_cents"])

            if operation_type is OperationType.DEPOSIT:
                new_balance_cents = current_balance_cents + amount_cents
            elif operation_type is OperationType.WITHDRAWAL:
                if amount_cents > current_balance_cents:
                    conn.rollback()
                    raise InsufficientFundsError(
                        "Saldo insuficiente. "
                        f"Disponible: {format_currency(current_balance_cents)}, "
                        f"solicitado: {format_currency(amount_cents)}."
                    )
                new_balance_cents = current_balance_cents - amount_cents
            else:
                conn.rollback()
                raise PersistenceError(f"Tipo de operación no soportado: {operation_type}")

            conn.execute(
                """
                UPDATE accounts
                SET balance_cents = ?
                WHERE account_number = ?;
                """,
                (new_balance_cents, account_number),
            )

            cursor = conn.execute(
                """
                INSERT INTO transactions (
                    account_number,
                    operation_type,
                    amount_cents,
                    balance_after_cents,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?);
                """,
                (
                    account_number,
                    operation_type.value,
                    amount_cents,
                    new_balance_cents,
                    created_at,
                ),
            )
            transaction_id = int(cursor.lastrowid)
            conn.commit()

            updated_account = Account(
                account_number=str(account_row["account_number"]),
                holder_name=str(account_row["holder_name"]),
                balance_cents=new_balance_cents,
                created_at=str(account_row["created_at"]),
            )
            created_transaction = Transaction(
                transaction_id=transaction_id,
                account_number=account_number,
                operation_type=operation_type,
                amount_cents=amount_cents,
                balance_after_cents=new_balance_cents,
                created_at=created_at,
            )
            return updated_account, created_transaction
        except (AccountNotFoundError, InsufficientFundsError):
            raise
        except sqlite3.Error as exc:
            if conn is not None:
                conn.rollback()
            raise PersistenceError(
                f"No se pudo completar la transacción en SQLite: {exc}"
            ) from exc
        finally:
            if conn is not None:
                conn.close()

    def get_transactions(self, account_number: str) -> list[Transaction]:
        """Obtiene el historial cronológico de movimientos de una cuenta."""
        conn: sqlite3.Connection | None = None
        try:
            conn = self._db.connect()
            rows = conn.execute(
                """
                SELECT id, account_number, operation_type, amount_cents, balance_after_cents, created_at
                FROM transactions
                WHERE account_number = ?
                ORDER BY id ASC;
                """,
                (account_number,),
            ).fetchall()
            return [self._row_to_transaction(row) for row in rows]
        except sqlite3.Error as exc:
            raise PersistenceError(f"Error al consultar movimientos: {exc}") from exc
        finally:
            if conn is not None:
                conn.close()
