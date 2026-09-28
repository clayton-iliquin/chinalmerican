# Diccionario de datos

Llave común: `fecha` (`yyyy-mm-dd`) + `turno` (A 07–15 · B 15–23 · C 23–07).

## control_leyes.csv — Geología / Control de leyes

| Columna | Unidad | Descripción | Disponible |
|---|---|---|---|
| zona | — | Zona dominante del mineral alimentado | Antes del turno |
| ley_control_cu | % Cu | Ley estimada con pozos de voladura | Antes del turno |

## mantenimiento_prog.csv — Mantenimiento

Solo turnos con trabajo programado.

| Columna | Unidad | Descripción | Disponible |
|---|---|---|---|
| tipo_trabajo | — | Trabajo planificado | Antes del turno |
| horas_programadas | h | Horas de detención planificada | Antes del turno |

## dcs_planta.csv — Sala de control

| Columna | Unidad | Descripción | Disponible |
|---|---|---|---|
| tratamiento_ton | t secas | Mineral tratado en el turno | Cierre del turno |
| potencia_molino_kw | kW | Potencia media del molino SAG | Cierre del turno |
| p80_um | µm | P80 del producto de molienda | Cierre del turno |
| ton_concentrado_filtro | t | Concentrado filtrado atribuido al turno | Se consolida al día siguiente |

## paradas.csv — Bitácora de operaciones

Solo turnos con parada no programada.

| Columna | Unidad | Descripción | Disponible |
|---|---|---|---|
| tipo_parada | — | Causa | Cierre del turno |
| duracion_h | h | Horas detenidas | Cierre del turno |

## laboratorio.csv — Laboratorio químico

Solo historia (nov-2022 a oct-2023).

| Columna | Unidad | Descripción | Disponible |
|---|---|---|---|
| id_muestra | — | Código del compósito | Horas después del cierre |
| ley_cabeza_cu | % Cu | Ley de cabeza | Horas después del cierre |
| ley_concentrado_cu | % Cu | Ley de concentrado | Horas después del cierre |
| ley_relave_cu | % Cu | Ley de relave | Horas después del cierre |
| recuperacion_pct | % | Recuperación metalúrgica | Horas después del cierre |
| cobre_fino_t | t | Cobre fino del turno (objetivo) | Horas después del cierre |

## turnos_a_estimar.csv

`fecha`, `turno` de los turnos a predecir: nov y dic 2023.
