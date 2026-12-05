# Manual de Usuario — Sistema Bancario

Bienvenido al **Sistema Bancario**, una aplicación de escritorio diseñada para gestionar apertura de cuentas, depósitos, retiros, consulta de saldo e historial de movimientos.

---

## Vista general de la pantalla

Al abrir la aplicación (`python Sistema_Bancario.py`), la ventana **Operaciones bancarias** se divide en cuatro áreas principales:

1. **Abrir cuenta** (panel superior izquierdo).
2. **Consultar cuenta** (panel superior derecho).
3. **Saldo disponible y operaciones** (panel central).
4. **Historial de movimientos** (tabla inferior) y **barra de estado** al pie de la ventana.

---

## 1. Abrir una cuenta nueva

1. Ubica la tarjeta **Abrir cuenta**.
2. En el campo **Nombre del titular**, escribe el nombre completo del cliente (nombre y al menos un apellido, por ejemplo: `Ana López`).
3. Haz clic en **Crear cuenta** (o presiona `Enter`).
4. El sistema:
   - Genera automáticamente un número de cuenta único (por ejemplo, `0001`).
   - Inicializa el saldo en **`$0.00`**.
   - Selecciona la cuenta recién creada en pantalla y muestra la confirmación en la barra inferior en color verde.

> **Validaciones:** si el campo está vacío, contiene solo una palabra (ej. `Ana`) o incluye números/símbolos inválidos, la cuenta no se crea y se muestra un mensaje explicativo en rojo.

---

## 2. Consultar o seleccionar una cuenta existente

1. Ubica la tarjeta **Consultar cuenta**.
2. Puedes operar de dos maneras:
   - **Por búsqueda directa:** escribe el número de cuenta (ej. `0001`) en **Número de cuenta** y haz clic en **Buscar** (o presiona `Enter`).
   - **Por selección:** haz clic en la flecha desplegable del campo **Número de cuenta** y elige cualquiera de las cuentas guardadas (`0001 - Ana López`).
3. Al cargarse la cuenta, verás:
   - El nombre en **Titular: ...**.
   - El saldo actual en **Saldo disponible**.
   - Todos los movimientos previos en **Historial de movimientos**.

> Si ingresas un número que no existe (ej. `9999`), el sistema mostrará un mensaje de error claro indicando que la cuenta no existe.

---

## 3. Realizar un depósito

1. Asegúrate de tener una cuenta cargada en pantalla (o escrita en **Número de cuenta**).
2. En el campo **Importe (MXN)**, escribe un monto positivo con hasta dos decimales (ej. `1000.00`, `1,000.00` o `250.5`).
3. Haz clic en **Depositar**.
4. El **Saldo disponible** se actualizará al instante, aparecerá la nueva fila en el **Historial de movimientos** con fecha, hora, tipo `Depósito`, importe y saldo resultante, y verás el mensaje verde:
   `Última operación: depósito registrado correctamente.`

---

## 4. Realizar un retiro

1. Con la cuenta cargada, ingresa el monto a retirar en **Importe (MXN)** (ej. `350.00`).
2. Haz clic en **Retirar**.
3. Si el importe es menor o igual al saldo disponible:
   - Se descuenta del saldo y se registra el movimiento `Retiro` en el historial.
   - Si retiras exactamente el saldo disponible (por ejemplo `$650.00` cuando hay `$650.00`), el saldo quedará en **`$0.00`**.
4. Si intentas retirar más dinero del disponible (ej. `$700.00` teniendo `$650.00`), la operación es rechazada con un mensaje de **Saldo insuficiente** y tanto el saldo como el historial permanecen intactos.

---

## 5. Persistencia de datos

Cada cuenta y movimiento se guarda inmediatamente en la base de datos SQLite (`data/banking.db`). Si cierras la aplicación y la vuelves a abrir, todas las cuentas, sus saldos y su historial seguirán disponibles exactamente como quedaron.
