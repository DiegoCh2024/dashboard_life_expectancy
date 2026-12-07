# Dashboard de esperanza de vida (OMS, 2000-2015)

## Descripción

Este dashboard presenta de forma interactiva el análisis exploratorio de datos (EDA) que desarrollé en la Tarea 3 sobre la esperanza de vida en el mundo entre 2000 y 2015. Responde a la pregunta: ¿cuánto viven las personas según el nivel de desarrollo de su país, cómo ha cambiado esa cifra con el tiempo y qué factores la acompañan? Para responderla, compara a los países desarrollados con los países en desarrollo, sigue la evolución por periodos y revisa la relación de la esperanza de vida con la mortalidad adulta y la escolaridad. Los filtros de la barra lateral permiten acotar el análisis por años, estado de desarrollo y país. La diferencia entre los dos grupos se valida con la prueba t de Welch, explicada en lenguaje sencillo.

Usé el dataset Life Expectancy (WHO) (Rajarshi, 2018), publicado en Kaggle y construido con información atribuida a la Organización Mundial de la Salud (OMS) y a fuentes de Naciones Unidas. Contiene 2.938 registros país-año de 193 países entre 2000 y 2015: 183 países tienen datos para los 16 años y 10 aparecen una sola vez. Tiene 22 variables. Además del país, el año y el estado de desarrollo (Developed o Developing), incluye:

- la esperanza de vida;
- la mortalidad adulta, las muertes infantiles y las de menores de cinco años;
- la cobertura de vacunación contra hepatitis B, polio y difteria;
- los casos de sarampión y la mortalidad por VIH/sida;
- el consumo de alcohol, el IMC y la delgadez;
- el gasto en salud, el PIB y la población;
- el índice de composición de ingresos y los años de escolaridad.

Igual que en la Tarea 3, los valores faltantes se conservan: no se imputan ni se eliminan filas.

Elegí este dataset por cuatro razones:

- Reúne salud, economía y educación en un solo archivo. Combina variables de los tres ámbitos con una dimensión temporal y una variable de agrupación clara, el estado de desarrollo. Eso permite comparar grupos, observar tendencias y explorar asociaciones con las herramientas del curso: pandas, Matplotlib, Seaborn y SciPy.
- Trae problemas reales de calidad de datos. Tiene valores faltantes, valores extremos y registros inconsistentes, como la población de Colombia en algunos años, que obligan a revisar los datos antes de sacar conclusiones.
- Es un indicador fácil de entender. La esperanza de vida es una cifra que cualquier persona comprende.
- Resume bien las condiciones de una población. Refleja su salud y su nivel de desarrollo.

## Dashboard

![Dashboard](<Captura de pantalla 2026-12-06 183520.png>)

**Dashboard publicado:** [Abrir el dashboard en Streamlit](https://esperanza-vida-diego.streamlit.app)

## Hallazgos principales

- Los países desarrollados viven unos 12 años más. La esperanza de vida media es de 79,2 años en los países desarrollados y de 67,1 en los países en desarrollo (medianas de 79 y 69 años). La prueba t de Welch, con un promedio por país (t = 13,36; p < 0,001), indica que esta diferencia no se explica por casualidad. Los países en desarrollo, además, son mucho más dispersos: su desviación estándar es de 9,0 años, frente a 3,9 en los desarrollados. Entre ellos aparecen casos extremos, como Haití en 2010 (36,3 años) y Sierra Leona a comienzos de los 2000.
- La brecha se cierra, pero despacio. Entre 2000-2005 y 2011-2015, los países en desarrollo ganaron 4,0 años de esperanza de vida (de 65,2 a 69,2) y los desarrollados, 3,0 (de 77,7 a 80,7). La distancia entre ambos grupos pasó de 12,5 a 11,5 años: en una década se redujo apenas un año.
- La mortalidad adulta bajó, y más escolaridad va de la mano con una vida más larga. Entre 2000 y 2015, la mediana de la mortalidad adulta pasó de 176 a 157 por cada 1.000 adultos en los países en desarrollo, y de 87 a 65 en los desarrollados. Por su parte, la mediana de la esperanza de vida sube de 57 años con escolaridad baja a 78 con escolaridad muy alta. Son asociaciones, no prueban causalidad. Conviene leerlas con cautela por los problemas de calidad del dataset.

## Instalación y ejecución local

1. Clonar el repositorio: `git clone https://github.com/DiegoCh2024/dashboard_life_expectancy.git`
2. Entrar a la carpeta con `cd dashboard_life_expectancy` y crear el entorno virtual con `python -m venv .venv`.
3. Activar el entorno virtual en PowerShell con `.\.venv\Scripts\Activate.ps1`.
4. Instalar las librerías con `pip install -r requirements.txt`.
5. Ejecutar `streamlit run app.py` y abrir [http://localhost:8501](http://localhost:8501) en el navegador.

**Nota:** El archivo `Life Expectancy Data.csv` ya está incluido en el repositorio, así que no hace falta descargarlo aparte. Si PowerShell no permite activar el entorno virtual, ejecuta primero `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`. Probado con Python 3.13 en Windows.

## Autor

Diego Armando Chacón Mora · Programación para el análisis de datos (203008069), grupo 203008069_43 · Universidad Nacional Abierta y a Distancia (UNAD) · Diciembre de 2026
