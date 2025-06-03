# Proyecto_3_IDW_API
Este proyecto es una una aplicación para gestionar nuestras finanzas personales que además nos permita visualizar en un dashboard el progreso a lo largo del tiempo de nuestras decisiones financieras que combina un frontend desarrollado en REACT con un backend basado en FastAPI.

## Creación del Entorno Virtual en Python desde Visual Studio Code
Para aislar las dependencias del proyecto, se recomienda crear un entorno virtual. Sigue estos pasos en Visual Studio Code:

1. **Abrir la carpeta del proyecto:**
   Abre VS Code y selecciona `File > Open Folder...` para abrir la raíz del proyecto.

2. **Abrir la terminal integrada:**
   En VS Code, ve a `Terminal > New Terminal` para abrir una terminal en la raíz del proyecto.

3. **Crear el entorno virtual:**
   Ejecuta el siguiente comando en la terminal:
   ```bash
   python -m venv venv
   ```
   Esto creará una carpeta llamada `venv` en la raíz del proyecto.

4. **Activar el entorno virtual:**
   - En Windows, ejecuta:
   ```bash
   venv/Scripts/activate
   ```
   - En Linux/macOS, ejecuta:
   ```bash
   source venv/bin/activate
   ```
   Verás que el nombre del entorno (por ejemplo, `(venv)`) aparece al inicio de la línea de comando, indicando que está activo.

5. **Configurar VS Code para usar el intérprete del entorno vitual:**
   Una vez activado el entorno, presiona `Ctrl+Shift+P` (o `Cmd+Shift+P` en macOS) y busca `Python: Select Interpreter`. Selecciona el intérprete que se encuentra en la carpeta `venv` (por ejemplo, `./venv/bin/python` o `./venv/Scripts/python.exe`).

## Instalación de Dependencias
Con el entorno virtual activado, las dependencias del proyecto se pueden instalar mediante el archivo `requirements.txt`. Sigue estos pasos:

### Revisar el contenido de `backend/requirements.txt`

### Instalar las dependencias
Ejecuta el siguiente comando en la terminal:
```bash
pip install -r backend/requirements.txt
```
Esto descargará e instalará todas las dependencias necesarias para el desarrollo del proyecto.

## Configuración de Conexión a BD
En el archivo `database.py` que se encuentra en el directorio `app`, cambia los valores de conexion por los de tu base de datos

## Ejecución del backend
Luego de haber terminado con el setup y configuración de conexiones del backend, solo queda ejecutarlo, para ello se tiene que escribir en terminal el siguiente comando:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
Esto hará que el backend se ejecute a nivel local desde el puerto 8000, utilizando uvicorn.
