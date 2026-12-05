"""Modelos de dominio del sistema bancario."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import Enum


class OperationType(str, Enum):
    """Tipos de movimiento bancario soportados."""

    DEPOSIT = "Depósito"
    WITHDRAWAL = "Retiro"


def cents_to_decimal(cents: int) -> Decimal:
    """Convierte centavos enteros a un objeto Decimal con dos decimales."""
    return (Decimal(cents) / Decimal(100)).quantize(Decimal("0.01"))


def format_currency(cents: int) -> str:
    """Formatea un importe en centavos como moneda MXN (ej. $1,000.00)."""
    amount = cents_to_decimal(cents)
    return f"${amount:,.2f}"


def format_timestamp(iso_timestamp: str) -> str:
    """Convierte una marca temporal ISO a formato dd/mm/yyyy HH:MM."""
    try:
        dt = datetime.fromisoformat(iso_timestamp)
        return dt.strftime("%d/%m/%Y %H:%M")
    except ValueError:
        return iso_timestamp


@dataclass(frozen=True, slots=True)
class Account:
    """Representa una cuenta bancaria registrada en el sistema."""

    account_number: str
    holder_name: str
    balance_cents: int
    created_at: str

    @property
    def balance(self) -> Decimal:
        """Retorna el saldo disponible como Decimal exacto."""
        return cents_to_decimal(self.balance_cents)

    @property
    def formatted_balance(self) -> str:
        """Retorna el saldo disponible formateado como moneda."""
        return format_currency(self.balance_cents)


@dataclass(frozen=True, slots=True)
class Transaction:
    """Representa un movimiento histórico (depósito o retiro) de una cuenta."""

    transaction_id: int
    account_number: str
    operation_type: OperationType
    amount_cents: int
    balance_after_cents: int
    created_at: str

    @property
    def amount(self) -> Decimal:
        """Retorna el importe de la operación como Decimal exacto."""
        return cents_to_decimal(self.amount_cents)

    @property
    def formatted_amount(self) -> str:
        """Retorna el importe formateado como moneda."""
        return format_currency(self.amount_cents)

    @property
    def formatted_balance_after(self) -> str:
        """Retorna el saldo posterior formateado como moneda."""
        return format_currency(self.balance_after_cents)

    @property
    def formatted_date(self) -> str:
        """Retorna la fecha y hora formateada como dd/mm/yyyy HH:MM."""
        return format_timestamp(self.created_at)
