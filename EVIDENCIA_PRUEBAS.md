# Evidencia de pruebas

- Fecha de ejecución: 2026-12-07 07:07 UTC
- Intérprete: Python 3.12.3
- Comando: `python -m unittest discover -s tests -v`
- Resultado: **19 pruebas, 0 fallas**

```text
test_buscar_cuenta_existente_e_inexistente (test_sistema_bancario.TestAperturaDeCuenta.test_buscar_cuenta_existente_e_inexistente) ... ok
test_crea_cuenta_con_saldo_cero (test_sistema_bancario.TestAperturaDeCuenta.test_crea_cuenta_con_saldo_cero) ... ok
test_nombre_incompleto_o_con_numeros_se_rechaza (test_sistema_bancario.TestAperturaDeCuenta.test_nombre_incompleto_o_con_numeros_se_rechaza) ... ok
test_nombre_vacio_se_rechaza (test_sistema_bancario.TestAperturaDeCuenta.test_nombre_vacio_se_rechaza) ... ok
test_numeros_de_cuenta_unicos_y_consecutivos (test_sistema_bancario.TestAperturaDeCuenta.test_numeros_de_cuenta_unicos_y_consecutivos) ... ok
test_demo_replica_el_ejemplo_del_enunciado (test_sistema_bancario.TestDatosDemo.test_demo_replica_el_ejemplo_del_enunciado) ... ok
test_acepta_dos_decimales_y_formato_con_signo_y_comas (test_sistema_bancario.TestDepositosYRetiros.test_acepta_dos_decimales_y_formato_con_signo_y_comas) ... ok
test_cuenta_inexistente_en_operaciones (test_sistema_bancario.TestDepositosYRetiros.test_cuenta_inexistente_en_operaciones) ... ok
test_deposito_actualiza_saldo (test_sistema_bancario.TestDepositosYRetiros.test_deposito_actualiza_saldo) ... ok
test_importes_invalidos (test_sistema_bancario.TestDepositosYRetiros.test_importes_invalidos) ... ok
test_retiro_por_todo_el_saldo_deja_cero (test_sistema_bancario.TestDepositosYRetiros.test_retiro_por_todo_el_saldo_deja_cero) ... ok
test_retiro_valido (test_sistema_bancario.TestDepositosYRetiros.test_retiro_valido) ... ok
test_saldo_insuficiente (test_sistema_bancario.TestDepositosYRetiros.test_saldo_insuficiente) ... ok
test_consulta_parametrizada_resiste_inyeccion_sql (test_sistema_bancario.TestPersistenciaYAtomicidad.test_consulta_parametrizada_resiste_inyeccion_sql) ... ok
test_datos_sobreviven_al_reiniciar (test_sistema_bancario.TestPersistenciaYAtomicidad.test_datos_sobreviven_al_reiniciar) ... ok
test_el_siguiente_numero_continua_tras_reiniciar (test_sistema_bancario.TestPersistenciaYAtomicidad.test_el_siguiente_numero_continua_tras_reiniciar) ... ok
test_falla_a_mitad_de_transaccion_revierte_el_saldo (test_sistema_bancario.TestPersistenciaYAtomicidad.test_falla_a_mitad_de_transaccion_revierte_el_saldo) ... ok
test_historial_registra_tipo_importe_saldo_y_fecha (test_sistema_bancario.TestPersistenciaYAtomicidad.test_historial_registra_tipo_importe_saldo_y_fecha) ... ok
test_operacion_rechazada_deja_saldo_e_historial_intactos (test_sistema_bancario.TestPersistenciaYAtomicidad.test_operacion_rechazada_deja_saldo_e_historial_intactos) ... ok

----------------------------------------------------------------------
Ran 19 tests in 0.079s

OK
```

## Qué demuestra cada grupo de pruebas

| Requisito | Pruebas que lo verifican |
|---|---|
| 1. Apertura de cuenta | Saldo inicial $0.00, número único y consecutivo, nombre vacío/incompleto rechazado, búsqueda por número |
| 2. Depósitos y retiros | Saldo actualizado, hasta 2 decimales, importes inválidos (0, negativos, 3 decimales, texto, notación científica), saldo insuficiente, cuenta inexistente, retiro total deja $0.00 |
| 3. Persistencia | Movimiento con cuenta, tipo, importe y fecha; datos intactos tras reiniciar; operación rechazada no altera saldo ni historial; fallo a mitad de la transacción revierte el saldo |
| 4. Calidad | Consultas parametrizadas (intento de inyección SQL rechazado), errores propios con mensajes claros |

## Pruebas manuales de la interfaz (completar durante la presentación)

Las pruebas automáticas cubren la lógica y la base de datos. La ventana de Tkinter se verifica a mano; agrega aquí tus capturas:

| # | Escenario | Resultado esperado | Captura |
|---|---|---|---|
| 1 | Crear cuenta "Ana López" | Mensaje de cuenta creada, saldo $0.00 | |
| 2 | Depositar 1000 | Saldo $1,000.00 y fila en el historial | |
| 3 | Retirar 350 | Saldo $650.00 y segunda fila | |
| 4 | Retirar 5000 | Mensaje "Saldo insuficiente", sin cambios | |
| 5 | Depositar "abc" | Mensaje de importe inválido, sin cambios | |
| 6 | Buscar cuenta 9999 | Mensaje "La cuenta 9999 no existe." | |
| 7 | Cerrar y reabrir la app, buscar 0001 | Saldo e historial siguen ahí | |
