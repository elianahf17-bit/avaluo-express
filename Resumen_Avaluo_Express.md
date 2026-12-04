# Resumen completo de Avalúo Express

**Fecha del resumen:** 2 de diciembre de 2026  
**Workspace:** `C:\Users\Usuario\avaluo-express`

## 1. Propósito del proyecto

Avalúo Express es una aplicación académica de promoción inmobiliaria con datos ficticios. Ofrece una campaña de avalúos a ₡45.000, con referencia al precio regular de ₡85.000 y vigencia hasta el 4 de diciembre.

Permite a los visitantes:

- Consultar los cupos disponibles por día.
- Reservar una visita mediante un formulario.
- Registrarse como lead en una base de datos.
- Explorar propiedades ilustrativas por provincia.
- Solicitar información por WhatsApp.
- Usar un chatbot de atención para consultar la promoción y reservar cupos.

## 2. Arquitectura general

El proyecto se divide en dos aplicaciones independientes:

1. **Aplicación Flask de la landing:** presenta la interfaz web, recibe reservas y ofrece el chatbot.
2. **Servidor MCP:** expone herramientas de consulta y administración a agentes de Claude.

Flujo principal:

`Visitante -> Landing Flask -> API REST de InsForge/PostgreSQL`

`Claude MCP -> Servidor FastMCP -> Landing/API InsForge`

`Visitante -> Chatbot -> Flask -> Claude Agent SDK -> Servidor MCP -> InsForge`

## 3. Estructura del workspace

- `README.md`: documentación principal, arquitectura y ejecución local.
- `landing/`: aplicación web Flask.
- `landing/app.py`: crea la aplicación, aplica `ProxyFix`, inicializa Flask-Limiter y registra los Blueprints.
- `landing/extensions.py`: configuración compartida del limitador de solicitudes.
- `landing/controllers/landing.py`: rutas de la página y las APIs de cupos y leads.
- `landing/controllers/chat.py`: endpoint del chatbot y validación de los mensajes.
- `landing/models/insforge.py`: cliente REST mínimo para consultar e insertar datos en InsForge.
- `landing/models/promocion.py`: consulta campaña y calcula los cupos disponibles.
- `landing/models/lead.py`: valida datos y crea reservas de leads.
- `landing/services/agente.py`: integra Claude Agent SDK y las herramientas MCP permitidas al chatbot.
- `landing/templates/landing.html`: interfaz principal de la landing.
- `landing/static/chat.js`: widget JavaScript del chatbot.
- `landing/static/propiedades.json`: catálogo de seis propiedades ficticias.
- `landing/static/img/`: imágenes JPG y SVG ilustrativas.
- `landing/gen_images.py`: genera las ilustraciones SVG.
- `landing/requirements.txt`: dependencias de la aplicación Flask.
- `landing/Procfile`: arranque con Gunicorn en Railway.
- `mcp_server/server.py`: servidor MCP y herramientas disponibles.
- `mcp_server/requirements.txt`: dependencias del servidor MCP.
- `mcp_server/Procfile`: arranque del servidor MCP.
- `.env.example`: nombres de variables y ejemplo de configuración.
- `.gitignore`: excluye `.env`, bases locales y cachés.

## 4. Landing y navegación

La página incluye:

- Navegación fija y enlace directo a WhatsApp.
- Sección principal de promoción, precio regular y precio de oferta.
- Contador dinámico de cupos totales y disponibles.
- Formulario de reserva.
- Sección de enfoque comercial y técnico.
- Catálogo de propiedades filtrable por provincia.
- Servicios de avalúo de terrenos, construcciones, ganado, vehículos y gestión inmobiliaria.
- Bloque de experiencia, certificaciones y trayectoria.
- Pie de página con aviso académico.
- Widget flotante de chatbot.

La plantilla usa Tailwind CSS desde CDN y JavaScript integrado para:

- Cargar y presentar cupos.
- Enviar reservas.
- Filtrar propiedades.
- Manejar estados de carga, éxito y error.
- Abrir conversaciones con el chatbot.

## 5. API de la landing

### `GET /`

Renderiza `landing.html`.

### `GET /api/cupos`

Obtiene los cupos por día. Devuelve un arreglo con fecha, cupos totales y cupos libres. Si InsForge falla, responde `502`.

### `POST /api/leads`

Recibe nombre, WhatsApp, tipo de bien, provincia y día. Valida los datos y crea una reserva.

Respuestas:

- `201`: reserva creada.
- `422`: datos inválidos.
- `409`: el día seleccionado no tiene cupos.
- `502`: InsForge no pudo procesarse.

### `POST /api/chat`

Recibe el historial de mensajes. Limita el historial a los últimos diez mensajes, permite máximo 500 caracteres por mensaje y aplica un límite de 20 solicitudes por minuto y 200 por día.

Si ocurre un error del agente, devuelve un mensaje de asistencia con WhatsApp.

## 6. Modelos y reglas

### Cupos

Las fechas se normalizan al formato `AAAA-MM-DD`. Los cupos disponibles se calculan como:

`total del día - cantidad de leads registrados para ese día`

El cálculo nunca permite negativos.

### Validación de leads

- Nombre: entre 2 y 80 caracteres.
- WhatsApp: 8 a 20 caracteres permitidos, incluyendo dígitos, espacios, guiones y un signo `+` inicial.
- Tipos aceptados: Terreno, Finca, Casa, Local, Ganado y Vehículo.
- Provincias aceptadas: San José, Alajuela, Cartago, Heredia, Guanacaste, Puntarenas y Limón.
- El día debe existir en la campaña y tener cupos libres.

## 7. InsForge

El proyecto usa InsForge como capa REST sobre PostgreSQL. El modelo utiliza las tablas:

- `promocion`: información de nombre, precios, límite y qué incluye.
- `cupos`: cupos totales por fecha.
- `leads`: interesados, reservas, origen y estado.

Las operaciones admitidas son lectura por tabla y creación de registros. Las credenciales se cargan mediante variables de entorno y no deberían almacenarse en el código.

## 8. Chatbot

El chatbot está implementado con Claude Agent SDK. Sus reglas principales son:

- Responder siempre en español y con mensajes breves.
- Consultar los datos reales antes de informar precio o disponibilidad.
- Solicitar los datos necesarios para una reserva.
- Confirmar los datos antes de registrar el lead.
- Derivar reclamos o preguntas no conocidas al WhatsApp.
- Limitar las herramientas a consulta de promoción y registro de leads.
- No acceder a archivos ni terminal.

Para evitar que el chatbot invente cifras, consulta la herramienta MCP `estado_promocion`.

## 9. Servidor MCP

El servidor usa FastMCP y HTTP en el puerto 8001 por defecto.

Herramientas públicas:

- `estado_promocion`: precio, fecha límite, servicios incluidos y cupos.
- `registrar_lead`: registra un interesado mediante la API pública de la landing.

Herramientas para el dueño en Claude:

- `cupos_por_dia`: cupos totales y libres por fecha.
- `listar_leads`: últimos interesados registrados.
- `leads_sin_atender`: leads nuevos que superan una cantidad determinada de horas.
- `resumen_campana`: totales y desgloses por tipo, provincia, fuente y estado.

## 10. Catálogo de propiedades

El catálogo contiene seis ejemplos ilustrativos:

- Lote residencial en Escazú.
- Local comercial en Desamparados.
- Casa con patio en Atenas.
- Finca ganadera en Santa Cruz.
- Lote con vista al mar en Puntarenas.
- Casa en Cartago centro.

Los datos y las imágenes son ficticios o ilustrativos.

## 11. Variables de entorno

- `INSFORGE_BASE_URL`: URL REST del proyecto InsForge.
- `INSFORGE_API_KEY`: clave de acceso a InsForge.
- `LANDING_URL`: URL pública de la landing.
- `MCP_URL`: URL pública del endpoint MCP.
- `ANTHROPIC_API_KEY`: credencial del SDK de Anthropic.
- `CHATBOT_MODEL`: modelo opcional para el chatbot.
- `PORT`: puerto opcional para el servidor MCP.

El archivo `.env` está excluido por `.gitignore`, pero el archivo `.env.example` tiene credenciales con formato realista. Deben revocarse o reemplazarse si son valores reales y no deben conservarse en el repositorio.

## 12. Ejecución local

Landing:

```text
cd landing
python -m pip install -r requirements.txt
python app.py
```

Disponible en `http://localhost:5000`.

Servidor MCP:

```text
cd mcp_server
python -m pip install -r requirements.txt
python server.py
```

Disponible en `http://localhost:8001/mcp`.

## 13. Despliegue

- Landing: proceso Gunicorn desde el directorio `landing`.
- MCP: proceso Python desde el directorio `mcp_server`.
- El proyecto está preparado para Railway mediante los dos archivos `Procfile` y los directorios raíz independientes.
- Flask usa `ProxyFix` para conservar la dirección real del visitante detrás del proxy.

## 14. Dependencias principales

Aplicación landing:

- Flask.
- Gunicorn.
- Requests.
- python-dotenv.
- Flask-Limiter.
- Claude Agent SDK.

Servidor MCP:

- FastMCP.
- Requests.
- python-dotenv.

Frontend:

- HTML dinámico.
- Tailwind CSS desde CDN.
- JavaScript sin framework.

## 15. Estado observado del repositorio

- Hay cambios locales sin confirmar en `.env.example`.
- Los últimos commits incluyen Flask MVC, integración con InsForge/MCP/chatbot y fotos de propiedades.
- El workspace contiene cachés `__pycache__` locales.
- Hay archivos `JPG` y `SVG` para las seis propiedades.
