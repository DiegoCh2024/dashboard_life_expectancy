# Dashboard de esperanza de vida (OMS, 2000-2015)

Dashboard en Streamlit construido sobre el análisis exploratorio de la Tarea 3
(dataset E – [Life Expectancy (WHO)](https://www.kaggle.com/datasets/kumarajarshi/life-expectancy-who), Kaggle).
Reutiliza los gráficos, los colores (`#2a78d6` para Developed y `#eb6834` para Developing) y los criterios de la Tarea 3.

## Cómo ejecutarlo

1. Pon `app.py` y el CSV en la misma carpeta. Sirve el nombre original de Kaggle,
   `Life Expectancy Data.csv`, o `Life_Expectancy_Data.csv`.
2. Instala las librerías (una sola vez):

   ```
   python -m pip install -r requirements.txt
   ```

3. Arranca el dashboard:

   ```
   streamlit run app.py
   ```

## Estructura

- **Barra lateral (filtros):** rango de años (`slider`), estado de desarrollo (`multiselect`) y países (`multiselect`, opcional).
- **Métricas (`st.metric`):** conteo de registros, esperanza de vida promedio, desviación estándar y diferencia entre grupos.
- **Gráficos de la Tarea 3:** boxplot por estado de desarrollo, barras por periodo, violín por nivel de escolaridad
  y tendencia de la mortalidad adulta (mediana). Cada uno con una nota de cómo leerlo.
- **¿La diferencia es real o casualidad?:** la prueba t de Welch de la Tarea 3 (un promedio por país),
  explicada en lenguaje sencillo. El detalle técnico queda en un desplegable.
- **Hallazgos:** responde qué analicé, qué encontré, qué significa y qué recomendaría.
- **Datos:** tabla filtrada y descarga en CSV.

Igual que en la Tarea 3, los valores faltantes se conservan: no se imputan ni se eliminan filas.
