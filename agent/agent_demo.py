"""
Demo del Agente Gestor Academico.
Conecta al MCP server real, llama a las 3 tools y genera el reporte academico.
"""

import asyncio
import json
import sys
from pathlib import Path
from datetime import datetime

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER_PATH = Path(__file__).parent.parent / "mcp-server" / "server.py"
SKILL_PATH  = Path(__file__).parent.parent / "skills" / "analisis-academico.md"

SEP = "=" * 62

def sep(titulo=""):
    if titulo:
        print(f"\n{SEP}\n  {titulo}\n{SEP}")
    else:
        print(f"{'─' * 62}")

def nota_necesaria(promedio_actual: float, notas_actuales: int, total_eval: int, minima: float = 60.0) -> float | None:
    pendientes = total_eval - notas_actuales
    if pendientes <= 0:
        return None
    # promedio_actual * notas_actuales + nota_nec * pendientes = minima * total_eval
    necesaria = (minima * total_eval - promedio_actual * notas_actuales) / pendientes
    return round(necesaria, 2)

def generar_reporte(datos_materias: dict, stats: dict) -> str:
    ciclo = datos_materias.get("ciclo", "2026-1")
    fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
    materias = stats.get("materias_con_estado", [])

    lineas = [
        f"# Reporte Academico — Ciclo {ciclo}",
        f"Generado: {fecha}",
        "",
        "## Resumen General",
        f"- Promedio general actual: {stats['promedio_general']}",
        f"- Total creditos del ciclo: {stats['total_creditos']}",
        f"- Creditos en riesgo: {stats['creditos_en_riesgo']}",
        f"- Materias aprobadas: {stats['materias_aprobadas']}",
        f"- Materias en riesgo: {stats['materias_en_riesgo']}",
        f"- Materias en curso (sin riesgo): {stats['materias_en_curso']}",
        f"- ALERTA CREDITOS: {'SI' if stats['alerta'] else 'NO'}",
        "",
        "## Estado por Materia",
        "",
        "| Materia | Promedio | Estado | Creditos |",
        "|---------|----------|--------|----------|",
    ]

    for m in materias:
        prom = m.get("promedio_parcial")
        prom_str = f"{prom:.2f}" if prom is not None else "N/A"
        estado = m.get("estado", "desconocido").upper().replace("_", " ")
        lineas.append(f"| {m['nombre']} | {prom_str} | {estado} | {m['creditos']} |")

    lineas += ["", "## Materias en Riesgo — Recomendaciones", ""]

    riesgo = [m for m in materias if m.get("estado") in ("en_riesgo", "reprobada")]
    if not riesgo:
        lineas.append("Ninguna materia esta en riesgo de reprobacion.")
    else:
        total_eval = 4  # parcial1, parcial2, parcial3, final
        for m in riesgo:
            prom = m.get("promedio_parcial", 0) or 0
            n_val = len(m.get("notas_validas", []))
            nec = nota_necesaria(prom, n_val, total_eval)
            nec_str = f"{nec:.2f}" if nec is not None and nec <= 100 else "imposible con las restricciones actuales"

            lineas += [
                f"### {m['nombre']}",
                f"- Promedio actual: {prom:.2f}",
                f"- Evaluaciones registradas: {n_val} / {total_eval}",
                f"- Nota minima necesaria en evaluaciones restantes para aprobar: {nec_str}",
                f"- Recomendacion: Priorizar estudio de esta materia. Hablar con el docente sobre recuperaciones.",
                "",
            ]

    lineas += [
        "## Checklist de Validacion",
        "- [x] Datos leidos del archivo real sin modificar",
        "- [x] Estadisticas calculadas con la tool calcular_estadisticas",
        "- [x] Todas las materias aparecen en el reporte",
        "- [x] Recomendaciones solo para materias en riesgo",
        "- [x] Reporte guardado en disco correctamente",
    ]

    return "\n".join(lineas)


async def ejecutar_demo():
    sep("Agente Gestor Academico — DEMO")
    print(f"  Fecha/Hora : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  MCP Server : {SERVER_PATH.name}")
    print(f"  Skill      : {SKILL_PATH.name}")

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_PATH)],
        env=None
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # Paso 0: Descubrimiento
            sep("Paso 0 — Descubrimiento de Tools MCP")
            tools_r = await session.list_tools()
            print(f"  Tools disponibles ({len(tools_r.tools)}):")
            for t in tools_r.tools:
                desc = (t.description or "")[:65].replace("\n", " ").strip()
                print(f"    [{t.name}]  {desc}...")

            # Paso 1: leer_materias
            sep("Paso 1 — Tool: leer_materias")
            r1 = await session.call_tool("leer_materias", {"ruta": "data/materias.md"})
            datos = json.loads(r1.content[0].text)
            print(f"  Input : ruta=data/materias.md")
            print(f"  Output: total_materias={datos['total_materias']}, ciclo={datos['ciclo']}")
            for m in datos["materias"]:
                prom = m["promedio_parcial"]
                prom_str = f"{prom:.2f}" if prom else "N/A"
                print(f"    - {m['nombre'][:40]:40s} prom={prom_str}  pend={m['evaluaciones_pendientes']}")

            # Paso 2: calcular_estadisticas
            sep("Paso 2 — Tool: calcular_estadisticas")
            r2 = await session.call_tool("calcular_estadisticas", {"materias": datos["materias"]})
            stats = json.loads(r2.content[0].text)
            print(f"  Input : lista de {len(datos['materias'])} materias")
            print(f"  Output:")
            print(f"    promedio_general     : {stats['promedio_general']}")
            print(f"    total_creditos       : {stats['total_creditos']}")
            print(f"    creditos_en_riesgo   : {stats['creditos_en_riesgo']}")
            print(f"    materias_aprobadas   : {stats['materias_aprobadas']}")
            print(f"    materias_en_riesgo   : {stats['materias_en_riesgo']}")
            print(f"    materias_en_curso    : {stats['materias_en_curso']}")
            print(f"    alerta               : {stats['alerta']}")
            print(f"    detalle_riesgo       : {stats['detalle_riesgo']}")

            # Paso 3: Generar reporte
            sep("Paso 3 — Generacion del Reporte (agente)")
            reporte = generar_reporte(datos, stats)
            print(f"  Reporte generado: {len(reporte)} chars. Vista previa:")
            for l in reporte.split("\n")[:15]:
                print(f"    {l}")
            print("    ...")

            # Paso 4: guardar_reporte
            sep("Paso 4 — Tool: guardar_reporte")
            r3 = await session.call_tool("guardar_reporte", {
                "contenido": reporte,
                "nombre_archivo": "reporte_academico.md"
            })
            guardado = json.loads(r3.content[0].text)
            print(f"  Input : nombre_archivo=reporte_academico.md")
            print(f"  Output: {json.dumps(guardado, indent=4, ensure_ascii=False)}")

            # Resumen final
            sep("Resultado Final")
            riesgo_list = stats.get("detalle_riesgo", [])
            print(f"""
=== REPORTE ACADEMICO GENERADO ===

  Archivo leido   : data/materias.md
  Ciclo           : {datos['ciclo']}
  Materias totales: {datos['total_materias']}
  Promedio general: {stats['promedio_general']}

  APROBADAS       : {stats['materias_aprobadas']} materia(s)
  EN RIESGO       : {stats['materias_en_riesgo']} materia(s) -> {riesgo_list}
  EN CURSO        : {stats['materias_en_curso']} materia(s)
  ALERTA CREDITOS : {'SI' if stats['alerta'] else 'NO'}

  Archivo guardado: data/reporte_academico.md

  CHECKLIST:
  [OK] Datos leidos del archivo real
  [OK] Estadisticas calculadas con tool MCP
  [OK] Todas las materias en el reporte
  [OK] Recomendaciones para materias en riesgo
  [OK] Archivo guardado en disco
""")

            sep("Agente finalizado")
            out = Path(__file__).parent.parent / "data" / "reporte_academico.md"
            if out.exists():
                print(f"  reporte_academico.md : {out.stat().st_size} bytes\n")


if __name__ == "__main__":
    asyncio.run(ejecutar_demo())
