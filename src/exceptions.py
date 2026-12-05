"""Excepciones de dominio y persistencia del sistema bancario."""


class BankingError(Exception):
    """Excepción base para errores controlados del sistema bancario."""


class ValidationError(BankingError):
    """Error lanzado cuando los datos ingresados no cumplen las reglas de validación."""


class AccountNotFoundError(BankingError):
    """Error lanzado cuando no se encuentra la cuenta solicitada."""


class InsufficientFundsError(BankingError):
    """Error lanzado cuando el retiro excede el saldo disponible de la cuenta."""


class PersistenceError(BankingError):
    """Error lanzado ante fallos inesperados al leer o escribir en la base de datos."""
