# Guion de presentación (≈ 8–10 min)

## 1. Introducción (1 min)
"Es una aplicación de escritorio para abrir cuentas, depositar y retirar, con Tkinter y SQLite. Separé la interfaz, las reglas bancarias y el acceso a datos en tres capas."

## 2. Demostración (4 min)
Ejecuta `python src/sistema_bancario.py` (sin `--demo`, para empezar vacío).
1. Crear cuenta "Ana López" → número 0001, saldo $0.00.
2. Probar nombre vacío o "Ana" → mensaje de error.
3. Depositar 1000 → $1,000.00, aparece en el historial.
4. Retirar 350 → $650.00.
5. Retirar 5000 → "Saldo insuficiente"; el saldo y el historial no cambian.
6. Depositar "abc" y "1.234" → importe inválido.
7. Buscar cuenta 9999 → "La cuenta 9999 no existe."
8. Retirar 650 → saldo exactamente $0.00.
9. Cerrar la app, volver a abrirla y buscar 0001 → saldo e historial siguen.

## 3. Cómo colaboran las clases (3 min)
Sigue un depósito:
1. `AplicacionBancaria` lee el texto del importe y llama a `ServicioBancario.depositar()`. No tiene SQL ni reglas.
2. `ServicioBancario` valida cuenta e importe (`convertir_importe` lo pasa a centavos) y abre la transacción.
3. `RepositorioBancario` ejecuta el UPDATE del saldo y el INSERT del movimiento con SQL parametrizado.
4. Si todo sale bien, `COMMIT`; si cualquier cosa falla, `ROLLBACK`, y el servicio lanza un error propio (`SaldoInsuficiente`, etc.).
5. La interfaz captura `ErrorBancario` y muestra el mensaje; nunca ve excepciones de SQLite.

Ventaja de la separación: las reglas se prueban sin abrir ventanas (19 pruebas automáticas) y se podría cambiar SQLite o Tkinter sin tocar las demás capas.

## 4. Decisiones y pruebas (1–2 min)
Centavos enteros, una transacción por operación, restricciones CHECK, consultas parametrizadas. Muestra `docs/EVIDENCIA_PRUEBAS.md`.

## Preguntas que pueden hacerte
- **¿Por qué no `float`?** 0.1 + 0.2 ≠ 0.3; con centavos enteros el saldo es exacto.
- **¿Qué pasa si falla a mitad de una operación?** La transacción se revierte: el saldo no cambia (hay una prueba que lo simula).
- **¿Cómo evitas inyección SQL?** Todas las consultas usan `?` como parámetro (hay una prueba).
- **¿Dónde está cada regla?** Validaciones y saldo insuficiente en `ServicioBancario`; restricciones de integridad en `schema.sql`.
