# myERP

Aplicación de escritorio de facturación en PySide6, incluye una factura de demostración, 
cálculo de descuentos e impuestos, almacenamiento local SQLite, registro de pagos,
notas de crédito, vista previa de impresión y paneles de resumen.

«Print & Send» publica la factura y abre la vista previa; desde allí se puede
imprimir o guardar como PDF. Esta versión ya puede envíar correos pero 
todavia la construccion esta en BETA.
El módulo de proveedores permite mantener un directorio persistente de empresas,
contactos, datos fiscales y de contacto, condiciones de pago, moneda preferida y
notas internas. Incluye búsqueda, filtros de activos/archivados y archivado
reversible. La gestión de facturas de compra y pagos a proveedores no está
incluida todavía.

## Requisitos

- Python 3.10 o posterior (se recomienda Python 3.13 para los comandos siguientes)
- PySide6

## Instalar y ejecutar

Desde la raíz del proyecto:

```powershell
py -3.13 -m pip install -r requirements.txt
py -3.13 main.py
```

La aplicación guarda sus datos exclusivamente en
`data/invoices.sqlite3`, dentro de la raíz de este proyecto. Esta ruta no depende
de `LOCALAPPDATA` ni del directorio personal del usuario.

Tambien incluye la base de datos `gestor_productos.db`, se crea en la carpeta de la
aplicación, y la administra las pestañas 'Inicio' y 'Productos'.
Al iniciar por primera vez se cargan un producto y un proveedor de ejemplo.

## Funcionalidades que incluye la pestaña 'Productos'

- Alta, edición, búsqueda, eliminación y exportación CSV de productos.
- Datos comerciales, impuestos, categorías, proveedor, código de barras y notas.
- Control de existencias, ajuste de entradas/salidas y reposición al mínimo.
- Alta, edición, búsqueda y eliminación de proveedores.
- Resumen de inventario, alertas de stock bajo e historial de actividad.


## Construcción del ejecutable (Windows)

Hay dos scripts en la raíz del proyecto:

- `build_py_to_pyc.bat` (principal): prepara una copia del proyecto con la version 
del código compilado.
- `_build_EXE.bat`: genera el ejecutable con PyInstaller.

### Preparación

```powershell
py -3.13 -m pip install -r requirements.txt
py -3.13 -m pip install pyinstaller
```

`_build_EXE.bat` llama al comando `pyinstaller`, que debe estar en el `PATH` y
corresponder a Python 3.13. Además, usa el ícono de Ghidra desde una ruta
absoluta; si Ghidra no está instalado allí, edite la opción `--icon`.


### Ejecutable a partir del codigo fuente `.pyc`

1. Compile y prepare la subcarpeta:

   ```powershell
   .\build_py_to_pyc.bat
   ```

2. Genere el ejecutable desde la subcarpeta:

   ```powershell
   .\build_pyc_to_exe\_build_EXE.bat
   ```

El resultado queda en `build_pyc_to_exe\_build\main\main.exe`.

`build_py_to_pyc.bat` deja en `build_pyc_to_exe`:

- Los archivos `.pyc` de los módulos.
- Los archivos `main.py` (sin compilar) e `__init__.py`.
- La carpeta `imagenes` y el script `_build_EXE.bat`.

Otros recursos (por ejemplo, archivos `.ui`, `.json` o `.dll`) no se copian.
El script no vacía la subcarpeta antes de empezar, por lo que conviene borrarla
si se eliminaron o renombraron archivos del proyecto.

### Distribución

Se usa el modo `--onedir`: para distribuir la aplicación, copie toda la carpeta
`main`, no solo `main.exe`.

Ambos `.bat` también pueden abrirse con doble clic. `build_py_to_pyc.bat` espera
una tecla antes de cerrarse; para ver los errores de `_build_EXE.bat`, ejecútelo
desde una terminal.

## Pruebas

```powershell
py -3.13 -m unittest discover -s tests -t .. -v
```

El paquete y todo el código fuente de la aplicación están en [myERP](./myERP).