# Base de datos dummy — Minera Chinalmerican

Base SQLite con datos sintéticos de una planta concentradora de cobre.
Se usa en el **Lab 2** (consulta SQL) y en el **Lab 3** (cruce con el precio
del cobre que viene de la API del BCRP) del Módulo 2.

## Datasets en este repo

Todos son **sintéticos**, salvo `rodamientos_ims/` (datos reales de un ensayo de laboratorio), y se usan como material de práctica.

| Dónde | Qué es |
|---|---|
| `chinalmerican.db` | Base SQLite curada de la planta concentradora (se describe abajo). |
| `chinalmerican_bronze.db` | La misma base antes de limpiar, para el Módulo 4 (ver [Capa bronze](#capa-bronze--chinalmerican_bronzedb)). |
| [`reto/`](reto/) | Proyecto integrador: CSV de varias áreas de la planta, memo, diccionario de datos y calificador. |
| [`geomet_porfido/`](geomet_porfido/README.md) | Campaña de sondajes en un pórfido de cobre ficticio: 2 694 compósitos con logueo, química y alteración. Para practicar clasificación. |
| [`rodamientos_ims/`](rodamientos_ims/README.md) | Vibración real (RMS cada 10 min) de 4 rodamientos hasta la falla de uno, del *IMS Bearing Data Set* (NASA). Para practicar detección de anomalías. |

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

---

# Capa bronze — `chinalmerican_bronze.db`

La base de arriba es la capa **curada**: tipos correctos, sin nulos, sin
duplicados. Así casi nunca llega el dato.

`chinalmerican_bronze.db` es la misma información **antes** de ser limpiada, y
es la que se usa en el **Módulo 4 (preparación de datos)**. Se genera con
`generar_bronze.py`, que parte de la base curada y le devuelve la suciedad.
Semilla fija: el resultado es idéntico cada vez.

## Las tres tablas

Todas las columnas son `TEXT`, como en cualquier export de Excel o de un
historiador.

### `produccion_turno_raw` — 2 922 filas

| Columna | Cómo llega |
|---|---|
| `fecha` | `2024-01-05` y, en 231 filas, `05/01/2024` |
| `turno` | `A`, `a`, `" A "`, `Turno A` — 12 variantes para 3 turnos |
| `tratamiento_ton` | coma decimal **y** punto de miles: `"37.442,6"` |
| `horas_operativas` | coma decimal, 42 vacías y 23 con `"N/A"` |
| `potencia_molino_kw` | 94 con `" kW"` pegado, 41 con el centinela `-999` |
| `p80_um` | limpio, con punto decimal — a propósito |
| `observacion` | 94 % vacía, texto libre |
| `origen_reporte` | constante |

Las dos últimas están para practicar el `drop`. Y `p80_um` es una trampa: si se
le aplica la misma receta que a `tratamiento_ton` (quitar los puntos), `165.1`
se convierte en `1651`.

### `ensayos_laboratorio_raw` — 2 801 filas

| Columna | Cómo llega |
|---|---|
| `ley_cabeza_cu`, `ley_relave_cu` | coma decimal |
| `ley_concentrado_cu` | coma decimal, 60 nulos reales |
| `recuperacion_pct` | coma decimal, 158 con `" %"` pegado |

Además:

- **15 re-ensayos**: el mismo `(fecha, turno)` analizado dos veces, con otro
  `id_muestra` y un valor ligeramente distinto. Un `merge` descuidado devuelve
  2 937 filas en vez de 2 922, y `validate="one_to_one"` lanza `MergeError`.
- **4 outliers de tipeo**: se comieron la coma, así que `87,16` quedó como
  `8716`. Sobreviven a cualquier conversión de tipo — solo los caza una regla de
  dominio (`0 < recuperación < 100`).

### `mantenimiento_molino` — 170 filas

`fecha`, `turno`, `tipo_parada` (Mecánica / Eléctrica / Operacional, escrita en
tres estilos de mayúsculas), `duracion_h`, `responsable`.

Solo existe la fila **cuando hubo parada**. Por eso el `NaN` del `LEFT JOIN`
significa *"no hubo parada"*, no *"falta el dato"*: se rellena con
`"Sin parada"` y `0`, no se imputa.

## La trampa de las fechas

En pandas 3.x, `pd.to_datetime(col, format="mixed", dayfirst=True)` interpreta
`"2024-01-05"` como **1 de mayo**. Corrompe en silencio el 92 % de las filas. La
forma segura es declarar los dos formatos:

```python
f = pd.to_datetime(col, format="%Y-%m-%d", errors="coerce")
f = f.fillna(pd.to_datetime(col, format="%d/%m/%Y", errors="coerce"))
```

## Verificación

Después de limpiarla, la bronze reproduce **exactamente** la base curada en
todas las columnas numéricas. Los únicos huecos son los que se sembraron a
propósito (65 horas, 41 potencias, 140 turnos sin ensayo válido).

Con el dataset ya preparado, una regresión lineal da **R² test ≈ 0.75**, igual
que con la base limpia: la suciedad no destruye la señal, solo hay que quitarla.

## Regenerarla

```bash
python generar_bronze.py     # requiere chinalmerican.db en la misma carpeta
```
