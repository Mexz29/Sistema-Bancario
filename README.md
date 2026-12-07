# Sistema bancario de escritorio (Python · Tkinter · SQLite)

Examen práctico final. Permite abrir cuentas, depositar, retirar y consultar el historial desde una interfaz gráfica, con persistencia en SQLite. Todos los datos son ficticios.

## Contenido del repositorio
```
src/sistema_bancario.py      Código fuente (3 capas, documentado)
database/schema.sql          Esquema de la base de datos
database/init_db.py          Inicialización de la BD (con --demo carga datos ficticios)
tests/test_sistema_bancario.py   19 pruebas automáticas
docs/INSTALACION.md          Instalación y ejecución desde cero
docs/MANUAL_USUARIO.md       Manual de usuario
docs/EVIDENCIA_PRUEBAS.md    Resultado de las pruebas
docs/GUION_PRESENTACION.md   Guion de la demostración
```

## Inicio rápido
```
python database/init_db.py --demo
python src/sistema_bancario.py
```
Más detalle en [docs/INSTALACION.md](docs/INSTALACION.md).

## Diseño: cómo colaboran las clases
| Capa | Clases | Responsabilidad |
|---|---|---|
| Interfaz | `AplicacionBancaria` | Mostrar formularios; leer datos; mostrar mensajes. Sin SQL ni reglas |
| Reglas de negocio | `ServicioBancario`, `Cuenta`, `Movimiento`, errores (`ImporteInvalido`, `SaldoInsuficiente`, `CuentaInexistente`, `NombreInvalido`, `ErrorDeDatos`) | Validar, decidir si una operación procede y coordinar la transacción |
| Acceso a datos | `BaseDatos`, `RepositorioBancario` | Conexión, esquema y SQL parametrizado |

Flujo de un depósito: `AplicacionBancaria.depositar()` → `ServicioBancario.depositar()` (valida importe y cuenta) → `RepositorioBancario` (UPDATE de saldo + INSERT de movimiento dentro de una transacción) → regresa una `Cuenta` actualizada → la interfaz refresca saldo e historial.

## Decisiones de diseño
- **Importes en centavos enteros**: evita errores de redondeo de los flotantes.
- **Una transacción por operación** (`BEGIN IMMEDIATE` … `COMMIT`/`ROLLBACK`): saldo y movimiento se guardan juntos o no se guarda nada.
- **Restricciones `CHECK` en SQLite**: saldo no negativo e importe positivo como segunda barrera.
- **Consultas parametrizadas**: sin concatenar texto en el SQL.
