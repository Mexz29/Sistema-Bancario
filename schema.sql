-- Esquema de la base de datos del sistema bancario (SQLite).
-- Los importes se guardan en centavos (enteros) para evitar errores de redondeo.
CREATE TABLE IF NOT EXISTS cuentas (
    numero          TEXT PRIMARY KEY,
    titular         TEXT NOT NULL CHECK (length(trim(titular)) > 0),
    saldo_centavos  INTEGER NOT NULL DEFAULT 0 CHECK (saldo_centavos >= 0)
);
CREATE TABLE IF NOT EXISTS movimientos (
    id                         INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_cuenta              TEXT NOT NULL REFERENCES cuentas(numero),
    tipo                       TEXT NOT NULL CHECK (tipo IN ('Depósito', 'Retiro')),
    importe_centavos           INTEGER NOT NULL CHECK (importe_centavos > 0),
    saldo_resultante_centavos  INTEGER NOT NULL CHECK (saldo_resultante_centavos >= 0),
    fecha                      TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_movimientos_cuenta
    ON movimientos (numero_cuenta, id);
