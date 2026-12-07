# Pronóstico de neumáticos fuera de uso (NFU) en la CDMX

Proyecto final de Minería de Datos (CRISP-DM). Pronostica el parque vehicular de la Ciudad de México por alcaldía y clase de vehículo, lo convierte en NFU generados por año y estima la maquinaria de triturado necesaria.

## Estructura
```
data/raw/          Excel del OLAP de INEGI (2021-2025), documento NFU (PDF) y supuestos de trituradora y costos (CSV)
data/processed/    vmrc_cdmx_alcaldias_1980_2025.csv  (generado por src/descargar_vmrc.py)
                   pronostico_2026_2030.csv           (generado por el notebook 02)
src/               descargar_vmrc.py: descarga los datos abiertos de INEGI y filtra la CDMX
notebooks/         01_comprension_datos_eda.ipynb  (fase 2: estructura, calidad y EDA; NFU, toneladas y trituradoras 2025)
                   02_preparacion_modelado.ipynb   (fases 3 y 4: variables, modelos, validación temporal y pronóstico 2026-2030)
figuras/           gráficas exportadas por los notebooks
```

## Reproducir
```bash
pip install -r requirements.txt
python src/descargar_vmrc.py          # opcional: regenera el CSV desde INEGI
jupyter nbconvert --execute --to notebook --inplace notebooks/01_comprension_datos_eda.ipynb
jupyter nbconvert --execute --to notebook --inplace notebooks/02_preparacion_modelado.ipynb
```

## Datos
- INEGI, Vehículos de Motor Registrados en Circulación, serie anual 1980-2025 (datos abiertos):
  https://www.inegi.org.mx/programas/vehiculosmotor/#datos_abiertos
- Columnas del CSV: `anio, cve_mun, cvegeo, alcaldia, automoviles, camiones_pasajeros, camiones_carga, motocicletas`
  (cada clase suma los servicios oficial, público y particular). `cve_mun = 999` son vehículos sin alcaldía asignada (2005-2014).
