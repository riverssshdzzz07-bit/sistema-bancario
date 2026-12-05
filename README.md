# Sistema Bancario de Escritorio (Tkinter + SQLite)

Aplicación de escritorio orientada a objetos desarrollada en **Python**, **Tkinter** y **SQLite** para gestionar apertura de cuentas, consulta de saldo, depósitos, retiros e historial persistente de movimientos, con interfaz oscura basada en **Navy Blue (`#202A44`)**.

## Características principales

- **Apertura de cuenta**: valida que el nombre del titular esté completo (nombre y al menos un apellido), genera un número de cuenta único secuencial (`0001`, `0002`, ...) e inicializa el saldo en `$0.00`.
- **Consulta y selección de cuentas**: búsqueda directa por número de cuenta o selección rápida desde el desplegable de cuentas registradas.
- **Depósitos y retiros**: acepta importes positivos con hasta dos decimales usando aritmética exacta (`Decimal` y centavos enteros en SQLite). Permite retirar el saldo total disponible hasta dejar la cuenta en `$0.00`.
- **Persistencia transaccional en SQLite**: actualiza el saldo en `accounts` e inserta el registro en `transactions` dentro de una **misma transacción atómica** (`BEGIN IMMEDIATE` / `COMMIT` / `ROLLBACK`). Las operaciones rechazadas dejan intactos el saldo y el historial.
- **Arquitectura en capas (POO)**: separación estricta entre interfaz gráfica (`src/ui.py`), reglas de negocio (`src/service.py`), acceso a datos (`src/repository.py`, `src/database.py`) y modelos/excepciones (`src/models.py`, `src/exceptions.py`).

## Estructura del proyecto

```text
sistema-bancario-tkinter/
├── Sistema_Bancario.py          # Punto de entrada de la aplicación gráfica
├── init_db.py                   # Script de inicialización y carga opcional de datos ficticios
├── .gitignore
├── README.md
├── data/                        # Ubicación predeterminada de banking.db
├── src/
│   ├── __init__.py
│   ├── exceptions.py            # Jerarquía de excepciones de dominio y persistencia
│   ├── models.py                # Modelos Account, Transaction y OperationType
│   ├── database.py              # DatabaseManager y definición del esquema SQLite
│   ├── repository.py            # SQLiteAccountRepository con consultas parametrizadas
│   ├── service.py               # BankingService con reglas bancarias y validaciones
│   └── ui.py                    # BankingApp (Tkinter) con paleta Navy Blue #202A44
├── tests/
│   ├── __init__.py
│   └── test_banking.py          # Suite de pruebas automatizadas (mínimas, atomicidad y UI)
└── docs/
    ├── GUIA_INSTALACION.md      # Guía de instalación y ejecución desde cero
    ├── MANUAL_DE_USUARIO.md     # Manual operativo para el usuario final
    ├── ARQUITECTURA_CLASES.md   # Explicación de clases y colaboración entre capas
    ├── EVIDENCIA_PRUEBAS.md     # Resultados esperados y obtenidos de las pruebas mínimas
    └── evidencia_ui_navy.png    # Captura de pantalla de la interfaz en ejecución
```

## Inicio rápido

1. **Inicializar la base de datos** (opcional, `Sistema_Bancario.py` también la inicializa automáticamente si no existe):

   ```bash
   python init_db.py
   ```

   Para cargar clientes y movimientos ficticios de demostración (`Ana López` y `Carlos Mendoza`):

   ```bash
   python init_db.py --seed
   ```

2. **Ejecutar la aplicación**:

   ```bash
   python Sistema_Bancario.py
   ```

3. **Ejecutar las pruebas automatizadas**:

   ```bash
   python -m unittest discover -s tests -v
   ```

## Documentación incluida

- [Guía de instalación y ejecución desde cero](docs/GUIA_INSTALACION.md)
- [Manual de usuario](docs/MANUAL_DE_USUARIO.md)
- [Arquitectura orientada a objetos y colaboración de clases](docs/ARQUITECTURA_CLASES.md)
- [Evidencia de pruebas](docs/EVIDENCIA_PRUEBAS.md)
