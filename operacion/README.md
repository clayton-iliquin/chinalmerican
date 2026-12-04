# Chinalmerican Operación: agosto 2026

Datos **sintéticos** de Minera Chinalmerican: lo que exporta cada sistema de la operación durante el mes de agosto de 2026 (del 01-08 07:00 al 01-09 07:00). Material del curso *Arquitectura y Gobierno de Datos en Minería* (CODEa UNI).

Cada archivo sale de un sistema distinto, con su propio formato, frecuencia y forma de nombrar las cosas. No están limpios ni conciliados entre sí: así llegan.

## Archivos

| Archivo | Sistema | Dueño | Formato |
|---|---|---|---|
| `despacho_viajes.csv` | Despacho (FMS) | Operaciones Mina | Un viaje por fila |
| `despacho_estados.csv` | Despacho (FMS) | Operaciones Mina | Cambios de estado de cada camión |
| `historiador_planta.csv` | Historiador de planta | Control de procesos | Formato largo, cada 5 min |
| `historiador_tags.csv` | Historiador de planta | Control de procesos | Lista de tags |
| `sap_pm_ordenes.csv` | SAP PM | Mantenimiento | Export de SAP |
| `topografia_stock.csv` | Topografía | Topografía Mina | Levantamientos del stockpile |
| `plan_mensual.xlsx` | Planeamiento | Planeamiento | Excel del plan aprobado |
| `jerarquia_activos.csv` | Jerarquía de activos | | Sitio, área, unidad, equipo |

La producción y los ensayos de planta del mismo mes están en `../chinalmerican.db` (tablas `produccion_turno` y `ensayos_laboratorio`).

## Columnas

**`despacho_viajes.csv`**: `id_viaje`, `inicio_carga`, `fin_descarga`, `fecha_turno`, `turno`, `camion`, `pala`, `origen`, `destino`, `material`, `ton_nominal`, `ley_control_cu`

**`despacho_estados.csv`**: `equipo`, `estado`, `inicio`, `fin`, `motivo`

**`historiador_planta.csv`**: `timestamp`, `tag`, `valor`, `calidad`

**`historiador_tags.csv`**: `tag`, `descripcion`, `unidad`, `area`, `equipo`, `rango_min`, `rango_max`, `frecuencia`

**`sap_pm_ordenes.csv`**: `Orden`, `Clase de orden`, `Equipo`, `Denominación equipo`, `Ubicación técnica`, `Texto breve`, `Inicio avería`, `Hora inicio`, `Fin avería`, `Hora fin`, `Duración parada`

**`topografia_stock.csv`**: `fecha`, `stock`, `metodo`, `volumen_m3`, `densidad_t_m3`, `ton_estimadas`, `responsable`

**`jerarquia_activos.csv`**: `empresa`, `sitio`, `area`, `unidad`, `ubicacion_tecnica`, `equipo_sap`, `descripcion`

## Uso desde Colab

```python
import pandas as pd
BASE = "https://raw.githubusercontent.com/clayton-iliquin/chinalmerican/main/operacion/"
viajes = pd.read_csv(BASE + "despacho_viajes.csv")
```
