# Arquitectura Orientada a Objetos y Colaboración de Clases

El sistema sigue una arquitectura en tres capas desacopladas (**Presentación**, **Reglas de Negocio** y **Acceso a Datos**), apoyada por **Modelos de Dominio** y **Excepciones tipadas**.

## Diagrama de colaboración

```text
+-------------------------------------------------------------------+
| Capa de Presentación (src/ui.py)                                  |
|  - BankingApp(tk.Tk): captura eventos, muestra saldos e historial |
|  - ThemePalette: tokens de color Navy Blue (#202A44)              |
+---------------------------------+---------------------------------+
                                  | invoca métodos públicos
                                  v
+-------------------------------------------------------------------+
| Capa de Reglas Bancarias (src/service.py)                         |
|  - BankingService: valida titular, parsea importes (Decimal),     |
|    orquesta apertura, consulta, depósito y retiro                 |
+---------------------------------+---------------------------------+
                                  | usa contrato AccountRepository
                                  v
+-------------------------------------------------------------------+
| Capa de Acceso a Datos (src/repository.py + src/database.py)      |
|  - SQLiteAccountRepository: consultas parametrizadas (?) y        |
|    transacciones atómicas (BEGIN IMMEDIATE / COMMIT / ROLLBACK)   |
|  - DatabaseManager: conexiones SQLite, PRAGMA foreign_keys y DDL  |
+---------------------------------+---------------------------------+
                                  | retorna entidades / lanza errores
                                  v
+-------------------------------------------------------------------+
| Modelos y Excepciones (src/models.py + src/exceptions.py)         |
|  - Account, Transaction, OperationType                            |
|  - BankingError -> ValidationError, AccountNotFoundError,         |
|                    InsufficientFundsError, PersistenceError       |
+-------------------------------------------------------------------+
```

## Responsabilidad de cada clase

1. **`ThemePalette` (`src/ui.py`)**: centraliza los colores de la interfaz oscura basada en Navy Blue `#202A44` (fondo base `#202A44`, tarjetas `#273454`, campos `#182035`, botones primarios `#2E63B8`, acentos de estado).
2. **`BankingApp(tk.Tk)` (`src/ui.py`)**: construye el formulario de apertura, el buscador/desplegable de cuentas, el panel de saldo e importe y la tabla `ttk.Treeview`. **No contiene SQL ni lógica financiera**; únicamente delega en `BankingService` y captura excepciones `BankingError` para mostrar mensajes claros en la barra de estado.
3. **`BankingService` (`src/service.py`)**: encapsula las reglas bancarias:
   - `validate_holder_name`: verifica que el nombre esté completo (nombre y al menos un apellido) y libre de dígitos o símbolos inválidos.
   - `parse_amount_to_cents`: valida montos positivos con hasta dos decimales mediante expresiones regulares y `Decimal`, evitando errores de punto flotante.
   - `open_account`, `get_account_summary`, `list_accounts`, `deposit`, `withdraw`: coordinan la operación con el repositorio.
4. **`AccountRepository` y `SQLiteAccountRepository` (`src/repository.py`)**:
   - Define el protocolo de persistencia (`AccountRepository`) para desacoplar el servicio de SQLite.
   - Usa exclusivamente consultas parametrizadas (`?`).
   - `apply_movement`: inicia una transacción explícita (`BEGIN IMMEDIATE`), valida existencia de la cuenta y saldo suficiente dentro de la transacción, actualiza `accounts.balance_cents`, inserta el registro en `transactions` y ejecuta `COMMIT` (o `ROLLBACK` ante error).
5. **`DatabaseManager` (`src/database.py`)**: abre conexiones con `PRAGMA foreign_keys = ON`, `isolation_level=None` y ejecuta `SCHEMA_SQL` en `initialize_database()`.
6. **`Account`, `Transaction` y `OperationType` (`src/models.py`)**: dataclasses inmutables (`frozen=True`) que representan el estado de una cuenta y cada movimiento con propiedades de formato (`formatted_balance`, `formatted_amount`, `formatted_balance_after`, `formatted_date`).
7. **Jerarquía `BankingError` (`src/exceptions.py`)**: distingue errores de validación (`ValidationError`), cuenta inexistente (`AccountNotFoundError`), fondos insuficientes (`InsufficientFundsError`) y fallos de base de datos (`PersistenceError`).

## Flujo de una operación (ejemplo: retiro de `$350.00`)

1. El usuario escribe `350.00` y presiona **Retirar** en `BankingApp`.
2. `BankingApp._on_withdraw()` llama a `BankingService.withdraw("0001", "350.00")`.
3. `BankingService` valida `"0001"` y convierte `"350.00"` a `35000` centavos exactos.
4. `SQLiteAccountRepository.apply_movement()` ejecuta `BEGIN IMMEDIATE`, lee el saldo actual (`100000` centavos), confirma que `35000 <= 100000`, actualiza `accounts` a `65000` centavos e inserta el movimiento en `transactions`, cerrando con `COMMIT`.
5. `BankingApp` recibe `(updated_account, transaction)` y actualiza `$650.00`, la tabla de movimientos y el mensaje verde en la barra inferior.
