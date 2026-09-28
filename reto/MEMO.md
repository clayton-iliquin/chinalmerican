# Memo — Estimación de cobre fino al cierre de guardia

**De:** Jefatura de Planta Concentradora · Minera Chinalmerican
**Para:** Equipo de análisis

## Situación

- La planta no tiene analizador en línea.
- Se toma una muestra compósito por turno (8 h). El laboratorio la reporta unas horas después del cierre.
- El reporte de cierre de guardia sale al terminar el turno, sin ese resultado.

## Hoy

El cobre fino del reporte se calcula así:

```
tratamiento_ton × ley_control_cu / 100 × recuperación promedio / 100
```

La ley de control sale de los pozos de voladura y no siempre coincide con lo que mide el laboratorio.

## Lo que necesitamos

Un modelo que estime el cobre fino del turno **al cierre de la guardia**, con lo disponible en ese momento.

## Datos

- 12 meses de historia: nov-2022 a oct-2023.
- Turnos a estimar: nov y dic 2023 (`turnos_a_estimar.csv`).
- Detalle de cada columna en `DICCIONARIO.md`.

## Entrega

`predicciones.csv` con una fila por cada turno de `turnos_a_estimar.csv`:

```
fecha,turno,cobre_fino_t
2023-11-01,A,172.4
```

Sin turnos faltantes.

## Evaluación

1. Al final de tu notebook agrega esta celda y córrela con cada versión de tu modelo:

   ```python
   !wget -q https://raw.githubusercontent.com/clayton-iliquin/chinalmerican/main/reto/calificar.py
   from calificar import calificar
   calificar("predicciones.csv")
   ```

   Muestra tu MAE, tu error del total del período y las referencias del curso.
2. Sube a la plataforma tu notebook, tu modelo (`.joblib`) y `predicciones.csv`.
3. Responde el cuestionario de la plataforma.
