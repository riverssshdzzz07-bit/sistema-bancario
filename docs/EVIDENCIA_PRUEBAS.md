# Evidencia de Pruebas del Sistema Bancario

Este documento registra la ejecución real de las pruebas mínimas obligatorias y pruebas complementarias sobre la aplicación **Sistema Bancario** (Python `3.14.6`, Tkinter y SQLite).

## Comando ejecutado

```bash
python -m unittest discover -s tests -v
```

Archivo de pruebas: [test_banking.py](../tests/test_banking.py)

---

## Tabla de resultados esperados y obtenidos

| ID | Caso de prueba | Datos / Acción ejecutada | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|
| **PM-01** | **Apertura de cuenta y validación de nombre completo** | Se prueban nombres inválidos (`""`, `"   "`, `"Ana"`, `"Ana 123"`, `"12345"`, `"A B"`). Luego se abren cuentas para `"  Ana   López  "` y `"Carlos Mendoza"`. | Rechazo con `ValidationError` en nombres inválidos. Las cuentas válidas obtienen número único (`0001`, `0002`), nombre normalizado y saldo inicial `$0.00`. | `ValidationError` lanzado para los 6 casos inválidos. Cuenta `0001` (`Ana López`) y `0002` (`Carlos Mendoza`) creadas con saldo `$0.00`. | **Aprobado** |
| **PM-02** | **Depósito de `$1,000.00` y retiro de `$350.00`** | Sobre la cuenta `0001`, se deposita `"1000.00"` y posteriormente se retira `"350.00"`. | El saldo pasa de `$0.00` a `$1,000.00` y luego a `$650.00`. El historial registra 2 movimientos con sus tipos, importes y saldos resultantes. | Saldo actualizado a `$1,000.00` tras depósito y `$650.00` tras retiro. Historial con 2 filas (`Depósito` `$1,000.00` / `$1,000.00` y `Retiro` `$350.00` / `$650.00`). | **Aprobado** |
| **PM-03** | **Rechazo de retiro por `$700.00`, importes inválidos y cuenta inexistente** | Con saldo `$650.00`, se intenta retirar `"700.00"`, depositar `""`, `"0"`, `"0.00"`, `"-100"`, `"10.123"`, `"abc"`, `"1,00.00"`, y operar/buscar cuenta `"9999"`. | `InsufficientFundsError` al retirar `$700.00`, `ValidationError` en importes inválidos y `AccountNotFoundError` en `"9999"`. Saldo e historial sin cambios. | Todas las operaciones fueron rechazadas con la excepción correspondiente. Al consultar `0001`, el saldo continuó en `$650.00` y el historial mantuvo 2 movimientos. | **Aprobado** |
| **PM-04** | **Persistencia tras reinicio de la aplicación** | Se cierra el servicio/ventana y se instancia nuevamente `DatabaseManager`, `SQLiteAccountRepository`, `BankingService` y `BankingApp` apuntando al mismo archivo SQLite. | Al reiniciar, la cuenta `0001` conserva titular `Ana López`, saldo `$650.00` y los 2 movimientos previos. | Al reconstruir servicio y `BankingApp`, `Titular: Ana López`, saldo `$650.00` y las 2 filas en `Treeview` aparecieron automáticamente desde SQLite. | **Aprobado** |
| **PM-05** | **Retiro exacto del saldo disponible (`$650.00`)** | Con saldo `$650.00` en cuenta `0001`, se retira `"650.00"` y se vuelve a reiniciar la instancia de lectura. | El retiro es aceptado, el saldo queda exactamente en `$0.00` y el historial suma 3 movimientos persistentes. | Saldo actualizado a `$0.00`, tercer movimiento con saldo posterior `$0.00` y persistencia verificada tras nuevo reinicio (3 movimientos, `$0.00`). | **Aprobado** |
| **PC-01** | **Atomicidad transaccional (Rollback ante fallo de SQLite)** | Se depositan `$500.00` en cuenta de `"Sofía Ramírez"` y se crea un trigger temporal `BEFORE INSERT ON transactions` que aborta la inserción al intentar retirar `"200.00"`. | Al fallar el `INSERT` del movimiento, `ROLLBACK` revierte también el `UPDATE` del saldo. | Se lanzó `PersistenceError` y la cuenta conservó `$500.00` con 1 solo movimiento en historial. | **Aprobado** |
| **PC-02** | **Flujo completo sobre la interfaz gráfica Tkinter** | Interacción directa con los campos, comandos y tabla `Treeview` de `BankingApp` ejecutando apertura, depósito, retiro, rechazos y reinicio de ventana. | La UI actualiza etiquetas, tabla y mensajes de estado en coherencia con las reglas de negocio. | Todas las aserciones de interfaz (`$0.00` -> `$1,000.00` -> `$650.00` -> rechazo `$700.00` -> reinicio -> `$0.00`) aprobaron correctamente. | **Aprobado** |

---

## Salida observada de ejecución (`unittest`)

```text
test_01_open_account_and_name_validation (test_banking.BankingSystemTestCase.test_01_open_account_and_name_validation)
Prueba mínima 1: apertura con nombre completo y saldo inicial $0.00. ... ok
test_02_deposit_and_withdraw_flow (test_banking.BankingSystemTestCase.test_02_deposit_and_withdraw_flow)
Prueba mínima 2: depósito $1,000.00 y retiro $350.00 => saldo $650.00. ... ok
test_03_rejected_operations_preserve_balance_and_history (test_banking.BankingSystemTestCase.test_03_rejected_operations_preserve_balance_and_history)
Prueba mínima 3: retiro excesivo e importes inválidos no alteran saldo ni historial. ... ok
test_04_persistence_across_restart_and_full_withdrawal_to_zero (test_banking.BankingSystemTestCase.test_04_persistence_across_restart_and_full_withdrawal_to_zero)
Pruebas mínimas 4 y 5: reinicio con persistencia y retiro total a $0.00. ... ok
test_05_atomic_transaction_rollback_on_db_failure (test_banking.BankingSystemTestCase.test_05_atomic_transaction_rollback_on_db_failure)
Verifica que un fallo al insertar movimiento revierte también la actualización de saldo. ... ok
test_06_tkinter_ui_end_to_end_and_restart (test_banking.BankingSystemTestCase.test_06_tkinter_ui_end_to_end_and_restart)
Prueba integral de la interfaz Tkinter y persistencia tras recrear la ventana. ... ok

----------------------------------------------------------------------
Ran 6 tests in 1.450s

OK
```

---

## Evidencia visual de la aplicación en ejecución

Captura obtenida ejecutando `BankingApp` con los datos ficticios de demostración (`Ana López`, cuenta `0001`, depósito `$1,000.00`, retiro `$350.00`, saldo `$650.00`) y la paleta Navy Blue (`#202A44`):

![Interfaz Sistema Bancario Navy Blue #202A44](evidencia_ui_navy.png)
