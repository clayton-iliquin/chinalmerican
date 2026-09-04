# Base de datos dummy — Minera Chinalmerican

Base SQLite con datos sintéticos de una planta concentradora de cobre.
Se usa en el **Lab 2** (consulta SQL) y en el **Lab 3** (cruce con el precio
del cobre que viene de la API del BCRP) del Módulo 2.

## Archivos

| Archivo | Qué es |
|---|---|
| `chinalmerican.db` | La base SQLite. Es el archivo que usan los alumnos. |
| `generar_chinalmerican.py` | El script que la genera. Con la misma semilla produce exactamente la misma base. |

## Las dos tablas

Ambas tienen una fila por turno y se cruzan por **`(fecha, turno)`**.
Los turnos son `A` (07–15), `B` (15–23) y `C` (23–07).

### `produccion_turno` — lo que reporta la planta

| Columna | Unidad | Nota |
|---|---|---|
| `fecha` | `YYYY-MM-DD` | |
| `turno` | A / B / C | |
| `tratamiento_ton` | toneladas | mineral tratado en el turno |
| `horas_operativas` | horas | menor a 8 cuando hubo parada no programada |
| `potencia_molino_kw` | kW | promedio del molino SAG en el turno |
| `p80_um` | micrones | granulometría del producto de molienda |

### `ensayos_laboratorio` — lo que reporta el laboratorio

| Columna | Unidad | Nota |
|---|---|---|
| `id_muestra` | texto | `M-100000`, `M-100001`, … |
| `fecha`, `turno` | | la clave de cruce |
| `ley_cabeza_cu` | % Cu | ley de alimentación |
| `ley_relave_cu` | % Cu | ley de relave |
| `ley_concentrado_cu` | % Cu | alrededor de 26 % |
| `recuperacion_pct` | % | recuperación metalúrgica del turno |

## Lo que tiene adentro

- **2 922 turnos** de producción, del **2024-01-01 al 2026-08-31**.
- **2 786 ensayos**: faltan **136 turnos a propósito**, porque el laboratorio no
  analiza todos. Ese hueco es el que los alumnos tienen que descubrir con un
  `LEFT JOIN`.
- **170 turnos con parada** no programada (`horas_operativas < 8`).
- Estacionalidad: en temporada de lluvias (dic–mar) la planta rinde algo menos,
  y el turno noche rinde algo menos que el resto.

## Por qué los números se sostienen

La recuperación no es aleatoria: se construye a partir de sus causas reales
—ley de cabeza, granulometría, horas perdidas y dureza del mineral— y recién
de ahí se despeja la ley de relave con la fórmula de dos productos:

```
R = k(f − t) / (f(k − t))        →        t = k·f·(1 − R) / (k − R·f)
```

Dos consecuencias útiles:

1. Las tres leyes son **metalúrgicamente consistentes** entre sí. Un alumno que
   verifique la fórmula obtiene el mismo número (diferencia máxima: 0.03 pp).
2. Una regresión lineal con `ley_cabeza_cu`, `p80_um` y `horas_operativas`
   alcanza **R² ≈ 0.74**. Hay señal real que un modelo puede encontrar, pero no
   es un ejercicio trucado — sirve para reusar esta misma base en el módulo de
   modelos predictivos.

Detalle interesante para la clase: la variable más predictiva **no** es la ley
de cabeza (correlación 0.18) sino el **P80** (−0.75). La respuesta intuitiva no
siempre es la correcta.

## Cómo se usa

```python
import sqlite3, pandas as pd

con = sqlite3.connect("chinalmerican.db")

pd.read_sql("""
    SELECT p.fecha, p.turno, p.tratamiento_ton, p.p80_um,
           e.ley_cabeza_cu, e.recuperacion_pct
    FROM produccion_turno p
    LEFT JOIN ensayos_laboratorio e
           ON p.fecha = e.fecha AND p.turno = e.turno
    WHERE p.fecha >= '2026-06-01'
""", con)
```

Desde Colab, los alumnos la descargan así:

```python
import urllib.request
urllib.request.urlretrieve(
    "https://raw.githubusercontent.com/clayton-iliquin/chinalmerican/main/chinalmerican.db",
    "chinalmerican.db")
```

El archivo pesa **496 KB**, así que la descarga es instantánea.

## Regenerarla

```bash
python generar_chinalmerican.py
```

Requiere `numpy` y `pandas`. La semilla está fija en el script, así que el
resultado es idéntico cada vez. Si cambias la semilla o las fechas, la base
cambia — y los notebooks que ya hayas repartido dejarán de coincidir.
