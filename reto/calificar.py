# -*- coding: utf-8 -*-
"""Calificador del proyecto integrador. Uso: calificar("predicciones.csv")"""

import base64, json, zlib
import pandas as pd

_R = "eJztlruOlDEMhV9ltPVgxY6TOHTAY6DVChAIGlZaQYV4d3zsjAQNuKPZZqIvV/v4+Nf8uPv08cPnd3cvL2/vpEl/wfyi8d31UiMpUy+TlmmUaZZplcnKtKvErUxcJilTL5OWaZRplmmVycq0qyStTFwmKVMvk5ZplGmWaZXJyrSr1FuN5I/v2T9IytTLpGUaZZplWmWyMu0qcSsTl0nK1MukZRplmmVaZbIy7SpJKxOXScrUy6RlGmWaZVplsjLtKv35Pfsr8V/p3vHb96evj/Fn8BVWX+PnDX6e8Rmf8T8iuvPD4/unjw+fvnx9fPiGJmXbJHq9DKZp14u0STx9lEZTrpfdqI/rhfskc+Q9aFguJ/u8rwsrLcV8p94x77duP65kfhvrIsY1w8hP8/RbgEtit7RNivmzXSe1uGTFYxgjpjZoLoz+CB7jTpvBi3Zct4njnM/jnE3aeH11soVnLc5xF9KIptHAvL+3dkYZ0fZFM6LuxJYjkrVGDdtdqtjtQWP0aCbGKSR4fXZSxuuc0jnjmHIqtlooxbao4/LhwUZSQnNkknG8awa3LKXblsEhOZzfQgP7NpPgXjtheD1HiNJIYlRqnIVdM0Ub0JxXimCDTiGjBEA8Ix790W6GRh7GymzEUoQo9BpkGMeiddYja09TMW8SYfnQdl5/2xZZeHZxnfusHY6o4JAQk7O0Y9K5NZJcHLYLDkNpiutjitBCNBgrouzOEiaHFOzm3TCrS6wpFbwusqPu4rkPSdPH7b1nUDt9gP2KknmJeGYU0EDUm2Ac6fcZEYxSX+n2kMRzQ8Vhz6yQZMW9Z2LZ3Y9hU5tZzyiA2wmPmKWX4d2ZdbjZKuo2JMqMW0TzUTkKhd183iztF3bygiC1luWVxmli9K8dSfZpseOijlG8RaAkU7NcFk2zRdn6CDdhPaJ0c25J5eftc5HLbPlqCI/jPrrnNG53y0pa1iAQXuHkFhbO2L0zwuEIJmK01Nm/VZmT0j6dEeXydtejbEjpEmgGseRYUY7wnFXXk/qpVhZgUN+/ORZfh5mNFB+PfWsguzkXSvG69ZmlMv7a7Nnut8bIID1ovf/5C5G5dKA="
_REF = [["Estimacion actual (control de leyes)", 10.12, -4.35], ["Referencia basica", 8.3, -2.43], ["Referencia intermedia", 6.31, -1.37], ["Referencia del curso", 5.7, -1.36], ["Mejor referencia", 5.02, -0.37]]


def calificar(ruta="predicciones.csv"):
    r = pd.DataFrame(json.loads(zlib.decompress(base64.b64decode(_R))))
    p = pd.read_csv(ruta)
    faltan = {"fecha", "turno", "cobre_fino_t"} - set(p.columns)
    if faltan:
        print("Faltan columnas:", sorted(faltan)); return
    p["fecha"] = p["fecha"].astype(str).str[:10]
    p["turno"] = p["turno"].astype(str).str.strip().str.upper()
    p["cobre_fino_t"] = pd.to_numeric(p["cobre_fino_t"], errors="coerce")
    p = p.drop_duplicates(["fecha", "turno"])
    m = r.merge(p, on=["fecha", "turno"], how="left", suffixes=("", "_pred"))
    ok = m["cobre_fino_t_pred"].notna()
    print(f"Turnos: {ok.sum()}/{len(r)}", "OK" if ok.all() else "INCOMPLETO")
    if not ok.all():
        print("Faltan predicciones validas para", (~ok).sum(), "turnos. Sin nota."); return
    mae = (m["cobre_fino_t_pred"] - m["cobre_fino_t"]).abs().mean()
    tot = 100 * (m["cobre_fino_t_pred"].sum() / m["cobre_fino_t"].sum() - 1)
    print(f"MAE:          {mae:6.2f} t")
    print(f"Error total:  {tot:+6.2f} %\n")
    filas = sorted(_REF + [[">> Tu modelo", mae, tot]], key=lambda f: -f[1])
    print(f"{'Referencia':40s} {'MAE':>6s}  {'Error total':>11s}")
    for n, a, b in filas:
        print(f"{n:40s} {a:6.2f}  {b:+10.2f} %")
