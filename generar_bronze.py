# -*- coding: utf-8 -*-
"""
Genera la capa BRONZE de Minera Chinalmerican: chinalmerican_bronze.db

Parte de chinalmerican.db (la capa curada del Modulo 2) y le devuelve la
suciedad que traia el dato original antes de ser limpiado. Es la base del
Modulo 4 (preparacion de datos).

Todas las columnas se guardan como TEXT, que es como llegan de un export de
Excel, de un historiador o de un formulario de campo:

  - coma decimal y punto de miles      -> "37.442,6"
  - sufijos de unidad                  -> "12395 kW", "87,16 %"
  - centinelas del PLC                 -> "-999"
  - categorias escritas de varias formas -> "A", "a", " A ", "Turno A"
  - fechas en dos formatos             -> "2024-01-05" y "05/01/2024"
  - vacios y textos en columnas numericas -> "", "N/A", "<0,01"
  - duplicados por re-ensayo del laboratorio
  - outliers por error de tipeo        -> 8716 en vez de 87,16
  - una columna casi vacia y una constante, para practicar el drop

La semilla esta fija: la base sucia es identica cada vez que se corre.

Uso:
    python generar_bronze.py
"""

import os
import sqlite3
import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
DB_LIMPIA = os.path.join(AQUI, "chinalmerican.db")
DB_BRONZE = os.path.join(AQUI, "chinalmerican_bronze.db")

SEED = 20260909
rng = np.random.default_rng(SEED)

# Cuanta suciedad de cada tipo
FRAC_FECHA_LATAM = 0.08      # fechas en dd/mm/yyyy
FRAC_TURNO_SUCIO = 0.22      # turno escrito de otra forma
FRAC_HORAS_VACIO = 0.015     # horas_operativas en blanco
FRAC_HORAS_NA = 0.010        # horas_operativas como "N/A"
FRAC_POTENCIA_UNIDAD = 0.040  # potencia con " kW" pegado
FRAC_POTENCIA_CENTINELA = 0.015  # potencia como -999
FRAC_RECUP_PORCENTAJE = 0.050    # recuperacion con " %" pegado
FRAC_LEY_CONC_NULA = 0.020       # ley de concentrado sin reportar
FRAC_OBSERVACION = 0.055         # turnos con observacion escrita
N_ENSAYOS_DUPLICADOS = 15        # re-ensayos del mismo turno
N_OUTLIERS_TIPEO = 4             # recuperacion mal tipeada

TIPOS_PARADA = ["Mecanica", "Electrica", "Operacional"]
PESOS_PARADA = [0.55, 0.20, 0.25]

OBSERVACIONES = [
    "cambio de guardia demorado",
    "revisar faja 3",
    "muestra tomada fuera de hora",
    "correccion manual del reporte",
    "molino con vibracion alta",
    "sin novedad",
]


# --------------------------------------------------------------------------
# Formateadores: de numero limpio a texto sucio
# --------------------------------------------------------------------------

def es_decimal(valor, decimales=2, miles=False):
    """1234.5 -> '1.234,5' (con miles) o '1234,5' (sin miles)."""
    if pd.isna(valor):
        return None
    texto = f"{valor:,.{decimales}f}" if miles else f"{valor:.{decimales}f}"
    # el formato de python usa coma para miles y punto para decimales:
    # se invierten los dos separadores
    return texto.replace(",", "@").replace(".", ",").replace("@", ".")


def sortear(n, fraccion):
    """Mascara booleana con esa fraccion de True."""
    return rng.random(n) < fraccion


# --------------------------------------------------------------------------
# Tabla 1: produccion_turno_raw
# --------------------------------------------------------------------------

def ensuciar_produccion(prod):
    n = len(prod)
    out = pd.DataFrame(index=prod.index)

    # fecha: la mayoria ISO, una parte en formato latino
    fecha_dt = pd.to_datetime(prod["fecha"])
    latam = sortear(n, FRAC_FECHA_LATAM)
    out["fecha"] = np.where(
        latam,
        fecha_dt.dt.strftime("%d/%m/%Y"),
        fecha_dt.dt.strftime("%Y-%m-%d"),
    )

    # turno: cuatro formas de escribir lo mismo
    turno = prod["turno"].to_numpy()
    variante = rng.choice([0, 1, 2, 3], size=n, p=[0.78, 0.08, 0.08, 0.06])
    out["turno"] = np.select(
        [variante == 1, variante == 2, variante == 3],
        [np.char.lower(turno.astype(str)),
         np.char.add(np.char.add(" ", turno.astype(str)), " "),
         np.char.add("Turno ", turno.astype(str))],
        default=turno,
    )

    # tratamiento: coma decimal Y punto de miles, que es la trampa fina
    out["tratamiento_ton"] = [es_decimal(v, 1, miles=True)
                              for v in prod["tratamiento_ton"]]

    # horas operativas: coma decimal, con vacios y con "N/A"
    horas = [es_decimal(v, 2) for v in prod["horas_operativas"]]
    horas = np.array(horas, dtype=object)
    horas[sortear(n, FRAC_HORAS_VACIO)] = ""
    horas[sortear(n, FRAC_HORAS_NA)] = "N/A"
    out["horas_operativas"] = horas

    # potencia: entera, a veces con unidad pegada, a veces con el centinela
    pot = prod["potencia_molino_kw"].astype(int).astype(str).to_numpy(dtype=object)
    con_unidad = sortear(n, FRAC_POTENCIA_UNIDAD)
    pot[con_unidad] = [f"{v} kW" for v in pot[con_unidad]]
    pot[sortear(n, FRAC_POTENCIA_CENTINELA)] = "-999"
    out["potencia_molino_kw"] = pot

    # p80: limpio a proposito, con punto decimal.
    # Si alguien le aplica la receta del tratamiento ("quitar puntos"),
    # 165.1 se convierte en 1651. Ese es el error que hay que ver en clase.
    out["p80_um"] = prod["p80_um"].map(lambda v: f"{v:.1f}")

    # columna casi vacia: se bota
    obs = np.array([""] * n, dtype=object)
    hay_obs = sortear(n, FRAC_OBSERVACION)
    obs[hay_obs] = rng.choice(OBSERVACIONES, size=hay_obs.sum())
    out["observacion"] = obs

    # columna constante: tampoco aporta nada
    out["origen_reporte"] = "PLANTA_CONCENTRADORA_01"

    return out


# --------------------------------------------------------------------------
# Tabla 2: ensayos_laboratorio_raw
# --------------------------------------------------------------------------

def ensuciar_ensayos(ens):
    n = len(ens)
    out = pd.DataFrame(index=ens.index)

    out["id_muestra"] = ens["id_muestra"]
    out["fecha"] = ens["fecha"]          # el laboratorio si respeta el formato
    out["turno"] = ens["turno"]

    # leyes con coma decimal
    out["ley_cabeza_cu"] = [es_decimal(v, 3) for v in ens["ley_cabeza_cu"]]
    out["ley_relave_cu"] = [es_decimal(v, 4) for v in ens["ley_relave_cu"]]

    # ley de concentrado: a veces el laboratorio no la reporta
    conc = np.array([es_decimal(v, 2) for v in ens["ley_concentrado_cu"]],
                    dtype=object)
    conc[sortear(n, FRAC_LEY_CONC_NULA)] = None
    out["ley_concentrado_cu"] = conc

    # recuperacion: coma decimal, a veces con el simbolo de porcentaje
    recup = np.array([es_decimal(v, 2) for v in ens["recuperacion_pct"]],
                     dtype=object)
    con_simbolo = sortear(n, FRAC_RECUP_PORCENTAJE)
    recup[con_simbolo] = [f"{v} %" for v in recup[con_simbolo]]

    # outliers de tipeo: se comieron la coma -> 87,16 quedo como 8716
    pos_tipeo = rng.choice(n, size=N_OUTLIERS_TIPEO, replace=False)
    for i in pos_tipeo:
        recup[i] = str(int(round(ens["recuperacion_pct"].iloc[i] * 100)))
    out["recuperacion_pct"] = recup

    # re-ensayos: el mismo (fecha, turno) analizado dos veces, con otro id
    # y un valor ligeramente distinto. Esto es lo que rompe el merge.
    pos_dup = rng.choice(n, size=N_ENSAYOS_DUPLICADOS, replace=False)
    dups = out.iloc[pos_dup].copy()
    dups["id_muestra"] = ["R-" + str(900000 + i) for i in range(len(dups))]
    base = ens.iloc[pos_dup]
    dups["ley_cabeza_cu"] = [es_decimal(v, 3)
                             for v in base["ley_cabeza_cu"] + rng.normal(0, 0.004, len(dups))]
    dups["recuperacion_pct"] = [es_decimal(v, 2)
                                for v in base["recuperacion_pct"] + rng.normal(0, 0.25, len(dups))]

    out = pd.concat([out, dups], ignore_index=True)
    return out.sort_values(["fecha", "turno"]).reset_index(drop=True)


# --------------------------------------------------------------------------
# Tabla 3: mantenimiento_molino
# --------------------------------------------------------------------------

def generar_mantenimiento(prod):
    """Una fila solo cuando hubo parada. El resto de turnos no existe aqui:
    el NaN del LEFT JOIN significa 'no hubo parada', no 'falta el dato'."""
    paradas = prod[prod["horas_operativas"] < 8.0].copy()
    n = len(paradas)

    tipo = rng.choice(TIPOS_PARADA, size=n, p=PESOS_PARADA)
    # el que llena el formulario no siempre escribe igual
    estilo = rng.choice([0, 1, 2], size=n, p=[0.70, 0.18, 0.12])
    tipo = np.where(estilo == 1, np.char.upper(tipo.astype(str)),
                    np.where(estilo == 2, np.char.lower(tipo.astype(str)), tipo))

    duracion = (8.0 - paradas["horas_operativas"]).to_numpy()

    return pd.DataFrame({
        "fecha": paradas["fecha"].to_numpy(),
        "turno": paradas["turno"].to_numpy(),
        "tipo_parada": tipo,
        "duracion_h": [es_decimal(v, 2) for v in duracion],
        "responsable": rng.choice(["Mantenimiento", "Operaciones"], size=n,
                                  p=[0.75, 0.25]),
    })


# --------------------------------------------------------------------------

def main():
    if not os.path.exists(DB_LIMPIA):
        raise SystemExit(
            f"No encuentro {DB_LIMPIA}. Corre antes generar_chinalmerican.py")

    con_limpia = sqlite3.connect(DB_LIMPIA)
    prod = pd.read_sql("SELECT * FROM produccion_turno ORDER BY fecha, turno",
                       con_limpia)
    ens = pd.read_sql("SELECT * FROM ensayos_laboratorio ORDER BY fecha, turno",
                      con_limpia)
    con_limpia.close()

    prod_raw = ensuciar_produccion(prod)
    ens_raw = ensuciar_ensayos(ens)
    mant = generar_mantenimiento(prod)

    if os.path.exists(DB_BRONZE):
        os.remove(DB_BRONZE)

    con = sqlite3.connect(DB_BRONZE)
    con.executescript("""
        -- Capa bronze: todo llega como texto, sin validar.
        CREATE TABLE produccion_turno_raw (
            fecha              TEXT,
            turno              TEXT,
            tratamiento_ton    TEXT,
            horas_operativas   TEXT,
            potencia_molino_kw TEXT,
            p80_um             TEXT,
            observacion        TEXT,
            origen_reporte     TEXT
        );

        CREATE TABLE ensayos_laboratorio_raw (
            id_muestra         TEXT,
            fecha              TEXT,
            turno              TEXT,
            ley_cabeza_cu      TEXT,
            ley_relave_cu      TEXT,
            ley_concentrado_cu TEXT,
            recuperacion_pct   TEXT
        );

        CREATE TABLE mantenimiento_molino (
            fecha       TEXT,
            turno       TEXT,
            tipo_parada TEXT,
            duracion_h  TEXT,
            responsable TEXT
        );
    """)

    prod_raw.to_sql("produccion_turno_raw", con, if_exists="append", index=False)
    ens_raw.to_sql("ensayos_laboratorio_raw", con, if_exists="append", index=False)
    mant.to_sql("mantenimiento_molino", con, if_exists="append", index=False)
    con.commit()

    print("Base bronze generada:", DB_BRONZE)
    print("  produccion_turno_raw    :", len(prod_raw), "filas")
    print("  ensayos_laboratorio_raw :", len(ens_raw), "filas",
          f"({N_ENSAYOS_DUPLICADOS} re-ensayos duplicados)")
    print("  mantenimiento_molino    :", len(mant), "filas")
    print()
    print(pd.read_sql("SELECT * FROM produccion_turno_raw LIMIT 6",
                      con).to_string(index=False))
    con.close()


if __name__ == "__main__":
    main()
