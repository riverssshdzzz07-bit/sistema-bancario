"""Capa de reglas de negocio bancarias y validación de operaciones."""

import re
from datetime import datetime
from decimal import Decimal, InvalidOperation

from src.exceptions import AccountNotFoundError, ValidationError
from src.models import Account, OperationType, Transaction
from src.repository import AccountRepository


# Patrón para nombres propios en español/Unicode (letras, espacios, guiones, apóstrofes y punto para iniciales)
_WORD_PATTERN = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ'’-]+\.?$")

# Patrón estricto para importes positivos: con o sin separadores de miles, hasta 2 decimales
_PLAIN_AMOUNT_PATTERN = re.compile(r"^\d+(?:\.\d+)?$")
_GROUPED_AMOUNT_PATTERN = re.compile(r"^\d{1,3}(?:,\d{3})+(?:\.\d+)?$")


class BankingService:
    """Orquesta las reglas bancarias de apertura, consulta, depósito y retiro."""

    MAX_HOLDER_NAME_LENGTH = 100
    MAX_AMOUNT_CENTS = 1_000_000_000_00  # Límite operativo seguro: $1,000,000,000.00

    def __init__(self, repository: AccountRepository) -> None:
        """Inicializa el servicio con una implementación de AccountRepository."""
        self._repository = repository

    @staticmethod
    def _now_iso() -> str:
        """Retorna la fecha y hora local actual en formato ISO-8601 con precisión de segundos."""
        return datetime.now().replace(microsecond=0).isoformat()

    @classmethod
    def validate_holder_name(cls, raw_name: str) -> str:
        """Valida que el nombre del titular esté completo y bien formado."""
        normalized = " ".join(raw_name.strip().split())
        if not normalized:
            raise ValidationError("Ingresa el nombre completo del titular.")

        if len(normalized) > cls.MAX_HOLDER_NAME_LENGTH:
            raise ValidationError(
                f"El nombre del titular no puede exceder {cls.MAX_HOLDER_NAME_LENGTH} caracteres."
            )

        words = normalized.split(" ")
        if len(words) < 2:
            raise ValidationError(
                "Ingresa el nombre completo del titular (nombre y al menos un apellido)."
            )

        alpha_count = 0
        for word in words:
            if not _WORD_PATTERN.match(word):
                raise ValidationError(
                    "El nombre del titular solo debe contener letras, espacios, guiones o apóstrofes."
                )
            letters_in_word = sum(1 for ch in word if ch.isalpha())
            if letters_in_word == 0:
                raise ValidationError(
                    "Cada parte del nombre debe incluir al menos una letra."
                )
            alpha_count += letters_in_word

        if alpha_count < 3:
            raise ValidationError("El nombre del titular es demasiado corto.")

        return normalized

    @staticmethod
    def normalize_account_number(raw_account_number: str) -> str:
        """Limpia y valida el formato básico del número de cuenta ingresado."""
        cleaned = raw_account_number.strip()
        if not cleaned:
            raise ValidationError("Ingresa o selecciona un número de cuenta.")
        if " - " in cleaned:
            cleaned = cleaned.split(" - ", 1)[0].strip()
        if not cleaned:
            raise ValidationError("Ingresa o selecciona un número de cuenta.")
        return cleaned

    @classmethod
    def parse_amount_to_cents(cls, raw_amount: str) -> int:
        """Valida un importe monetario positivo (máximo 2 decimales) y lo convierte a centavos."""
        text = raw_amount.strip()
        if text.startswith("$"):
            text = text[1:].strip()

        if not text:
            raise ValidationError("Ingresa un importe válido mayor a $0.00.")

        if text.startswith("-"):
            raise ValidationError("El importe debe ser un monto positivo mayor a $0.00.")

        if not (_PLAIN_AMOUNT_PATTERN.match(text) or _GROUPED_AMOUNT_PATTERN.match(text)):
            raise ValidationError(
                "Importe inválido. Usa un número positivo con hasta dos decimales (ej. 1000.00)."
            )

        numeric_text = text.replace(",", "")
        if "." in numeric_text:
            decimal_part = numeric_text.split(".", 1)[1]
            if len(decimal_part) > 2:
                raise ValidationError("El importe solo puede tener hasta dos decimales.")

        try:
            amount_decimal = Decimal(numeric_text)
        except InvalidOperation as exc:
            raise ValidationError("No se pudo interpretar el importe ingresado.") from exc

        cents = int((amount_decimal * 100).to_integral_value())
        if cents <= 0:
            raise ValidationError("El importe debe ser mayor a $0.00.")

        if cents > cls.MAX_AMOUNT_CENTS:
            raise ValidationError("El importe excede el límite operativo permitido.")

        return cents

    def open_account(self, holder_name: str) -> Account:
        """Abre una nueva cuenta con saldo inicial de $0.00 y número único."""
        clean_name = self.validate_holder_name(holder_name)
        return self._repository.create_account(
            holder_name=clean_name,
            created_at=self._now_iso(),
        )

    def get_account_summary(self, account_number: str) -> tuple[Account, list[Transaction]]:
        """Obtiene los datos actuales de una cuenta y su historial de movimientos."""
        clean_number = self.normalize_account_number(account_number)
        account = self._repository.get_account(clean_number)
        if account is None:
            raise AccountNotFoundError(
                f"No existe una cuenta registrada con el número '{clean_number}'."
            )
        transactions = self._repository.get_transactions(clean_number)
        return account, transactions

    def list_accounts(self) -> list[Account]:
        """Lista todas las cuentas existentes para selección rápida en la interfaz."""
        return self._repository.list_accounts()

    def deposit(self, account_number: str, raw_amount: str) -> tuple[Account, Transaction]:
        """Valida y registra un depósito en la cuenta indicada."""
        clean_number = self.normalize_account_number(account_number)
        amount_cents = self.parse_amount_to_cents(raw_amount)
        return self._repository.apply_movement(
            account_number=clean_number,
            operation_type=OperationType.DEPOSIT,
            amount_cents=amount_cents,
            created_at=self._now_iso(),
        )

    def withdraw(self, account_number: str, raw_amount: str) -> tuple[Account, Transaction]:
        """Valida y registra un retiro verificando saldo suficiente."""
        clean_number = self.normalize_account_number(account_number)
        amount_cents = self.parse_amount_to_cents(raw_amount)
        return self._repository.apply_movement(
            account_number=clean_number,
            operation_type=OperationType.WITHDRAWAL,
            amount_cents=amount_cents,
            created_at=self._now_iso(),
        )
