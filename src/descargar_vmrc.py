"""Descarga la estadística anual de Vehículos de Motor Registrados en Circulación
(VMRC, INEGI, 1980-2025) desde el portal de datos abiertos y genera el CSV de la
Ciudad de México por alcaldía y clase de vehículo.

Uso:
    python src/descargar_vmrc.py            # escribe data/processed/vmrc_cdmx_alcaldias_1980_2025.csv
    python src/descargar_vmrc.py --detalle  # además guarda el desglose oficial/público/particular

Fuente: https://www.inegi.org.mx/programas/vehiculosmotor/#datos_abiertos
"""
from __future__ import annotations

import argparse
import io
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

URL = ("https://www.inegi.org.mx/contenidos/programas/vehiculosmotor/"
       "datosabiertos/conjunto_de_datos_vmrc_anual_csv.zip")
RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "data" / "processed"

ALCALDIAS = {
    "002": "Azcapotzalco", "003": "Coyoacán", "004": "Cuajimalpa de Morelos",
    "005": "Gustavo A. Madero", "006": "Iztacalco", "007": "Iztapalapa",
    "008": "La Magdalena Contreras", "009": "Milpa Alta", "010": "Álvaro Obregón",
    "011": "Tláhuac", "012": "Tlalpan", "013": "Xochimilco", "014": "Benito Juárez",
    "015": "Cuauhtémoc", "016": "Miguel Hidalgo", "017": "Venustiano Carranza",
    "999": "Otros municipios (no asignado)",
}
CLASES = {
    "automoviles": ["AUTO_OFICIAL", "AUTO_PUBLICO", "AUTO_PARTICULAR"],
    "camiones_pasajeros": ["CAM_PAS_OFICIAL", "CAM_PAS_PUBLICO", "CAM_PAS_PARTICULAR"],
    "camiones_carga": ["CYC_CARGA_OFICIAL", "CYC_CARGA_PUBLICO", "CYC_CARGA_PARTICULAR"],
    "motocicletas": ["MOTO_OFICIAL", "MOTO_PUBLICO", "MOTO_PARTICULAR"],
}
COLS = [c for cs in CLASES.values() for c in cs]


def descargar(url: str = URL) -> zipfile.ZipFile:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return zipfile.ZipFile(io.BytesIO(r.read()))


def leer_cdmx(z: zipfile.ZipFile) -> pd.DataFrame:
    partes = []
    for nombre in sorted(z.namelist()):
        if nombre.startswith("conjunto_de_datos/vmrc_anual_tr_cifra_") and nombre.endswith(".csv"):
            df = pd.read_csv(z.open(nombre), dtype={"CVE_ENT": str, "CVE_MUN": str, "CVEGEO": str})
            df["CVE_ENT"] = df["CVE_ENT"].str.strip().str.zfill(2)
            df["CVE_MUN"] = df["CVE_MUN"].str.strip().str.zfill(3)
            partes.append(df.loc[df["CVE_ENT"] == "09", ["ANIO", "CVE_MUN"] + COLS])
    return pd.concat(partes, ignore_index=True)


def agregar(det: pd.DataFrame) -> pd.DataFrame:
    out = det[["ANIO", "CVE_MUN"]].rename(columns={"ANIO": "anio", "CVE_MUN": "cve_mun"}).copy()
    out["cvegeo"] = "09" + out["cve_mun"]
    out["alcaldia"] = out["cve_mun"].map(ALCALDIAS)
    for clase, cols in CLASES.items():
        out[clase] = det[cols].fillna(0).sum(axis=1).astype(int)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--detalle", action="store_true")
    args = ap.parse_args()
    SALIDA.mkdir(parents=True, exist_ok=True)
    det = leer_cdmx(descargar())
    agregar(det).to_csv(SALIDA / "vmrc_cdmx_alcaldias_1980_2025.csv", index=False)
    if args.detalle:
        det.to_csv(SALIDA / "vmrc_cdmx_detalle_servicio_1980_2025.csv", index=False)
    print("Listo:", len(det), "filas")
