# Chinalmerican Operación: agosto 2026

Datos **sintéticos** de Minera Chinalmerican: lo que entrega cada sistema de la operación durante agosto de 2026 (del 01-08 07:00 al 01-09 07:00). Material del curso *Arquitectura y Gobierno de Datos en Minería* (CODEa UNI).

Cada fuente se consulta por el canal por el que se consultaría en una operación: base de datos, API o archivo. No están limpias ni conciliadas entre sí.

## Fuentes

| Fuente | Sistema | Dueño | Canal |
|---|---|---|---|
| `despacho.db` | Despacho (FMS) | Operaciones Mina | SQL |
| `../chinalmerican.db` | Planta y laboratorio | Planta | SQL |
| `api/historiador/v1/` | Historiador de planta | Control de procesos | API REST (JSON) |
| `sap_pm_ordenes.csv` | SAP PM | Mantenimiento | Export de SAP |
| `plan_mensual.xlsx` | Planeamiento | Planeamiento | Excel |
| `topografia_stock.csv` | Topografía | Topografía Mina | Archivo |
| `jerarquia_activos.csv` | Jerarquía de activos | | Archivo |

## Despacho: `despacho.db`

| Tabla | Contenido |
|---|---|
| `equipos` | Catálogo de equipos del FMS: `equipo`, `tipo`, `modelo`, `factor_carga_t`, `flota` |
| `viajes` | Un registro por viaje: `id_viaje`, `inicio_carga`, `fin_descarga`, `fecha_turno`, `turno`, `camion`, `pala`, `origen`, `destino`, `material`, `ton_nominal`, `ley_control_cu` |
| `estados` | Cambios de estado de cada camión: `equipo`, `estado`, `inicio`, `fin`, `motivo` |

```python
import sqlite3, urllib.request, pandas as pd
urllib.request.urlretrieve(
    "https://raw.githubusercontent.com/clayton-iliquin/chinalmerican/main/operacion/despacho.db",
    "despacho.db")
con = sqlite3.connect("despacho.db")
pd.read_sql("SELECT * FROM viajes LIMIT 5", con)
```

## Historiador: API REST

Respuestas JSON con la forma de una API de historiador. Hora local de Perú (UTC−05:00).

| Recurso | Devuelve |
|---|---|
| `api/historiador/v1/tags.json` | Lista de tags: nombre, descripción, unidad, ruta en la jerarquía, rango |
| `api/historiador/v1/streams/{tag}/recorded/{yyyy-mm-dd}.json` | Valores registrados del tag en ese día, con `Timestamp`, `Value` y `Good` |

Cada respuesta diaria trae en `Links` la dirección del día anterior y del siguiente.

```python
import requests, pandas as pd
API = "https://raw.githubusercontent.com/clayton-iliquin/chinalmerican/main/operacion/api/historiador/v1"
r = requests.get(f"{API}/streams/CV001_WIT/recorded/2026-08-05.json")
pd.DataFrame(r.json()["Items"])
```

## Archivos

**`sap_pm_ordenes.csv`**: export de órdenes de mantenimiento. `Orden`, `Clase de orden`, `Equipo`, `Denominación equipo`, `Ubicación técnica`, `Texto breve`, `Inicio avería`, `Hora inicio`, `Fin avería`, `Hora fin`, `Duración parada`

**`topografia_stock.csv`**: `fecha`, `stock`, `metodo`, `volumen_m3`, `densidad_t_m3`, `ton_estimadas`, `responsable`

**`jerarquia_activos.csv`**: `empresa`, `sitio`, `area`, `unidad`, `ubicacion_tecnica`, `equipo_sap`, `descripcion`

## Fuente externa: precios de metales

La API pública del BCRP entrega las cotizaciones diarias. No requiere registro.

| Código | Serie |
|---|---|
| `PD04701XD` | Cobre, Londres (cUS$/lb) |
| `PD04702XD` | Plata, H. Harman (US$/oz troy) |
| `PD04703XD` | Zinc, Londres (cUS$/lb) |
| `PD04704XD` | Oro, Londres (US$/oz troy) |

Los códigos se separan con guion; cada código pedido es una serie.

```
https://estadisticas.bcrp.gob.pe/estadisticas/series/api/PD04701XD-PD04702XD-PD04703XD-PD04704XD/json/2026-08-01/2026-08-31/esp
```
