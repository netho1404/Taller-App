# 🐕 TallerApp & Baja Block - Versión Web

Aplicación web interactiva para la gestión de cotizaciones, facturas, clientes y generación automática de PDFs profesionales con múltiples marcas (Taller Mecánico y Baja Block), desarrollada en **Streamlit**.

---

## 🚀 ¿Cómo desplegarlo con un Link Público (Gratis)?

Cualquier persona con el link podrá entrar a la aplicación, crear documentos, administrarlos y **descargar los PDFs** al instante.

1. **Sube este repositorio a GitHub** (puedes crear un repositorio público en tu cuenta de GitHub y subir la carpeta `TallerApp` o el contenido del proyecto).
2. Entra a [Streamlit Community Cloud](https://streamlit.io/cloud) (puedes iniciar sesión con tu cuenta de GitHub de forma gratuita).
3. Haz clic en **"New app"**.
4. Selecciona tu repositorio de GitHub, la rama (ej. `main`) y apunta el archivo principal (**Main file path**) a:
   ```text
   app.py
   ```
   *(Nota: Si el `app.py` está en una subcarpeta como `TallerApp/app.py`, asegúrate de que el repositorio tenga la estructura adecuada o sube los archivos de `TallerApp` en la raíz del repositorio de GitHub).*
5. ¡Listo! Haz clic en **Deploy**. En un par de minutos obtendrás una URL pública (ejemplo: `https://tallerapp.streamlit.app`) que podrás compartir con quien quieras.

---

## 🛠️ Características Principales

- **Multi-negocio**: Soporte para emitir documentos bajo **Taller Mecánico El Rápido** o **Baja Block**, con sus respectivos logotipos y membretes personalizados.
- **Generación de PDFs Profesionales**: Creación automática de documentos en formato PDF con franjas corporativas y diseño limpio utilizando `ReportLab`.
- **Gestión de Clientes**: Autocompletado de datos de clientes existentes (RFC, Nombre, Teléfono) mediante número de cliente.
- **Conversión de Cotizaciones a Facturas**: Pasa una cotización a factura con un solo clic.
- **Historial Completo**: Visualización, descarga directa de PDFs y eliminación de registros almacenados en formato JSON (`data/`).
- **Configuración Dinámica**: Personalización de nombre de negocios, dirección, teléfono, correo, IVA por defecto y color principal de los PDFs directamente desde la interfaz web.
