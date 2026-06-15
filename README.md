# Agente Gestor Academico — MCP + Skills

Lee calificaciones de un archivo Markdown, calcula promedios, detecta materias en riesgo y genera un reporte academico con recomendaciones.

## Requisitos

- Python 3.10+
- `pip install mcp anthropic`

## Estructura

```
gestionacademica/
  mcp-server/
    server.py          # MCP server con 3 tools
  agent/
    agent_demo.py      # Agente demo (sin API key)
  skills/
    analisis-academico.md
  data/
    materias.md        # Calificaciones de entrada
    reporte_academico.md  # Generado por el agente
  README.md
```

## Tools MCP

| Tool | Descripcion |
|------|-------------|
| `leer_materias` | Parsea la tabla de calificaciones del archivo .md |
| `calcular_estadisticas` | Calcula promedios, riesgo y alertas |
| `guardar_reporte` | Guarda el reporte generado en `data/` |

## Ejecucion

```bash
# Demo autocontenida (sin API key)
python agent/agent_demo.py

# Agente completo con LLM
python agent/agent.py
```
