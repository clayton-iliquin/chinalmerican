"""Arma rodamientos_ims_t2.csv a partir del IMS Bearing Data Set (NASA PCoE), ensayo 2.

Cada archivo crudo es 1 s de vibración (20 480 puntos a 20 kHz) de 4 acelerómetros, uno por
rodamiento, registrado cada 10 min. Se resume cada archivo en el RMS de cada canal.

Pasos (se corren una sola vez; los alumnos solo usan el CSV):
1. Descargar https://phm-datasets.s3.amazonaws.com/NASA/4.+Bearings.zip (~1 GB).
2. Descomprimir el zip; adentro hay IMS.7z. Extraer 2nd_test.rar (py7zr).
3. Extraer 2nd_test.rar (en Windows 10/11 sirve `tar -xf 2nd_test.rar`).
4. python preparar_dataset.py <carpeta 2nd_test>
"""
import os
import sys

import numpy as np
import pandas as pd


def main(carpeta):
    filas = []
    for f in sorted(os.listdir(carpeta)):
        a = np.loadtxt(os.path.join(carpeta, f))
        fila = {"fecha_hora": pd.to_datetime(f, format="%Y.%m.%d.%H.%M.%S")}
        for i in range(4):
            fila[f"r{i + 1}_rms"] = np.sqrt(np.mean(a[:, i] ** 2))
        filas.append(fila)
    df = pd.DataFrame(filas).round(5)
    df.to_csv("rodamientos_ims_t2.csv", index=False)
    print(df.shape)


if __name__ == "__main__":
    main(sys.argv[1])
