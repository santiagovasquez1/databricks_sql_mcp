# Databricks SQL MCP

Servidor MCP (Model Context Protocol) para ejecutar consultas SQL de lectura en Databricks y explorar metadatos del catálogo (catálogos, esquemas, tablas, columnas, definiciones de vistas).

## Requisitos

- Python 3.11+
- Acceso a un warehouse de Databricks (host, token o Azure credentials)
- Variables de entorno configuradas (ver [Configuración](#configuración))

## Instalación

### Con pip

Crea un entorno virtual y instala las dependencias:

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate   # Linux/macOS

pip install -r requirements.txt
```

### Con Poetry

```bash
poetry install
```

## Configuración

Configura las variables de entorno necesarias para la conexión a Databricks, por ejemplo en un archivo `.env` en la raíz del proyecto o en el bloque `env` de la configuración del MCP en Cursor/VS Code (`mcp.json`).

Ejemplos de variables típicas:

- `DATABRICKS_HOST` – URL del workspace/host de Databricks
- `DATABRICKS_HTTP_PATH` – HTTP path del warehouse
- `DATABRICKS_ACCESS_TOKEN` – Token de acceso (opcional si usas Azure)
- O credenciales Azure si el proyecto usa `azure-identity`

## Ejecución en local

Para levantar el servidor MCP en local con transporte HTTP en el puerto 8000:

```bash
fastmcp run main.py:mcp --transport http --port 8000
```

## Herramientas MCP

- **execute_databricks_select**: ejecuta una consulta SELECT en Databricks y devuelve el resultado estructurado (columnas, filas, conteo).
- **Catálogo**: listado de catálogos, esquemas, tablas, columnas y definiciones de vistas (según las herramientas expuestas por el controlador de catálogo).

## Licencia

Uso interno / según tu organización.
