# Rodamientos IMS — ensayo 2 (datos reales, resumidos)

Vibración de 4 rodamientos montados en un mismo eje, registrada hasta que uno de ellos falla.
Datos reales del ensayo 2 del *IMS Bearing Data Set*, resumidos a una tabla chica para clase.

## El equipo

- Eje con 4 rodamientos Rexnord ZA-2115 de doble hilera, girando a 2 000 rpm constantes
  (motor AC acoplado por correas), con 6 000 lb de carga radial. Lubricación forzada.
- Un acelerómetro en la carcasa de cada rodamiento.
- Ensayo 2: del 12-feb-2004 10:32 al 19-feb-2004 06:22. Al final, **falla de pista exterior
  en el rodamiento 1**.

## Archivos

| Archivo | Qué es |
|---|---|
| `rodamientos_ims_t2.csv` | 984 registros (uno cada 10 min) × 5 columnas |
| `preparar_dataset.py` | Arma el CSV desde los archivos crudos (1 GB). No hace falta correrlo en clase |

## Columnas

| Columna | Nota |
|---|---|
| `fecha_hora` | inicio del registro |
| `r1_rms` … `r4_rms` | RMS de la vibración de 1 s de cada rodamiento (salida del acelerómetro; el readme original no indica la unidad) |

Los dos últimos registros (19-feb 06:12 y 06:22) tienen RMS cercano a cero: el equipo ya estaba detenido.

## Fuente y cita

J. Lee, H. Qiu, G. Yu, J. Lin y Rexnord Technical Services (2007). *Bearing Data Set*.
IMS, University of Cincinnati. NASA Prognostics Data Repository, NASA Ames Research Center.

Paper de referencia: H. Qiu, J. Lee, J. Lin (2006). Wavelet filter-based weak signature
detection method and its application on rolling element bearing prognostics.
*Journal of Sound and Vibration* 289, 1066–1090.

Descarga del crudo: <https://phm-datasets.s3.amazonaws.com/NASA/4.+Bearings.zip>
(mirror de la PHM Society del repositorio de la NASA).

Los datos son de IMS / NASA; la licencia MIT de este repositorio no los cubre. Aquí solo se
publica un resumen (RMS por registro) para uso docente, con su cita.

## Uso

```python
import pandas as pd
url = "https://raw.githubusercontent.com/clayton-iliquin/chinalmerican/main/rodamientos_ims/rodamientos_ims_t2.csv"
rod = pd.read_csv(url, parse_dates=["fecha_hora"])
```

Material del curso *Data Science for Mining* (CODEa UNI).
