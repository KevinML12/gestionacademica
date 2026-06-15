# Skill: Analisis Academico con Reporte de Riesgo

## Nombre
analisis-academico

## Descripcion
Analiza las calificaciones del ciclo actual, identifica materias en riesgo de reprobacion y genera un reporte academico con recomendaciones. Usa tres tools MCP para leer datos reales, calcular estadisticas y guardar el resultado.

### Cuando usar
- El estudiante quiere saber su situacion academica actual.
- Hay un archivo materias.md con calificaciones del ciclo.

### Cuando NO usar
- El archivo materias.md no existe o no tiene tabla de calificaciones.
- Solo se quiere consultar una materia especifica sin generar reporte.

---

## Inputs esperados
- `ruta_materias`: ruta al archivo de calificaciones (default: `data/materias.md`)
- `nombre_reporte`: nombre del archivo de salida (default: `reporte_academico.md`)

---

## Pasos del procedimiento

### Paso 1 — Leer materias
Invocar tool MCP: `leer_materias`
- Obtener lista de materias con creditos, notas y promedios parciales.
- Si retorna error, informar al usuario y detener.

### Paso 2 — Calcular estadisticas
Invocar tool MCP: `calcular_estadisticas` pasando la lista de materias del paso anterior.
- Obtener promedio general, materias en riesgo, creditos comprometidos y alertas.

### Paso 3 — Generar reporte (razonamiento del agente)
Con los datos de los pasos 1 y 2, construir el reporte en el formato fijo definido abajo.
- Incluir recomendaciones especificas por materia en riesgo.
- Calcular cuanto necesita el estudiante en las evaluaciones restantes para aprobar.

### Paso 4 — Guardar reporte
Invocar tool MCP: `guardar_reporte`
- Verificar que `exito == true` en la respuesta.
- Reportar la ruta del archivo generado.

---

## Formato fijo del output

```
# Reporte Academico — Ciclo [ciclo]
Generado: [fecha]

## Resumen General
- Promedio general actual: X.XX
- Total creditos del ciclo: N
- Creditos en riesgo: N
- Materias aprobadas: N
- Materias en riesgo: N
- Materias en curso (sin riesgo): N
- ALERTA CREDITOS: SI / NO (alerta si creditos en riesgo >= 6)

## Estado por Materia
| Materia | Promedio | Estado | Creditos |
|---------|----------|--------|----------|
| ...     | XX.XX    | OK/RIESGO/EN CURSO | N |

## Materias en Riesgo — Recomendaciones
### [Nombre de materia]
- Promedio actual: XX.XX
- Evaluaciones pendientes: N
- Nota minima necesaria en restantes para aprobar: XX.XX
- Recomendacion: [accion concreta]

## Checklist de Validacion
- [x] Datos leidos del archivo real sin modificar
- [x] Estadisticas calculadas con la tool calcular_estadisticas
- [x] Todas las materias aparecen en el reporte
- [x] Recomendaciones solo para materias en riesgo
- [x] Reporte guardado en disco correctamente
```

---

## Checklist de validacion (5 puntos)

1. Los promedios mostrados coinciden con las notas del archivo materias.md.
2. Las materias en riesgo son exactamente las que tienen promedio < 60.
3. Las recomendaciones son especificas y calculan la nota necesaria en evaluaciones restantes.
4. El archivo reporte_academico.md existe en disco despues de la ejecucion.
5. El archivo materias.md original no fue modificado.
