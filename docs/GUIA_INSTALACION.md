# Guía de Instalación y Ejecución desde Cero

Esta guía explica cómo preparar el entorno, inicializar la base de datos SQLite y ejecutar la aplicación desde cero sin dependencias externas de terceros.

---

## 1. Requisitos previos

- **Python 3.10 o superior** (verificado en **Python 3.14.6**).
- **Tkinter** y **SQLite3** (incluidos en la biblioteca estándar de Python en Windows y macOS).

> **Nota para distribuciones Linux (Ubuntu/Debian):** si Tkinter no viene preinstalado con Python, instálalo con:
> ```bash
> sudo apt update && sudo apt install python3-tk
> ```

---

## 2. Obtención del proyecto

Clona el repositorio o descarga los archivos y ubícate en la carpeta raíz del proyecto:

```bash
git clone <URL_DEL_REPOSITORIO>
cd sistema-bancario-tkinter
```

Verifica que Python esté disponible:

```bash
python --version
```

Y comprueba que `tkinter` y `sqlite3` funcionan correctamente:

```bash
python -c "import tkinter, sqlite3; print('Dependencias estándar listas')"
```

*(No es necesario instalar paquetes vía `pip`, ya que el sistema utiliza únicamente la biblioteca estándar de Python).*

---

## 3. Inicialización de la base de datos SQLite

El archivo de base de datos se almacena por defecto en `data/banking.db`.

### Opción A: Base de datos limpia (recomendada para ejecutar las pruebas mínimas)

```bash
python init_db.py
```

Esto crea las tablas `accounts` y `transactions` junto con el índice `idx_transactions_account_id` y la restricción de integridad referencial (`FOREIGN KEY`).

### Opción B: Base de datos con datos ficticios de demostración

```bash
python init_db.py --reset --seed
```

Este comando reinicia la base de datos e inserta dos cuentas de ejemplo:
- Cuenta `0001` — **Ana López** (depósito `$1,000.00`, retiro `$350.00`, saldo final `$650.00`).
- Cuenta `0002` — **Carlos Mendoza** (depósito `$2,500.00`, saldo final `$2,500.00`).

---

## 4. Ejecución de la aplicación de escritorio

Desde la raíz del proyecto, ejecuta:

```bash
python Sistema_Bancario.py
```

También puedes especificar una ruta personalizada para la base de datos mediante `--db`:

```bash
python Sistema_Bancario.py --db data/mi_banco.db
```

---

## 5. Ejecución de la suite de pruebas automatizadas

Para validar todas las reglas bancarias, la persistencia tras reinicio, el `ROLLBACK` transaccional y la interfaz Tkinter:

```bash
python -m unittest discover -s tests -v
```

Deberás observar los 6 casos de prueba aprobados (`OK`).
