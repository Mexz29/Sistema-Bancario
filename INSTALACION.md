# Guía de instalación y ejecución desde cero

No se necesitan librerías externas: solo **Python 3.9 o superior** con Tkinter y SQLite (ambos vienen en la biblioteca estándar).

## 1. Instalar Python
- **Windows / macOS:** descarga el instalador desde python.org (en Windows marca *Add python.exe to PATH* y deja activado *tcl/tk and IDLE*).
- **Ubuntu / Debian:** `sudo apt install python3 python3-tk`
- Verifica Tkinter: `python3 -m tkinter` (debe abrir una ventana de prueba).

## 2. Obtener el proyecto
```
git clone <URL-DEL-REPOSITORIO>
cd sistema-bancario
```
(o descarga el ZIP del repositorio y descomprímelo).

## 3. Inicializar la base de datos (opcional)
```
python database/init_db.py          # tablas vacías
python database/init_db.py --demo   # con datos ficticios
```
Si omites este paso, la aplicación crea `banco.db` sola al abrirse.

## 4. Ejecutar la aplicación
```
python src/sistema_bancario.py          # arranca vacía
python src/sistema_bancario.py --demo   # con cuentas ficticias (0001 Ana López, 0002 Luis Hernández)
```
En Windows, si `python` no funciona, usa `py`; en macOS/Linux, `python3`.

## 5. Ejecutar las pruebas
```
python -m unittest discover -s tests -v
```
Deben pasar las 19 pruebas.

## Problemas comunes
| Problema | Solución |
|---|---|
| `No module named 'tkinter'` | Linux: `sudo apt install python3-tk`; Windows: reinstala Python con tcl/tk |
| `python` no se reconoce | Usa `py` (Windows) o `python3` |
| Quiero reiniciar los datos | Cierra la app y borra `banco.db` |
