# Pronóstico de neumáticos fuera de uso (NFU) en la CDMX

Proyecto final de Minería de Datos (CRISP-DM). Pronostica el parque vehicular de la Ciudad de México por alcaldía y clase de vehículo, lo convierte en NFU generados por año y estima la maquinaria de triturado necesaria.

## Estructura
```
data/raw/          Excel del OLAP de INEGI (2021-2025), documento NFU (PDF, solo referencia; no se usa en los cálculos), supuestos de conversión a NFU con fuentes, trituradora y costos (CSV)
data/processed/    vmrc_cdmx_alcaldias_1980_2025.csv  (generado por src/descargar_vmrc.py)
                   pronostico_2026_2030.csv           (generado por el notebook 02)
src/               descargar_vmrc.py: descarga los datos abiertos de INEGI y filtra la CDMX
notebooks/         01_comprension_datos_eda.ipynb  (fase 2: estructura, calidad y EDA; NFU, toneladas y trituradoras 2025)
                   02_preparacion_modelado.ipynb   (fases 3 y 4: variables, modelos, validación temporal y pronóstico 2026-2030)
figuras/           gráficas exportadas por los notebooks
reporte/           Reporte_final_NFU_CDMX.docx (reporte final con las 6 fases de CRISP-DM)
```

**Reporte final:** [reporte/Reporte_final_NFU_CDMX.docx](reporte/Reporte_final_NFU_CDMX.docx)

## Resultados principales
- **Demanda:** la CDMX genera ~74 mil t de NFU en 2025 (7.6 M de llantas) y ~75.5 mil t en 2030 (banda ~80% del pronóstico: 70-82 mil t). Las llantas crecen 6.8% a 2030, las toneladas solo 1.9%: los autos (83% del tonelaje) ya no crecen y las motos (+12% anual) usan llantas ligeras.
- **Supuestos de conversión** (`data/raw/supuestos_conversion_nfu.csv`): llantas por vehículo, peso de la llanta usada y años entre cambios por clase, con fuente (MMA Chile/Amphos21 2017, SEDEMA 2018, Manitoba 2022). Sensibilidad 2030: 56 mil t (conservador) a 115 mil t (alto).
- **Modelo:** Gradient Boosting sobre el crecimiento anual (Δlog) por alcaldía y clase, con validación de origen móvil. En la prueba 2023-2025: WAPE ponderado por NFU 1.69%, error del total de NFU 0.75%, MAPE promedio por serie 3.18% (mejor referencia, deriva de 3 años: 1.97%, 0.78% y 5.32%).
- **Decisión:** 2, 3 o 5 trituradoras (10 h/día) según el chip que acepte la cementera; la capacidad alcanza hasta 2030. Con chip fino, 4 máquinas cubren la demanda pero al 99%, así que se recomienda una quinta.
- **Costos (contexto de negocio):** con máquinas seminuevas, ~MXN 3.2 M al año de operación por máquina y ~MXN 10 / 15 / 25 M al año en total con gastos fijos y terreno (`data/raw/costos_operacion_trituradora.csv`, `supuestos_costos_adicionales.csv`). La recolección de llantas la hace el gobierno (campañas tipo llantatón) y no se incluye.

## Mapa de CRISP-DM
| Fase | Dónde |
|---|---|
| 1 · Comprensión del negocio | Reporte (resumen al inicio del notebook 01) |
| 2 · Comprensión de los datos | `notebooks/01_comprension_datos_eda.ipynb` |
| 3 · Preparación | `notebooks/02_preparacion_modelado.ipynb` (sección Fase 3) |
| 4 · Modelado | `notebooks/02_preparacion_modelado.ipynb` (sección Fase 4) |
| 5 · Evaluación | `notebooks/02_preparacion_modelado.ipynb` (prueba 2023-2025, pronóstico y validación de negocio) y reporte |
| 6 · Despliegue | Reporte (resumen al final del notebook 02; costos en el notebook 01) |

Semilla fija (42): al volver a correr los notebooks se obtienen las mismas métricas y el mismo pronóstico.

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
