"""Suite de pruebas automatizadas para dominio, persistencia SQLite e interfaz Tkinter."""

import tempfile
import tkinter as tk
import unittest
from decimal import Decimal
from pathlib import Path

from src.database import DatabaseManager
from src.exceptions import (
    AccountNotFoundError,
    InsufficientFundsError,
    PersistenceError,
    ValidationError,
)
from src.models import OperationType
from src.repository import SQLiteAccountRepository
from src.service import BankingService
from src.ui import BankingApp


class BankingSystemTestCase(unittest.TestCase):
    """Pruebas funcionales, de persistencia, atomicidad e interfaz gráfica."""

    def setUp(self) -> None:
        self._temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self._temp_dir.name) / "test_banking.db"
        self.service = self._build_service(self.db_path)

    def tearDown(self) -> None:
        self._temp_dir.cleanup()

    @staticmethod
    def _build_service(db_path: Path) -> BankingService:
        db_manager = DatabaseManager(db_path)
        db_manager.initialize_database()
        repository = SQLiteAccountRepository(db_manager)
        return BankingService(repository)

    def test_01_open_account_and_name_validation(self) -> None:
        """Prueba mínima 1: apertura con nombre completo y saldo inicial $0.00."""
        for invalid_name in ("", "   ", "Ana", "Ana 123", "12345", "A B"):
            with self.subTest(invalid_name=invalid_name):
                with self.assertRaises(ValidationError):
                    self.service.open_account(invalid_name)

        acc1 = self.service.open_account("  Ana   López  ")
        acc2 = self.service.open_account("Carlos Mendoza")

        self.assertEqual(acc1.account_number, "0001")
        self.assertEqual(acc1.holder_name, "Ana López")
        self.assertEqual(acc1.balance, Decimal("0.00"))
        self.assertEqual(acc1.formatted_balance, "$0.00")

        self.assertEqual(acc2.account_number, "0002")
        self.assertNotEqual(acc1.account_number, acc2.account_number)
        self.assertEqual(acc2.balance, Decimal("0.00"))

    def test_02_deposit_and_withdraw_flow(self) -> None:
        """Prueba mínima 2: depósito $1,000.00 y retiro $350.00 => saldo $650.00."""
        account = self.service.open_account("Ana López")

        acc_after_dep, tx_dep = self.service.deposit(account.account_number, "1000.00")
        self.assertEqual(acc_after_dep.balance, Decimal("1000.00"))
        self.assertEqual(acc_after_dep.formatted_balance, "$1,000.00")
        self.assertEqual(tx_dep.operation_type, OperationType.DEPOSIT)
        self.assertEqual(tx_dep.amount, Decimal("1000.00"))

        acc_after_wdr, tx_wdr = self.service.withdraw(account.account_number, "350.00")
        self.assertEqual(acc_after_wdr.balance, Decimal("650.00"))
        self.assertEqual(acc_after_wdr.formatted_balance, "$650.00")
        self.assertEqual(tx_wdr.operation_type, OperationType.WITHDRAWAL)
        self.assertEqual(tx_wdr.amount, Decimal("350.00"))

        loaded_account, history = self.service.get_account_summary(account.account_number)
        self.assertEqual(loaded_account.balance, Decimal("650.00"))
        self.assertEqual(len(history), 2)
        self.assertEqual(history[0].formatted_balance_after, "$1,000.00")
        self.assertEqual(history[1].formatted_balance_after, "$650.00")

    def test_03_rejected_operations_preserve_balance_and_history(self) -> None:
        """Prueba mínima 3: retiro excesivo e importes inválidos no alteran saldo ni historial."""
        account = self.service.open_account("Ana López")
        self.service.deposit(account.account_number, "1000.00")
        self.service.withdraw(account.account_number, "350.00")

        with self.assertRaises(InsufficientFundsError):
            self.service.withdraw(account.account_number, "700.00")

        for invalid_amount in ("", "0", "0.00", "-100", "10.123", "abc", "1,00.00"):
            with self.subTest(invalid_amount=invalid_amount):
                with self.assertRaises(ValidationError):
                    self.service.deposit(account.account_number, invalid_amount)

        with self.assertRaises(AccountNotFoundError):
            self.service.deposit("9999", "100.00")

        with self.assertRaises(AccountNotFoundError):
            self.service.get_account_summary("9999")

        loaded_account, history = self.service.get_account_summary(account.account_number)
        self.assertEqual(loaded_account.balance, Decimal("650.00"))
        self.assertEqual(len(history), 2)

    def test_04_persistence_across_restart_and_full_withdrawal_to_zero(self) -> None:
        """Pruebas mínimas 4 y 5: reinicio con persistencia y retiro total a $0.00."""
        account = self.service.open_account("Ana López")
        self.service.deposit(account.account_number, "1000.00")
        self.service.withdraw(account.account_number, "350.00")

        # Simula cierre y reinicio creando instancias completamente nuevas sobre el mismo archivo DB
        restarted_service = self._build_service(self.db_path)
        reloaded_account, reloaded_history = restarted_service.get_account_summary("0001")

        self.assertEqual(reloaded_account.holder_name, "Ana López")
        self.assertEqual(reloaded_account.balance, Decimal("650.00"))
        self.assertEqual(reloaded_account.formatted_balance, "$650.00")
        self.assertEqual(len(reloaded_history), 2)

        # Retiro exacto por el saldo disponible ($650.00) -> debe dejar saldo en $0.00
        final_account, final_tx = restarted_service.withdraw("0001", "650.00")
        self.assertEqual(final_account.balance, Decimal("0.00"))
        self.assertEqual(final_account.formatted_balance, "$0.00")
        self.assertEqual(final_tx.formatted_balance_after, "$0.00")

        # Nuevo reinicio verifica que el saldo $0.00 y los 3 movimientos persisten
        restarted_again = self._build_service(self.db_path)
        persisted_account, persisted_history = restarted_again.get_account_summary("0001")
        self.assertEqual(persisted_account.formatted_balance, "$0.00")
        self.assertEqual(len(persisted_history), 3)

    def test_05_atomic_transaction_rollback_on_db_failure(self) -> None:
        """Verifica que un fallo al insertar movimiento revierte también la actualización de saldo."""
        account = self.service.open_account("Sofía Ramírez")
        self.service.deposit(account.account_number, "500.00")

        db_manager = DatabaseManager(self.db_path)
        conn = db_manager.connect()
        try:
            conn.execute(
                """
                CREATE TRIGGER fail_tx_insert
                BEFORE INSERT ON transactions
                BEGIN
                    SELECT RAISE(ABORT, 'Fallo simulado de disco');
                END;
                """
            )
        finally:
            conn.close()

        with self.assertRaises(PersistenceError):
            self.service.withdraw(account.account_number, "200.00")

        # El saldo debe continuar en $500.00 y el historial con 1 solo movimiento
        loaded_account, history = self.service.get_account_summary(account.account_number)
        self.assertEqual(loaded_account.formatted_balance, "$500.00")
        self.assertEqual(len(history), 1)

    def test_06_tkinter_ui_end_to_end_and_restart(self) -> None:
        """Prueba integral de la interfaz Tkinter y persistencia tras recrear la ventana."""
        try:
            app = BankingApp(self.service)
        except tk.TclError as exc:
            self.skipTest(f"Tkinter no dispone de servidor gráfico en este entorno: {exc}")
            return

        try:
            app.withdraw()  # Oculta la ventana durante la prueba unitaria

            # 1. Abrir cuenta
            app._holder_name_var.set("Ana López")
            app._on_create_account()
            self.assertEqual(app._account_search_var.get(), "0001")
            self.assertEqual(app._holder_display_var.get(), "Titular: Ana López")
            self.assertEqual(app._balance_display_var.get(), "$0.00")

            # 2. Depositar $1,000.00 y retirar $350.00
            app._amount_var.set("1000.00")
            app._on_deposit()
            self.assertEqual(app._balance_display_var.get(), "$1,000.00")

            app._amount_var.set("350.00")
            app._on_withdraw()
            self.assertEqual(app._balance_display_var.get(), "$650.00")
            self.assertEqual(len(app._history_tree.get_children()), 2)

            # 3. Intentar retiro inválido ($700.00) e importe inválido
            app._amount_var.set("700.00")
            app._on_withdraw()
            self.assertEqual(app._balance_display_var.get(), "$650.00")
            self.assertIn("Saldo insuficiente", app._status_var.get())

            app._amount_var.set("12.345")
            app._on_deposit()
            self.assertEqual(app._balance_display_var.get(), "$650.00")
            self.assertEqual(len(app._history_tree.get_children()), 2)
        finally:
            app.destroy()

        # 4. Reiniciar aplicación con nueva instancia de ventana y servicio
        restarted_app = BankingApp(self._build_service(self.db_path))
        try:
            restarted_app.withdraw()
            self.assertEqual(restarted_app._holder_display_var.get(), "Titular: Ana López")
            self.assertEqual(restarted_app._balance_display_var.get(), "$650.00")
            self.assertEqual(len(restarted_app._history_tree.get_children()), 2)

            # 5. Retiro total de $650.00
            restarted_app._amount_var.set("650.00")
            restarted_app._on_withdraw()
            self.assertEqual(restarted_app._balance_display_var.get(), "$0.00")
            self.assertEqual(len(restarted_app._history_tree.get_children()), 3)
        finally:
            restarted_app.destroy()


if __name__ == "__main__":
    unittest.main(verbosity=2)
