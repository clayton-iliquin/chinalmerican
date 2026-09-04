# -*- coding: utf-8 -*-
"""
Genera la base de datos dummy de Minera Chinalmerican.

Dos tablas, por turno:
  - produccion_turno     : lo que reporta la planta (tonelaje, horas, potencia, P80)
  - ensayos_laboratorio  : lo que reporta el laboratorio (leyes y recuperacion)

Se cruzan por (fecha, turno). El laboratorio no analiza todos los turnos,
asi que faltan filas a proposito: ese hueco es parte del ejercicio.

Los datos son sinteticos pero internamente consistentes: la recuperacion se
construye a partir de sus causas fisicas (ley de cabeza, granulometria,
estabilidad de la operacion) y de ahi se despeja la ley de relave con la
formula de dos productos. Asi un modelo predictivo entrenado sobre esta base
encuentra senal real, no ruido.
"""

import os
import sqlite3
import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(AQUI, "chinalmerican.db")

FECHA_INICIO = "2024-01-01"
FECHA_FIN = "2026-08-31"
TURNOS = ["A", "B", "C"]          # A 07-15, B 15-23, C 23-07
SEED = 20260903

# Parametros de la operacion
TON_HORA_NOMINAL = 4800.0         # t/h de tratamiento
POTENCIA_NOMINAL = 12400.0        # kW del molino SAG
P80_NOMINAL = 165.0               # micrones
LEY_CABEZA_MEDIA = 0.55           # % Cu
LEY_CONCENTRADO = 26.0            # % Cu
RECUP_BASE = 87.5                 # % a condiciones nominales

FRAC_SIN_ENSAYO = 0.045           # turnos que el laboratorio no analizo
FRAC_PARADA = 0.06                # turnos con parada no programada

rng = np.random.default_rng(SEED)


def construir_turnos():
    """Una fila por turno entre las fechas de inicio y fin."""
    fechas = pd.date_range(FECHA_INICIO, FECHA_FIN, freq="D")
    df = pd.DataFrame(
        [(f, t) for f in fechas for t in TURNOS], columns=["fecha", "turno"]
    )
    df["mes"] = df["fecha"].dt.month
    df["dia_del_anio"] = df["fecha"].dt.dayofyear
    return df


def generar_produccion(df):
    n = len(df)

    # Temporada de lluvias (dic-mar): mineral mas humedo, planta rinde menos
    lluvias = df["mes"].isin([12, 1, 2, 3]).to_numpy()
    factor_lluvia = np.where(lluvias, 0.965, 1.0)

    # El turno C (noche) rinde algo menos: menos personal de apoyo
    factor_turno = np.where(df["turno"].to_numpy() == "C", 0.975, 1.0)

    # Paradas no programadas
    hay_parada = rng.random(n) < FRAC_PARADA
    horas_perdidas = np.where(hay_parada, rng.gamma(2.0, 0.9, n).clip(0.2, 7.0), 0.0)
    horas_operativas = (8.0 - horas_perdidas).round(2)

    # Granulometria: peor cuando el mineral es mas duro y en lluvias
    dureza = rng.normal(0, 1, n) + 0.35 * np.sin(2 * np.pi * df["dia_del_anio"] / 365.0)
    p80 = P80_NOMINAL + 11.0 * dureza + rng.normal(0, 4.5, n)
    p80 = p80.clip(120, 240).round(1)

    # Potencia: sube con la dureza, cae si la planta estuvo parada
    potencia = (
        POTENCIA_NOMINAL
        + 420.0 * dureza
        + rng.normal(0, 180, n)
        - 260.0 * horas_perdidas
    )
    potencia = potencia.clip(6500, 15500).round(0)

    # Tonelaje tratado
    ton_hora = TON_HORA_NOMINAL * factor_lluvia * factor_turno * (
        1.0 - 0.030 * dureza
    ) + rng.normal(0, 95, n)
    tratamiento = (ton_hora * horas_operativas).clip(0, None).round(1)

    prod = pd.DataFrame({
        "fecha": df["fecha"].dt.strftime("%Y-%m-%d"),
        "turno": df["turno"],
        "tratamiento_ton": tratamiento,
        "horas_operativas": horas_operativas,
        "potencia_molino_kw": potencia,
        "p80_um": p80,
    })
    return prod, dureza, horas_perdidas, p80


def generar_ensayos(df, dureza, horas_perdidas, p80):
    n = len(df)

    # Ley de cabeza: baja lentamente con los anios y oscila por zona del tajo
    t = np.arange(n) / n
    ley_cabeza = (
        LEY_CABEZA_MEDIA
        - 0.045 * t
        + 0.035 * np.sin(2 * np.pi * df["dia_del_anio"].to_numpy() / 365.0)
        + rng.normal(0, 0.035, n)
    )
    ley_cabeza = ley_cabeza.clip(0.32, 0.86)

    # Recuperacion a partir de sus causas, no al azar
    recuperacion = (
        RECUP_BASE
        + 6.2 * (ley_cabeza - LEY_CABEZA_MEDIA)      # mejor ley, mejor recuperacion
        - 0.052 * (p80 - P80_NOMINAL)                # mas grueso, peor recuperacion
        - 0.75 * horas_perdidas                      # arranques y paradas cuestan
        - 0.55 * np.maximum(dureza, 0)               # mineral duro es mas dificil
        + rng.normal(0, 0.55, n)
    )
    recuperacion = recuperacion.clip(72.0, 94.5)

    # Ley de relave despejada de la formula de dos productos:
    #   R = k(f - t) / (f(k - t))   ->   t = k*f*(1 - R) / (k - R*f)
    f = ley_cabeza
    k = LEY_CONCENTRADO
    R = recuperacion / 100.0
    ley_relave = (k * f * (1 - R)) / (k - R * f)

    ens = pd.DataFrame({
        "id_muestra": ["M-" + str(100000 + i) for i in range(n)],
        "fecha": df["fecha"].dt.strftime("%Y-%m-%d"),
        "turno": df["turno"],
        "ley_cabeza_cu": ley_cabeza.round(3),
        "ley_relave_cu": ley_relave.round(4),
        "ley_concentrado_cu": np.round(
            LEY_CONCENTRADO + rng.normal(0, 0.7, n), 2
        ),
        "recuperacion_pct": recuperacion.round(2),
    })

    # El laboratorio no analiza todos los turnos: esas filas no existen
    analizado = rng.random(n) >= FRAC_SIN_ENSAYO
    return ens[analizado].reset_index(drop=True)


def main():
    df = construir_turnos()
    prod, dureza, horas_perdidas, p80 = generar_produccion(df)
    ens = generar_ensayos(df, dureza, horas_perdidas, p80)

    if os.path.exists(DB):
        os.remove(DB)

    con = sqlite3.connect(DB)
    con.executescript("""
        CREATE TABLE produccion_turno (
            fecha              TEXT    NOT NULL,
            turno              TEXT    NOT NULL,
            tratamiento_ton    REAL,
            horas_operativas   REAL,
            potencia_molino_kw REAL,
            p80_um             REAL,
            PRIMARY KEY (fecha, turno)
        );

        CREATE TABLE ensayos_laboratorio (
            id_muestra         TEXT    PRIMARY KEY,
            fecha              TEXT    NOT NULL,
            turno              TEXT    NOT NULL,
            ley_cabeza_cu      REAL,
            ley_relave_cu      REAL,
            ley_concentrado_cu REAL,
            recuperacion_pct   REAL
        );

        CREATE INDEX idx_ensayos_fecha_turno ON ensayos_laboratorio (fecha, turno);
    """)

    prod.to_sql("produccion_turno", con, if_exists="append", index=False)
    ens.to_sql("ensayos_laboratorio", con, if_exists="append", index=False)
    con.commit()

    # Resumen
    print("Base generada:", DB)
    print("  produccion_turno    :", len(prod), "filas")
    print("  ensayos_laboratorio :", len(ens), "filas",
          "(faltan", len(prod) - len(ens), "turnos sin analizar)")
    print("  periodo             :", prod["fecha"].min(), "->", prod["fecha"].max())
    print()
    print(pd.read_sql("""
        SELECT p.fecha, p.turno, p.tratamiento_ton, p.horas_operativas,
               p.p80_um, e.ley_cabeza_cu, e.recuperacion_pct
        FROM produccion_turno p
        LEFT JOIN ensayos_laboratorio e
               ON p.fecha = e.fecha AND p.turno = e.turno
        ORDER BY p.fecha, p.turno
        LIMIT 8
    """, con).to_string(index=False))
    con.close()


if __name__ == "__main__":
    main()
