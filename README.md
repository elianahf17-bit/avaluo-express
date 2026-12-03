# Avalúo Express

Landing de temporada de **Avalúo Express** (avalúo por ₡45.000 en lugar de ₡85.000, oferta hasta el 4 de diciembre). Los interesados reservan un cupo por día y quedan registrados como *leads* en InsForge. Un servidor MCP permite consultar la campaña desde Claude.

> **Aviso:** trabajo académico. Todos los datos son **ficticios**.

## Arquitectura

```
Visitante -> Landing Flask (MVC) -> InsForge (PostgreSQL)
                                         ^
Claude (claude.ai) -> Servidor MCP (FastMCP) ---+
```

## Estructura

```
landing/                 # App Flask (patrón MVC) · Railway, Root Directory = landing
├── app.py               # crea la app y registra los controladores
├── models/              # MODELO: datos en InsForge (insforge.py, promocion.py, lead.py)
├── controllers/         # CONTROLADOR: rutas (landing.py)
├── templates/           # VISTA: landing.html
├── static/              # imágenes y propiedades.json
└── services/            # servicio del agente (chatbot)
mcp_server/              # Servidor MCP (FastMCP) · Railway, Root Directory = mcp_server
```

## Herramientas del MCP

| Herramienta | Quién la usa | Qué hace |
|---|---|---|
| `estado_promocion` | chatbot y dueño | Precio, fecha límite y cupos libres |
| `registrar_lead` | chatbot y dueño | Registra un interesado y reserva cupo |
| `cupos_por_dia` | dueño | Cupos totales y libres por día |
| `listar_leads` | dueño | Últimos leads |
| `leads_sin_atender` | dueño | Leads nuevos con más de X horas sin respuesta |
| `resumen_campana` | dueño | Totales y desglose por tipo, provincia, fuente y estado |

## Variables de entorno

Solo nombres; los valores nunca se suben (`.env` está en `.gitignore`). Ver `.env.example`.

| Variable | Dónde | Para qué |
|---|---|---|
| `INSFORGE_BASE_URL` | landing y MCP | URL del proyecto InsForge |
| `INSFORGE_API_KEY` | landing y MCP | Clave de InsForge |
| `LANDING_URL` | MCP | URL pública de la landing |
| `MCP_URL` | landing | URL pública del MCP (para el chatbot) |
| `ANTHROPIC_API_KEY` | landing | Clave del agente del chatbot |

## Ejecución local

```
cd landing
python -m pip install -r requirements.txt
python app.py            # http://localhost:5000
```

MCP (otra terminal):

```
cd mcp_server
python -m pip install -r requirements.txt
python server.py         # http://localhost:8001/mcp
```
