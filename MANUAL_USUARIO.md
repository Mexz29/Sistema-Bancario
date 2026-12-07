# Manual de usuario · Sistema bancario

## Pantalla principal

| Zona | Para qué sirve |
|---|---|
| **Abrir cuenta** | Registrar a un cliente nuevo |
| **Consultar cuenta** | Buscar una cuenta por su número y ver el titular |
| **Saldo disponible / Importe** | Ver el saldo y capturar depósitos o retiros |
| **Historial de movimientos** | Lista de operaciones de la cuenta seleccionada |
| **Barra inferior** | Confirmaciones (verde) y errores (rojo) |

## Abrir una cuenta
1. Escribe el nombre completo (nombre y apellido) en **Nombre del titular**.
2. Pulsa **Crear cuenta** (o Enter).
3. La app asigna un número (por ejemplo `0001`), lo selecciona y muestra saldo $0.00.

## Buscar una cuenta
1. Escribe el número en **Número de cuenta** y pulsa **Buscar** (o Enter).
2. Se muestran titular, saldo e historial.

## Depositar o retirar
1. Selecciona una cuenta (los botones están desactivados hasta entonces).
2. Escribe el **Importe (MXN)**: número positivo con hasta dos decimales (`250`, `99.50`; también `$1,200.00`).
3. Pulsa **Depositar** o **Retirar**.
4. El saldo y el historial se actualizan al instante. Un retiro igual al saldo lo deja en $0.00.

## Mensajes y qué hacer

| Mensaje | Causa | Solución |
|---|---|---|
| Escribe el nombre del titular. | Campo vacío | Captura el nombre |
| Escribe el nombre completo (nombre y apellido). | Una sola palabra | Agrega el apellido |
| El nombre solo puede contener letras y espacios. | Números o símbolos | Corrige el nombre |
| Importe inválido: usa un número positivo con hasta dos decimales. | Texto, negativo o más de 2 decimales | Corrige el importe |
| El importe debe ser mayor a $0.00. | Importe en cero | Captura un valor mayor |
| Saldo insuficiente: disponible $X. | Retiro mayor al saldo | Retira $X o menos |
| La cuenta N no existe. | Número no registrado | Verifica el número |

## Tus datos
Cuentas y movimientos se guardan en el archivo `banco.db`. Al cerrar y volver a abrir la aplicación, todo sigue disponible. Para empezar de cero, cierra la app y borra `banco.db`.
