"""Sistema bancario de escritorio (Tkinter + SQLite).

Arquitectura en tres capas dentro de un solo archivo:

    1. Acceso a datos  -> BaseDatos, RepositorioBancario
    2. Reglas de negocio -> Cuenta, Movimiento, ServicioBancario, errores
    3. Interfaz gráfica -> AplicacionBancaria (Tkinter)

Los importes se guardan en SQLite como enteros en centavos para evitar
errores de redondeo de los números flotantes.

Uso:
    python sistema_bancario.py            # abre la aplicación
    python sistema_bancario.py --demo     # crea datos ficticios si la BD está vacía
"""

import re
import sqlite3
import sys
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from pathlib import Path

RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
ARCHIVO_BD = RAIZ_PROYECTO / "banco.db"
RUTA_ESQUEMA = RAIZ_PROYECTO / "database" / "schema.sql"


# ====================================================================
# Errores del dominio (mensajes claros para mostrar en la interfaz)
# ====================================================================
class ErrorBancario(Exception):
    """Error base de las reglas bancarias."""


class NombreInvalido(ErrorBancario):
    pass


class ImporteInvalido(ErrorBancario):
    pass


class CuentaInexistente(ErrorBancario):
    pass


class SaldoInsuficiente(ErrorBancario):
    pass


class ErrorDeDatos(ErrorBancario):
    """Fallo inesperado de la base de datos."""


# ====================================================================
# Utilidades de dinero
# ====================================================================
def centavos_a_texto(centavos: int) -> str:
    """12345 -> '$123.45' (con separador de miles: '$1,234.50')."""
    return f"${Decimal(centavos) / 100:,.2f}"


# ====================================================================
# Modelos de dominio
# ====================================================================
@dataclass(frozen=True)
class Movimiento:
    numero_cuenta: str
    tipo: str  # "Depósito" o "Retiro"
    importe_centavos: int
    saldo_resultante_centavos: int
    fecha: datetime


@dataclass(frozen=True)
class Cuenta:
    numero: str
    titular: str
    saldo_centavos: int


# ====================================================================
# Capa 1: acceso a datos (SQL parametrizado, transacciones)
# ====================================================================
class BaseDatos:
    """Administra la conexión y el esquema de SQLite."""

    # El esquema vive en database/schema.sql (única fuente de verdad).

    def __init__(self, ruta=ARCHIVO_BD):
        # isolation_level=None: las transacciones se controlan a mano.
        self.conexion = sqlite3.connect(str(ruta), isolation_level=None)
        self.conexion.execute("PRAGMA foreign_keys = ON")
        self.conexion.executescript(RUTA_ESQUEMA.read_text(encoding="utf-8"))

    def cerrar(self):
        self.conexion.close()


class RepositorioBancario:
    """Único lugar donde se escribe SQL. No contiene reglas de negocio."""

    def __init__(self, base_datos: BaseDatos):
        self._con = base_datos.conexion

    # -- control de transacciones -------------------------------------
    def iniciar_transaccion(self):
        self._con.execute("BEGIN IMMEDIATE")

    def confirmar(self):
        self._con.execute("COMMIT")

    def revertir(self):
        if self._con.in_transaction:
            self._con.execute("ROLLBACK")

    # -- cuentas ------------------------------------------------------
    def siguiente_numero_cuenta(self) -> str:
        fila = self._con.execute(
            "SELECT COALESCE(MAX(CAST(numero AS INTEGER)), 0) + 1 FROM cuentas"
        ).fetchone()
        return f"{fila[0]:04d}"

    def insertar_cuenta(self, numero: str, titular: str):
        self._con.execute(
            "INSERT INTO cuentas (numero, titular, saldo_centavos) VALUES (?, ?, 0)",
            (numero, titular),
        )

    def obtener_cuenta(self, numero: str):
        fila = self._con.execute(
            "SELECT numero, titular, saldo_centavos FROM cuentas WHERE numero = ?",
            (numero,),
        ).fetchone()
        return Cuenta(*fila) if fila else None

    # -- movimientos --------------------------------------------------
    def actualizar_saldo(self, numero: str, nuevo_saldo_centavos: int):
        self._con.execute(
            "UPDATE cuentas SET saldo_centavos = ? WHERE numero = ?",
            (nuevo_saldo_centavos, numero),
        )

    def insertar_movimiento(self, movimiento: Movimiento):
        self._con.execute(
            "INSERT INTO movimientos (numero_cuenta, tipo, importe_centavos, "
            "saldo_resultante_centavos, fecha) VALUES (?, ?, ?, ?, ?)",
            (
                movimiento.numero_cuenta,
                movimiento.tipo,
                movimiento.importe_centavos,
                movimiento.saldo_resultante_centavos,
                movimiento.fecha.isoformat(timespec="seconds"),
            ),
        )

    def listar_movimientos(self, numero: str):
        filas = self._con.execute(
            "SELECT numero_cuenta, tipo, importe_centavos, "
            "saldo_resultante_centavos, fecha "
            "FROM movimientos WHERE numero_cuenta = ? ORDER BY id",
            (numero,),
        ).fetchall()
        return [
            Movimiento(f[0], f[1], f[2], f[3], datetime.fromisoformat(f[4]))
            for f in filas
        ]


# ====================================================================
# Capa 2: reglas de negocio
# ====================================================================
class ServicioBancario:
    """Valida entradas y coordina las operaciones; no conoce Tkinter."""

    _PATRON_IMPORTE = re.compile(r"^\d+(\.\d{1,2})?$")
    _PATRON_NOMBRE = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ][A-Za-zÁÉÍÓÚÜÑáéíóúüñ .'\-]*$")

    def __init__(self, repositorio: RepositorioBancario):
        self._repo = repositorio

    # -- validaciones -------------------------------------------------
    @classmethod
    def validar_nombre(cls, texto: str) -> str:
        nombre = " ".join((texto or "").split())
        if not nombre:
            raise NombreInvalido("Escribe el nombre del titular.")
        if len(nombre) > 80:
            raise NombreInvalido("El nombre no puede pasar de 80 caracteres.")
        if not cls._PATRON_NOMBRE.match(nombre):
            raise NombreInvalido("El nombre solo puede contener letras y espacios.")
        if len(nombre.split()) < 2:
            raise NombreInvalido("Escribe el nombre completo (nombre y apellido).")
        return nombre

    @classmethod
    def convertir_importe(cls, texto: str) -> int:
        """Convierte '1,250.50' a 125050 centavos. Solo positivos, máx. 2 decimales."""
        limpio = (texto or "").strip().replace("$", "").replace(",", "").replace(" ", "")
        if not limpio:
            raise ImporteInvalido("Escribe un importe.")
        if not cls._PATRON_IMPORTE.match(limpio):
            raise ImporteInvalido(
                "Importe inválido: usa un número positivo con hasta dos decimales."
            )
        centavos = int(Decimal(limpio) * 100)
        if centavos <= 0:
            raise ImporteInvalido("El importe debe ser mayor a $0.00.")
        return centavos

    @staticmethod
    def validar_numero_cuenta(texto: str) -> str:
        numero = (texto or "").strip()
        if not numero:
            raise CuentaInexistente("Escribe un número de cuenta.")
        return numero

    # -- operaciones --------------------------------------------------
    def abrir_cuenta(self, nombre_titular: str) -> Cuenta:
        nombre = self.validar_nombre(nombre_titular)
        try:
            self._repo.iniciar_transaccion()
            numero = self._repo.siguiente_numero_cuenta()
            self._repo.insertar_cuenta(numero, nombre)
            self._repo.confirmar()
        except sqlite3.Error as error:
            self._repo.revertir()
            raise ErrorDeDatos(f"No se pudo crear la cuenta: {error}") from error
        return Cuenta(numero, nombre, 0)

    def consultar_cuenta(self, numero_cuenta: str) -> Cuenta:
        numero = self.validar_numero_cuenta(numero_cuenta)
        try:
            cuenta = self._repo.obtener_cuenta(numero)
        except sqlite3.Error as error:
            raise ErrorDeDatos(f"No se pudo consultar la cuenta: {error}") from error
        if cuenta is None:
            raise CuentaInexistente(f"La cuenta {numero} no existe.")
        return cuenta

    def historial(self, numero_cuenta: str):
        cuenta = self.consultar_cuenta(numero_cuenta)
        try:
            return self._repo.listar_movimientos(cuenta.numero)
        except sqlite3.Error as error:
            raise ErrorDeDatos(f"No se pudo leer el historial: {error}") from error

    def depositar(self, numero_cuenta: str, texto_importe: str) -> Cuenta:
        return self._aplicar("Depósito", numero_cuenta, texto_importe)

    def retirar(self, numero_cuenta: str, texto_importe: str) -> Cuenta:
        return self._aplicar("Retiro", numero_cuenta, texto_importe)

    def _aplicar(self, tipo: str, numero_cuenta: str, texto_importe: str) -> Cuenta:
        """Saldo y movimiento se guardan en una sola transacción."""
        numero = self.validar_numero_cuenta(numero_cuenta)
        importe = self.convertir_importe(texto_importe)
        try:
            self._repo.iniciar_transaccion()
            cuenta = self._repo.obtener_cuenta(numero)  # lectura dentro del bloqueo
            if cuenta is None:
                raise CuentaInexistente(f"La cuenta {numero} no existe.")
            if tipo == "Retiro":
                if importe > cuenta.saldo_centavos:
                    raise SaldoInsuficiente(
                        "Saldo insuficiente: disponible "
                        f"{centavos_a_texto(cuenta.saldo_centavos)}."
                    )
                nuevo_saldo = cuenta.saldo_centavos - importe
            else:
                nuevo_saldo = cuenta.saldo_centavos + importe
            self._repo.actualizar_saldo(numero, nuevo_saldo)
            self._repo.insertar_movimiento(
                Movimiento(numero, tipo, importe, nuevo_saldo, datetime.now())
            )
            self._repo.confirmar()
        except ErrorBancario:
            self._repo.revertir()  # operación rechazada: nada cambia
            raise
        except sqlite3.Error as error:
            self._repo.revertir()
            raise ErrorDeDatos(f"No se pudo registrar la operación: {error}") from error
        return Cuenta(numero, cuenta.titular, nuevo_saldo)

    # -- datos ficticios ----------------------------------------------
    def cargar_datos_demo(self):
        """Crea cuentas ficticias solo si la base está vacía."""
        if self._repo.obtener_cuenta("0001") is not None:
            return
        ana = self.abrir_cuenta("Ana López")
        self.depositar(ana.numero, "1000.00")
        self.retirar(ana.numero, "350.00")
        luis = self.abrir_cuenta("Luis Hernández")
        self.depositar(luis.numero, "2500.50")


# ====================================================================
# Capa 3: interfaz gráfica
# ====================================================================
def construir_interfaz(servicio: ServicioBancario):
    """Importa Tkinter aquí para poder probar las capas 1 y 2 sin pantalla."""
    import tkinter as tk
    from tkinter import ttk

    class AplicacionBancaria(tk.Tk):
        def __init__(self, servicio: ServicioBancario):
            super().__init__()
            self.servicio = servicio
            self.cuenta_actual = None  # Cuenta seleccionada

            self.title("Sistema bancario")
            self.geometry("620x560")
            self.minsize(600, 540)
            self._crear_estilos()
            self._crear_widgets()
            self._actualizar_controles()

        # ---------- construcción ----------
        def _crear_estilos(self):
            estilo = ttk.Style(self)
            if "clam" in estilo.theme_names():
                estilo.theme_use("clam")
            estilo.configure("Titulo.TLabel", font=("Segoe UI", 18, "bold"))
            estilo.configure("Seccion.TLabel", font=("Segoe UI", 12, "bold"))
            estilo.configure("Saldo.TLabel", font=("Segoe UI", 18, "bold"))
            estilo.configure("Titular.TLabel", font=("Segoe UI", 11, "bold"))
            estilo.configure("Principal.TButton", font=("Segoe UI", 9, "bold"),
                             foreground="white", background="#1f4e96")
            estilo.map("Principal.TButton",
                       background=[("active", "#2a63b8"), ("disabled", "#9db3d6")])

        def _crear_widgets(self):
            contenedor = ttk.Frame(self, padding=12)
            contenedor.pack(fill="both", expand=True)
            ttk.Label(contenedor, text="Operaciones bancarias",
                      style="Titulo.TLabel").pack(anchor="w", pady=(0, 8))

            # Fila superior: abrir y consultar
            superior = ttk.Frame(contenedor)
            superior.pack(fill="x")
            superior.columnconfigure((0, 1), weight=1, uniform="col")

            marco_abrir = ttk.LabelFrame(superior, text="", padding=10)
            marco_abrir.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
            ttk.Label(marco_abrir, text="Abrir cuenta", style="Seccion.TLabel").pack(anchor="w")
            ttk.Label(marco_abrir, text="Nombre del titular").pack(anchor="w", pady=(6, 0))
            self.var_nombre = tk.StringVar()
            entrada_nombre = ttk.Entry(marco_abrir, textvariable=self.var_nombre)
            entrada_nombre.pack(fill="x", pady=2)
            entrada_nombre.bind("<Return>", lambda _e: self.abrir_cuenta())
            ttk.Button(marco_abrir, text="Crear cuenta", style="Principal.TButton",
                       command=self.abrir_cuenta).pack(anchor="w", pady=(6, 0))

            marco_consulta = ttk.LabelFrame(superior, text="", padding=10)
            marco_consulta.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
            ttk.Label(marco_consulta, text="Consultar cuenta",
                      style="Seccion.TLabel").pack(anchor="w")
            ttk.Label(marco_consulta, text="Número de cuenta").pack(anchor="w", pady=(6, 0))
            fila = ttk.Frame(marco_consulta)
            fila.pack(fill="x", pady=2)
            self.var_numero = tk.StringVar()
            entrada_numero = ttk.Entry(fila, textvariable=self.var_numero)
            entrada_numero.pack(side="left", fill="x", expand=True)
            entrada_numero.bind("<Return>", lambda _e: self.buscar_cuenta())
            ttk.Button(fila, text="Buscar", command=self.buscar_cuenta).pack(side="left", padx=(6, 0))
            self.var_titular = tk.StringVar(value="Titular: —")
            ttk.Label(marco_consulta, textvariable=self.var_titular,
                      style="Titular.TLabel").pack(anchor="w", pady=(6, 0))

            # Saldo y operaciones
            marco_saldo = ttk.LabelFrame(contenedor, text="", padding=10)
            marco_saldo.pack(fill="x", pady=10)
            bloque_saldo = ttk.Frame(marco_saldo)
            bloque_saldo.pack(side="left")
            ttk.Label(bloque_saldo, text="Saldo disponible").pack(anchor="w")
            self.var_saldo = tk.StringVar(value="$0.00")
            ttk.Label(bloque_saldo, textvariable=self.var_saldo,
                      style="Saldo.TLabel").pack(anchor="w")
            bloque_importe = ttk.Frame(marco_saldo)
            bloque_importe.pack(side="left", padx=20)
            ttk.Label(bloque_importe, text="Importe (MXN)").pack(anchor="w")
            self.var_importe = tk.StringVar()
            self.entrada_importe = ttk.Entry(bloque_importe, textvariable=self.var_importe, width=16)
            self.entrada_importe.pack(anchor="w", pady=(2, 0))
            self.entrada_importe.bind("<Return>", lambda _e: self.depositar())
            self.boton_depositar = ttk.Button(marco_saldo, text="Depositar",
                                              style="Principal.TButton", command=self.depositar)
            self.boton_depositar.pack(side="left", padx=(0, 6), pady=(16, 0))
            self.boton_retirar = ttk.Button(marco_saldo, text="Retirar", command=self.retirar)
            self.boton_retirar.pack(side="left", pady=(16, 0))

            # Historial
            marco_historial = ttk.LabelFrame(contenedor, text="", padding=10)
            marco_historial.pack(fill="both", expand=True)
            ttk.Label(marco_historial, text="Historial de movimientos",
                      style="Seccion.TLabel").pack(anchor="w", pady=(0, 6))
            columnas = ("fecha", "operacion", "importe", "saldo")
            self.tabla = ttk.Treeview(marco_historial, columns=columnas, show="headings", height=6)
            for clave, texto, ancho, ancla in (
                ("fecha", "Fecha y hora", 150, "w"),
                ("operacion", "Operación", 110, "w"),
                ("importe", "Importe (MXN)", 110, "e"),
                ("saldo", "Saldo (MXN)", 110, "e"),
            ):
                self.tabla.heading(clave, text=texto, anchor=ancla)
                self.tabla.column(clave, width=ancho, anchor=ancla)
            barra = ttk.Scrollbar(marco_historial, orient="vertical", command=self.tabla.yview)
            self.tabla.configure(yscrollcommand=barra.set)
            self.tabla.pack(side="left", fill="both", expand=True)
            barra.pack(side="left", fill="y")

            # Barra de estado
            self.var_estado = tk.StringVar(value="Abre una cuenta o busca una existente.")
            self.etiqueta_estado = tk.Label(contenedor, textvariable=self.var_estado,
                                            anchor="w", fg="#2e6b3a", font=("Segoe UI", 9))
            self.etiqueta_estado.pack(fill="x", pady=(8, 0))

        # ---------- mensajes y estado ----------
        def _mensaje(self, texto, error=False):
            self.var_estado.set(texto)
            self.etiqueta_estado.configure(fg="#b3261e" if error else "#2e6b3a")

        def _actualizar_controles(self):
            estado = "normal" if self.cuenta_actual else "disabled"
            self.boton_depositar.configure(state=estado)
            self.boton_retirar.configure(state=estado)
            self.entrada_importe.configure(state=estado)

        def _mostrar_cuenta(self, cuenta):
            self.cuenta_actual = cuenta
            self.var_numero.set(cuenta.numero)
            self.var_titular.set(f"Titular: {cuenta.titular}")
            self.var_saldo.set(centavos_a_texto(cuenta.saldo_centavos))
            self._actualizar_controles()
            self._cargar_historial()

        def _cargar_historial(self):
            self.tabla.delete(*self.tabla.get_children())
            for mov in self.servicio.historial(self.cuenta_actual.numero):
                self.tabla.insert("", "end", values=(
                    mov.fecha.strftime("%d/%m/%Y %H:%M"), mov.tipo,
                    centavos_a_texto(mov.importe_centavos),
                    centavos_a_texto(mov.saldo_resultante_centavos),
                ))
            hijos = self.tabla.get_children()
            if hijos:
                self.tabla.see(hijos[-1])

        # ---------- acciones ----------
        def abrir_cuenta(self):
            try:
                cuenta = self.servicio.abrir_cuenta(self.var_nombre.get())
            except ErrorBancario as error:
                self._mensaje(str(error), error=True)
                return
            self.var_nombre.set("")
            self._mostrar_cuenta(cuenta)
            self._mensaje(f"Cuenta {cuenta.numero} creada para {cuenta.titular}.")

        def buscar_cuenta(self):
            try:
                cuenta = self.servicio.consultar_cuenta(self.var_numero.get())
                self._mostrar_cuenta(cuenta)
            except ErrorBancario as error:
                self._mensaje(str(error), error=True)
                return
            self._mensaje(f"Cuenta {cuenta.numero} seleccionada.")

        def depositar(self):
            self._operar(self.servicio.depositar, "depósito")

        def retirar(self):
            self._operar(self.servicio.retirar, "retiro")

        def _operar(self, operacion, nombre):
            if not self.cuenta_actual:
                self._mensaje("Primero selecciona una cuenta.", error=True)
                return
            try:
                cuenta = operacion(self.cuenta_actual.numero, self.var_importe.get())
                self._mostrar_cuenta(cuenta)
            except ErrorBancario as error:
                self._mensaje(str(error), error=True)
                return
            self.var_importe.set("")
            self._mensaje(f"Última operación: {nombre} registrado correctamente.")

    return AplicacionBancaria(servicio)


def main():
    base_datos = BaseDatos()
    servicio = ServicioBancario(RepositorioBancario(base_datos))
    if "--demo" in sys.argv:
        servicio.cargar_datos_demo()
    app = construir_interfaz(servicio)
    try:
        app.mainloop()
    finally:
        base_datos.cerrar()


if __name__ == "__main__":
    main()
