# Kenta — Controlador de gastos

Aplicación de escritorio hecha en **Python** para registrar, organizar y analizar gastos personales de forma **100% local**, con soporte opcional para importar notificaciones bancarias por correo (IMAP) y comprobantes en PDF.

## Características

* **Registro y gestión de movimientos:** alta y eliminación de gastos con validación de fecha, monto, categoría, método de pago y descripción.
* **Listado con filtros y paginación:** búsqueda y filtrado por mes, categoría y método de pago, con cantidad de registros por página configurable y selector de fecha con calendario.
* **Resumen mensual:** vista de métricas, desglose por categoría y comparativa frente al mes anterior.
* **Importación bancaria (opcional):**
  * **Correo electrónico (IMAP):** lectura de notificaciones en formato HTML (incluye *parser* para Banco Popular) con filtrado por remitente y rango de días en el servidor.
  * **Comprobantes PDF:** extracción de texto incrustado y respaldo automático con OCR para comprobantes escaneados o en imagen.
  * **Deduplicación y categorización:** evita registros repetidos usando `referencia_externa` única y clasifica automáticamente comercios mediante reglas configurables en [services/categorizador.py](services/categorizador.py).
* **Almacenamiento local:** base de datos **SQLite** que se crea e inicializa automáticamente al iniciar la aplicación.

## Tecnologías y arquitectura

* **Lenguaje:** Python 3.10+
* **Interfaz gráfica:** `tkinter` / `ttk` (con tokens de diseño y tema propio en `ui/`).
* **Base de datos:** `sqlite3` (biblioteca estándar de Python, con claves foráneas habilitadas e índices por fecha, categoría y método de pago).
* **Configuración:** `python-dotenv` para cargar variables de entorno desde `.env`.
* **Herramientas del sistema (opcionales):**
  * `tk`: requerido por Python para renderizar la interfaz gráfica.
  * `poppler` (`pdftotext`, `pdftoppm`) y `tesseract` (junto con el paquete de idioma español `spa`): requeridos únicamente si deseas importar comprobantes en PDF / OCR.
  * `kdialog` o `zenity`: diálogo nativo de selección de archivos en Linux (con respaldo automático de Tkinter).

### Estructura del proyecto

```text
controlador-de-gastos/
├── main.py                  # Punto de entrada: inicializa la BD y lanza la app
├── config.py                # Rutas, moneda y catálogos iniciales
├── database/                # Conexión, esquema SQLite y repositorio de consultas
│   ├── conexion.py
│   └── repositorio.py
├── models/                  # Modelos de datos
│   └── gasto.py
├── services/                # Lógica de negocio (gastos, reportes, importación y categorización)
│   ├── categorizador.py
│   ├── gestor_gastos.py
│   ├── importador_banco.py
│   ├── importador_pdf.py
│   └── reportes.py
├── importers/               # Integraciones externas (IMAP y parsers HTML/PDF)
│   ├── imap_cliente.py
│   ├── parser_pdf_popular.py
│   └── parser_popular.py
├── ui/                      # Vistas principales, tema, tokens y componentes reutilizables
│   ├── app.py
│   ├── tema.py
│   ├── tokens.py
│   ├── componentes/
│   └── ...
├── .env.example             # Plantilla de variables de entorno (sin secretos)
├── .gitignore               # Excluye .env, bases de datos locales, PDFs y entorno virtual
└── requirements.txt         # Dependencias de Python con versiones fijadas
```

> **Nota:** La carpeta `data/` y el archivo `data/gastos.db` se generan automáticamente la primera vez que ejecutas la aplicación y están excluidos del repositorio.

## Instalación y uso

### 1. Clonar el repositorio

```bash
git clone git@github.com:Covi117it/controlador-de-gastos.git
cd controlador-de-gastos
```

### 2. Instalar dependencias del sistema (opcional, según uso)

En **Arch Linux / CachyOS**:

```bash
sudo pacman -S tk poppler tesseract tesseract-data-spa
```

En **Debian / Ubuntu**:

```bash
sudo apt install python3-tk poppler-utils tesseract-ocr tesseract-ocr-spa
```

### 3. Crear el entorno virtual e instalar paquetes de Python

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 4. Configurar variables de entorno (solo para importar desde correo)

Copia la plantilla y complétala con tus propios datos (se recomienda usar una **contraseña de aplicación** en lugar de tu contraseña principal):

```bash
cp .env.example .env
chmod 600 .env
```

Variables disponibles en `.env`:

```env
IMAP_HOST=imap.gmail.com
IMAP_USER=tu_correo@ejemplo.com
IMAP_PASSWORD=tu_contrasena_de_aplicacion
BANCO_REMITENTE=notificaciones@popularenlinea.com
```

### 5. Ejecutar la aplicación

```bash
python main.py
```

## Seguridad y privacidad

* Todos tus movimientos se guardan **únicamente en tu equipo** (`data/gastos.db`).
* El archivo `.gitignore` bloquea por defecto `.env`, `data/`, `*.db`, `*.bak`, `*.pdf`, `*.csv`, `.venv/` y archivos temporales.
* La importación por correo utiliza **IMAP sobre SSL/TLS (puerto 993)** y abre la bandeja en modo **solo lectura** (`readonly=True`).
* Antes de procesar un PDF, se valida su existencia, extensión `.pdf`, tamaño máximo (15 MB) y cabecera binaria (`%PDF-`), y los comandos externos se ejecutan con tiempo límite (*timeout*).
