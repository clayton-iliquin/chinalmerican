"""Genera geomet_porfido.csv: campaña de sondajes ficticia en un pórfido de cobre.

Dataset SINTÉTICO para docencia. Las relaciones siguen la lógica general del zonamiento
de alteración en pórfidos (núcleo potásico, halo fílico, argílica en la parte alta,
propilítica en la periferia), pero los valores no provienen de ningún yacimiento real.

Una fila = un compósito de 10 m de un sondaje vertical.
"""
import numpy as np
import pandas as pd

SEED = 20261030
rng = np.random.default_rng(SEED)

N_SONDAJES = 60
LARGO_COMPOSITO = 10.0
COTA_COLLAR = 4200.0
CLASES = ["potasica", "filica", "argilica", "propilitica"]

# Firma química media de cada alteración (roca total)
#              K_pct Na_pct Ca_pct Mg_pct Al_pct Fe_pct S_pct  Cu_pct Mo_ppm As_ppm
FIRMA = {
    "potasica":    [4.2,  1.9,   1.4,   1.2,   7.4,   4.0,   1.0,   0.62,  140,   4],
    "filica":      [3.0,  0.35,  0.4,   0.45,  7.6,   4.4,   3.2,   0.38,  80,    55],
    "argilica":    [1.1,  0.22,  0.25,  0.35,  8.4,   2.2,   1.3,   0.15,  30,    70],
    "propilitica": [1.6,  2.6,   3.8,   2.0,   7.2,   4.1,   0.5,   0.06,  2.5,   3],
}
ELEMENTOS = ["K_pct", "Na_pct", "Ca_pct", "Mg_pct", "Al_pct", "Fe_pct", "S_pct", "Cu_pct", "Mo_ppm", "As_ppm"]

# Factores por litología (multiplican la firma)
LITO = {
    "porfido_dacitico": dict(K_pct=1.08, Na_pct=1.10, Mg_pct=0.80, Ca_pct=0.85, Cu_pct=1.10),
    "andesita":         dict(K_pct=0.90, Mg_pct=1.25, Ca_pct=1.15, Fe_pct=1.10, Cu_pct=0.85),
    "brecha":           dict(S_pct=1.30, Cu_pct=1.35, As_ppm=1.30, Mo_ppm=1.20),
    "diorita":          dict(Ca_pct=1.20, Mg_pct=1.20, Na_pct=1.05, K_pct=0.90),
}
# Factores por zona mineral (perfil de oxidación y enriquecimiento)
ZONA = {
    "lixiviado":      dict(Cu_pct=0.25, S_pct=0.15, Fe_pct=0.85, Mo_ppm=0.70),
    "oxidos":         dict(Cu_pct=0.80, S_pct=0.40),
    "enriquecimiento": dict(Cu_pct=1.80, S_pct=1.05),
    "primario":       dict(),
}
# Contexto geometalúrgico (solo para algunos compósitos)
BWI = {"potasica": 14.6, "filica": 12.6, "argilica": 9.4, "propilitica": 13.2}       # kWh/t
REC = {"potasica": 90.0, "filica": 86.0, "argilica": 78.5, "propilitica": 83.0}      # % Cu
RQD = {"potasica": 80, "filica": 62, "argilica": 34, "propilitica": 72}              # %
LD = {"Mo_ppm": 2, "As_ppm": 10}                                                    # límite de detección


def ruido_suave(n, escala, ventana=5):
    """Ruido correlacionado a lo largo del sondaje (las alteraciones vienen en tramos)."""
    w = rng.normal(0, 1, n + ventana)
    s = np.convolve(w, np.ones(ventana) / np.sqrt(ventana), mode="valid")[:n]
    return escala * s


def generar():
    filas = []
    for h in range(N_SONDAJES):
        # Collar dentro de un radio de 780 m alrededor del centro del pórfido
        ang = rng.uniform(0, 2 * np.pi)
        rad = 780 * np.sqrt(rng.uniform(0, 1))
        este, norte = 500000 + rad * np.cos(ang), 8650000 + rad * np.sin(ang)
        prof_total = rng.choice(np.arange(300, 610, 10))
        n = int(prof_total / LARGO_COMPOSITO)
        desde = np.arange(n) * LARGO_COMPOSITO
        prof = desde + LARGO_COMPOSITO / 2

        # Espesor del perfil supérgeno varía por sondaje
        b_lix = rng.uniform(30, 80)
        b_oxi = b_lix + rng.uniform(30, 70)
        b_enr = b_oxi + rng.uniform(50, 120)

        r = rad
        # Puntajes de cada alteración según posición (zonamiento) + ruido en tramos
        s_pot = 2.2 - r / 230 + (prof - 260) / 170 + ruido_suave(n, 0.55)
        s_fil = 1.6 - np.abs(r - 330) / 230 + ruido_suave(n, 0.55)
        s_arg = 2.3 - prof / 105 - np.maximum(r - 600, 0) / 220 + ruido_suave(n, 0.55)
        s_pro = (r - 520) / 190 + ruido_suave(n, 0.55)
        S = np.vstack([s_pot, s_fil, s_arg, s_pro]).T
        alteracion = np.array(CLASES)[S.argmax(axis=1)]
        # Pesos para mezclar firmas: contactos gradacionales
        W = np.exp(0.9 * (S - S.max(axis=1, keepdims=True)))
        W = W / W.sum(axis=1, keepdims=True)

        # Litología
        p_porf = np.clip(1.15 - r / 420, 0.05, 0.95)
        lito = np.where(rng.uniform(size=n) < p_porf, "porfido_dacitico", "andesita")
        brecha = (np.abs(r - 300) < 140) & (rng.uniform(size=n) < 0.18)
        lito = np.where(brecha, "brecha", lito)
        diorita = (prof > 380) & (rng.uniform(size=n) < 0.35)
        lito = np.where(diorita, "diorita", lito)

        zona = np.select([prof < b_lix, prof < b_oxi, prof < b_enr],
                         ["lixiviado", "oxidos", "enriquecimiento"], "primario")

        firma = np.array([FIRMA[c] for c in CLASES])           # (4, 10)
        base = W @ firma                                         # (n, 10)
        for i in range(n):
            fila = {
                "sondaje": f"DDH-{h + 1:03d}",
                "desde_m": desde[i], "hasta_m": desde[i] + LARGO_COMPOSITO,
                "este": round(este, 1), "norte": round(norte, 1),
                "cota": round(COTA_COLLAR - prof[i], 1),
                "litologia": lito[i], "zona_mineral": zona[i],
            }
            for j, el in enumerate(ELEMENTOS):
                v = base[i, j]
                v *= LITO[lito[i]].get(el, 1.0) * ZONA[zona[i]].get(el, 1.0)
                sd = 0.15 if el == "Al_pct" else 0.42
                v *= np.exp(rng.normal(0, sd))
                fila[el] = v
            w = W[i]
            fila["rqd_pct"] = float(np.clip(w @ [RQD[c] for c in CLASES] + rng.normal(0, 15), 0, 100))
            fila["alteracion"] = alteracion[i]
            fila["_bwi"] = w @ [BWI[c] for c in CLASES] + rng.normal(0, 0.9)
            fila["_rec"] = w @ [REC[c] for c in CLASES] + rng.normal(0, 1.8)
            filas.append(fila)

    df = pd.DataFrame(filas)

    # Ensayos metalúrgicos solo para ~15 % de los compósitos (son caros)
    medido = rng.uniform(size=len(df)) < 0.15
    df["bwi_kwh_t"] = np.where(medido, df["_bwi"].round(1), np.nan)
    df["rec_cu_pct"] = np.where(medido, df["_rec"].clip(60, 96).round(1), np.nan)
    df = df.drop(columns=["_bwi", "_rec"])

    # Redondeos tipo laboratorio
    for el in ["K_pct", "Na_pct", "Ca_pct", "Mg_pct", "Al_pct", "Fe_pct", "S_pct"]:
        df[el] = df[el].round(2)
    df["Cu_pct"] = df["Cu_pct"].round(3)
    df["rqd_pct"] = df["rqd_pct"].round(0)

    # Mo y As: bajo el límite de detección el laboratorio reporta "<LD" como texto
    for el, ld in LD.items():
        v = df[el].round(0)
        df[el] = np.where(v < ld, f"<{ld}", v.astype(int).astype(str))

    cols = ["sondaje", "desde_m", "hasta_m", "este", "norte", "cota", "litologia", "zona_mineral",
            "Cu_pct", "Mo_ppm", "Fe_pct", "S_pct", "As_ppm", "K_pct", "Na_pct", "Ca_pct", "Mg_pct",
            "Al_pct", "rqd_pct", "bwi_kwh_t", "rec_cu_pct", "alteracion"]
    return df[cols]


if __name__ == "__main__":
    df = generar()
    df.to_csv("geomet_porfido.csv", index=False)
    print("filas:", len(df), "| sondajes:", df["sondaje"].nunique())
    print(df["alteracion"].value_counts(normalize=True).round(3))
