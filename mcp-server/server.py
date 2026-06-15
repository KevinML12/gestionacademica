"""
MCP Server: Gestor Academico Local
3 tools: leer_materias, calcular_estadisticas, guardar_reporte
"""

from mcp.server.fastmcp import FastMCP
from pathlib import Path
from datetime import datetime
import re

mcp = FastMCP("gestor-academico")

BASE_DIR = Path(__file__).parent.parent


def _parse_nota(valor: str) -> float | None:
    v = valor.strip()
    if v == "-" or v == "":
        return None
    try:
        return float(v)
    except ValueError:
        return None


@mcp.tool()
def leer_materias(ruta: str = "data/materias.md") -> dict:
    """
    Lee el archivo de materias y calificaciones en formato Markdown.
    Parsea la tabla de materias con sus creditos y notas parciales.
    Retorna lista estructurada de materias con todas sus calificaciones.
    """
    try:
        filepath = Path(ruta)
        if not filepath.is_absolute():
            filepath = BASE_DIR / ruta

        if not filepath.exists():
            return {"error": f"Archivo no encontrado: {ruta}", "materias": []}

        content = filepath.read_text(encoding="utf-8")
        lines = content.split("\n")

        materias = []
        in_table = False
        header_passed = False

        for line in lines:
            line = line.strip()
            if "|" not in line:
                in_table = False
                header_passed = False
                continue

            cells = [c.strip() for c in line.split("|") if c.strip()]
            if not cells:
                continue

            # Detectar encabezado
            if "Materia" in cells[0] and "Creditos" in cells[1]:
                in_table = True
                header_passed = False
                continue

            # Saltar linea separadora (---|---)
            if all(set(c).issubset({"-", ":", " "}) for c in cells):
                header_passed = True
                continue

            if in_table and header_passed and len(cells) >= 5:
                nombre = cells[0]
                creditos_raw = cells[1]
                notas_raw = cells[2:]

                try:
                    creditos = int(creditos_raw)
                except ValueError:
                    creditos = 0

                notas = [_parse_nota(n) for n in notas_raw]
                notas_validas = [n for n in notas if n is not None]
                promedio = round(sum(notas_validas) / len(notas_validas), 2) if notas_validas else None

                materias.append({
                    "nombre": nombre,
                    "creditos": creditos,
                    "notas": notas,
                    "notas_validas": notas_validas,
                    "promedio_parcial": promedio,
                    "evaluaciones_pendientes": notas.count(None),
                })

        return {
            "archivo": str(filepath),
            "ciclo": "2026-1",
            "total_materias": len(materias),
            "materias": materias,
            "leido_en": datetime.now().isoformat(),
        }

    except Exception as e:
        return {"error": str(e), "materias": []}


@mcp.tool()
def calcular_estadisticas(materias: list) -> dict:
    """
    Recibe la lista de materias (output de leer_materias) y calcula:
    promedio general, creditos en riesgo, materias aprobadas/reprobadas/en curso,
    y recomendaciones por materia. Nota minima para aprobar: 60.
    """
    NOTA_MINIMA = 60.0

    aprobadas = []
    en_riesgo = []
    en_curso = []
    total_creditos = 0
    creditos_riesgo = 0

    for m in materias:
        nombre = m["nombre"]
        creditos = m["creditos"]
        promedio = m.get("promedio_parcial")
        pendientes = m.get("evaluaciones_pendientes", 0)
        total_creditos += creditos

        if promedio is None:
            estado = "sin_notas"
            en_curso.append(nombre)
        elif pendientes == 0:
            # Todas las evaluaciones registradas
            if promedio >= NOTA_MINIMA:
                estado = "aprobada"
                aprobadas.append(nombre)
            else:
                estado = "reprobada"
                en_riesgo.append(nombre)
                creditos_riesgo += creditos
        else:
            # Evaluaciones pendientes, verificar riesgo
            if promedio < NOTA_MINIMA:
                estado = "en_riesgo"
                en_riesgo.append(nombre)
                creditos_riesgo += creditos
            else:
                estado = "en_curso"
                en_curso.append(nombre)

        m["estado"] = estado

    promedios = [m["promedio_parcial"] for m in materias if m.get("promedio_parcial") is not None]
    promedio_general = round(sum(promedios) / len(promedios), 2) if promedios else None

    return {
        "promedio_general": promedio_general,
        "total_creditos": total_creditos,
        "creditos_en_riesgo": creditos_riesgo,
        "materias_aprobadas": len(aprobadas),
        "materias_en_riesgo": len(en_riesgo),
        "materias_en_curso": len(en_curso),
        "detalle_riesgo": en_riesgo,
        "detalle_aprobadas": aprobadas,
        "detalle_en_curso": en_curso,
        "materias_con_estado": materias,
        "alerta": creditos_riesgo >= 6,
    }


@mcp.tool()
def guardar_reporte(contenido: str, nombre_archivo: str = "reporte_academico.md") -> dict:
    """
    Guarda el reporte academico generado en la carpeta data/.
    No sobreescribe el archivo materias.md original.
    """
    try:
        if nombre_archivo.strip().lower() == "materias.md":
            return {"exito": False, "error": "No se permite sobreescribir materias.md."}

        output_path = BASE_DIR / "data" / nombre_archivo
        output_path.write_text(contenido, encoding="utf-8")

        return {
            "exito": True,
            "ruta": str(output_path),
            "nombre_archivo": nombre_archivo,
            "bytes_escritos": len(contenido.encode("utf-8")),
            "timestamp": datetime.now().isoformat(),
        }
    except Exception as e:
        return {"exito": False, "error": str(e)}


if __name__ == "__main__":
    mcp.run()
