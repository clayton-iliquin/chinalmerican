# Geomet Pórfido — campaña de sondajes (dataset sintético)

Dataset **sintético** para practicar clasificación con datos de geología y geometalurgia.
Simula una campaña de 60 sondajes verticales en un pórfido de cobre ficticio. Cada fila es un
compósito de 10 m con su logueo, su química multielemento y la alteración registrada por el geólogo.

Las relaciones siguen la lógica general del zonamiento de alteración en pórfidos: núcleo potásico,
halo fílico, alteración argílica en la parte alta del sistema y propilítica en la periferia.
**Los valores no provienen de ningún yacimiento real** y no deben usarse para conclusiones técnicas.

## Archivos

| Archivo | Qué es |
|---|---|
| `geomet_porfido.csv` | El dataset: 2 694 compósitos, 22 columnas |
| `generar_dataset.py` | El script que lo genera. Con la misma semilla produce el mismo archivo |

## Columnas

| Columna | Unidad | Nota |
|---|---|---|
| `sondaje` | texto | `DDH-001` … `DDH-060` |
| `desde_m`, `hasta_m` | m | tramo del compósito, medido desde el collar |
| `este`, `norte`, `cota` | m | coordenadas del centro del compósito |
| `litologia` | categoría | `porfido_dacitico`, `andesita`, `brecha`, `diorita` |
| `zona_mineral` | categoría | `lixiviado`, `oxidos`, `enriquecimiento`, `primario` |
| `Cu_pct`, `Fe_pct`, `S_pct`, `K_pct`, `Na_pct`, `Ca_pct`, `Mg_pct`, `Al_pct` | % | química de roca total |
| `Mo_ppm` | ppm | molibdeno |
| `As_ppm` | ppm | arsénico. Bajo el límite de detección se reporta como texto `"<10"` |
| `rqd_pct` | % | RQD del tramo |
| `bwi_kwh_t` | kWh/t | Bond Work Index. Solo para ~14 % de los compósitos; vacío en el resto |
| `rec_cu_pct` | % | recuperación de Cu en prueba de flotación. Mismos compósitos que el BWi |
| `alteracion` | categoría | `potasica`, `filica`, `argilica`, `propilitica` |

## Uso

```python
import pandas as pd
url = "https://raw.githubusercontent.com/clayton-iliquin/chinalmerican/main/geomet_porfido/geomet_porfido.csv"
df = pd.read_csv(url)
```

Material del curso *Data Science for Mining* (CODEa UNI).
