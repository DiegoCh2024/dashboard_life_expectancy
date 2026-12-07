"""
Dashboard de esperanza de vida (OMS, 2000-2015)
===============================================

Dashboard en Streamlit construido sobre el análisis exploratorio de la Tarea 3
(dataset E - Life Expectancy (WHO), Kaggle). Reutiliza los mismos gráficos, colores
y criterios de la Tarea 3.

Ejecútalo desde la carpeta del proyecto con:

    streamlit run app.py

El CSV tiene que estar en la misma carpeta que app.py, con el nombre original de
Kaggle ("Life Expectancy Data.csv") o con guiones bajos ("Life_Expectancy_Data.csv").
Si no lo encuentra, la app te deja subirlo desde el navegador.

Librerías: streamlit, pandas, matplotlib, seaborn, scipy
"""

import io
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
from matplotlib.ticker import MaxNLocator
from scipy import stats

st.set_page_config(page_title="Esperanza de vida · OMS", page_icon="🌍", layout="wide")

# ---------------------------------------------------------------------------
# Parámetros (los mismos de la Tarea 3)
# ---------------------------------------------------------------------------

sns.set_theme(style="whitegrid")
COLORES_STATUS = {"Developed": "#2a78d6", "Developing": "#eb6834"}  # un color fijo por grupo
ORDEN_STATUS = ["Developed", "Developing"]
# Nombres en español solo para mostrar: los datos conservan los valores originales de Status
NOMBRES_STATUS = {"Developed": "Desarrollados", "Developing": "En desarrollo"}

# Periodos del gráfico de barras (sección 3.8 de la Tarea 3)
CORTES_PERIODO = [1999, 2005, 2010, 2015]
ETIQUETAS_PERIODO = ["2000–2005", "2006–2010", "2011–2015"]

# Niveles de escolaridad del gráfico de violín (sección 2.1 de la Tarea 3)
ETIQUETAS_ESCOLARIDAD = ["Baja", "Media", "Alta", "Muy alta"]

NOMBRES_CSV = ["Life Expectancy Data.csv", "Life_Expectancy_Data.csv"]
CARPETA = Path(__file__).parent
ARCHIVO_DATOS = next((CARPETA / n for n in NOMBRES_CSV if (CARPETA / n).exists()), None)

# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------


def es(numero: float, decimales: int = 1) -> str:
    """Formato en español con redondeo habitual (el 5 sube): 2938.45 -> '2.938,5'."""
    redondeado = Decimal(str(numero)).quantize(Decimal(1).scaleb(-decimales), rounding=ROUND_HALF_UP)
    texto = f"{redondeado:,.{decimales}f}"
    return texto.replace(",", "_").replace(".", ",").replace("_", ".")


TAMANO_FIGURA = (6.4, 4.4)  # tamaño pensado para dos gráficos por fila


def mostrar(fig) -> None:
    st.pyplot(fig)
    plt.close(fig)


@st.cache_data
def cargar_datos(origen: str | bytes) -> pd.DataFrame:
    df = pd.read_csv(io.BytesIO(origen) if isinstance(origen, bytes) else origen)

    # Limpieza de nombres igual que en la Tarea 3: espacios al inicio/final y el doble
    # espacio interno de 'thinness  1-19 years'
    df.columns = df.columns.str.strip().str.replace("  ", " ")
    necesarias = {"Country", "Year", "Status", "Life expectancy", "Adult Mortality", "Schooling"}
    faltan = necesarias - set(df.columns)
    if faltan:
        raise ValueError("Al archivo le faltan estas columnas: " + ", ".join(sorted(faltan)))

    # Variables derivadas de la Tarea 3 (sin imputar ni eliminar filas)
    df["Periodo"] = pd.cut(df["Year"], bins=CORTES_PERIODO, labels=ETIQUETAS_PERIODO)
    cortes = [0, 8, 11, 14, df["Schooling"].max()]
    df["Schooling_cat"] = pd.cut(df["Schooling"], bins=cortes, labels=ETIQUETAS_ESCOLARIDAD,
                                 include_lowest=True)
    return df


def presentes(serie: pd.Series, orden: list) -> list:
    """Categorías de `orden` que tienen datos en `serie` (para no dibujar huecos)."""
    return [c for c in orden if c in set(serie.dropna())]


def categorias_con_datos(df: pd.DataFrame, columna: str) -> list:
    """Categorías creadas con pd.cut que tienen datos de esperanza de vida, en su orden original."""
    serie = df.loc[df["Life expectancy"].notna(), columna]
    return serie.cat.remove_unused_categories().cat.categories.tolist()


def leyenda_en_espanol(ax) -> None:
    """Leyenda debajo del gráfico con los nombres en español (solo cambia el texto)."""
    manijas, etiquetas = ax.get_legend_handles_labels()
    ax.legend(manijas, [NOMBRES_STATUS.get(e, e) for e in etiquetas], title="Estado de desarrollo",
              loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=2)


# ---------------------------------------------------------------------------
# Gráficos de la Tarea 3
# ---------------------------------------------------------------------------


def boxplot_status(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=TAMANO_FIGURA)
    orden = presentes(df["Status"], ORDEN_STATUS)
    sns.boxplot(data=df, x="Status", y="Life expectancy", hue="Status", palette=COLORES_STATUS,
                order=orden, legend=False, ax=ax)
    ax.set_xticks(range(len(orden)), [NOMBRES_STATUS[s] for s in orden])  # solo el texto del eje
    ax.set_title("Distribución de la esperanza de vida\npor estado de desarrollo")
    ax.set_xlabel("Estado de desarrollo")
    ax.set_ylabel("Esperanza de vida (años)")
    fig.tight_layout()
    return fig


def barras_periodo(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=TAMANO_FIGURA)
    sns.barplot(data=df, x="Periodo", y="Life expectancy", hue="Status", palette=COLORES_STATUS,
                order=categorias_con_datos(df, "Periodo"),
                hue_order=presentes(df["Status"], ORDEN_STATUS), errorbar=None, ax=ax)
    for contenedor in ax.containers:
        ax.bar_label(contenedor, labels=[es(v) for v in contenedor.datavalues], padding=3)
    ax.set_title("Esperanza de vida media por periodo\ny estado de desarrollo")
    ax.set_xlabel("Periodo")
    ax.set_ylabel("Esperanza de vida media (años)")
    ax.set_ylim(0, 95)
    leyenda_en_espanol(ax)
    fig.tight_layout()
    return fig


def violin_escolaridad(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=TAMANO_FIGURA)
    sns.violinplot(data=df, x="Schooling_cat", y="Life expectancy",
                   order=categorias_con_datos(df, "Schooling_cat"),
                   color="#2a78d6", inner="quartile", ax=ax)
    ax.set_title("Distribución de la esperanza de vida\nsegún el nivel de escolaridad")
    ax.set_xlabel("Nivel de escolaridad")
    ax.set_ylabel("Esperanza de vida (años)")
    fig.tight_layout()
    return fig


def tendencia_mortalidad(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=TAMANO_FIGURA)
    sns.lineplot(data=df, x="Year", y="Adult Mortality", hue="Status", palette=COLORES_STATUS,
                 hue_order=presentes(df["Status"], ORDEN_STATUS), marker="o", linewidth=2,
                 errorbar=None, estimator="median", ax=ax)
    ax.set_title("Evolución de la mediana de la mortalidad adulta\npor estado de desarrollo")
    ax.set_xlabel("Año")
    ax.set_ylabel("Mortalidad adulta (por 1.000 habitantes)")
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    # Leyenda debajo del gráfico (como en las barras) para que no tape las líneas
    leyenda_en_espanol(ax)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# Comparación entre grupos explicada sin tecnicismos
# ---------------------------------------------------------------------------


def comparar_grupos(df: pd.DataFrame):
    """Las dos pruebas t de Welch de la sección 1.5 de la Tarea 3: la principal, con un
    promedio por país (cada país cuenta una sola vez), y la original, por registros país-año."""
    por_pais = df.groupby(["Country", "Status"], as_index=False)["Life expectancy"].mean().dropna()
    a = por_pais.loc[por_pais["Status"] == "Developed", "Life expectancy"]
    b = por_pais.loc[por_pais["Status"] == "Developing", "Life expectancy"]
    if len(a) < 3 or len(b) < 3:
        return None
    reg_a = df.loc[df["Status"] == "Developed", "Life expectancy"].dropna()
    reg_b = df.loc[df["Status"] == "Developing", "Life expectancy"].dropna()
    por_pais_t = stats.ttest_ind(a, b, equal_var=False)
    por_registro_t = stats.ttest_ind(reg_a, reg_b, equal_var=False)
    return {
        "media_a": a.mean(), "media_b": b.mean(), "n_a": len(a), "n_b": len(b),
        "t": por_pais_t.statistic, "p": por_pais_t.pvalue,
        "t_reg": por_registro_t.statistic, "p_reg": por_registro_t.pvalue,
        "n_reg_a": len(reg_a), "n_reg_b": len(reg_b),
    }


def frase_azar(p: float) -> str:
    if p < 0.001:
        return "menor de 1 en 1.000"
    if p < 0.01:
        return "menor de 1 en 100"
    return f"de aproximadamente {es(p * 100, 0)} en 100"


# ---------------------------------------------------------------------------
# Cifras de los hallazgos (con todos los datos, sin filtros)
# ---------------------------------------------------------------------------


@st.cache_data
def cifras_hallazgos(df: pd.DataFrame) -> dict:
    medias = df.groupby("Status")["Life expectancy"].mean()
    medianas = df.groupby("Status")["Life expectancy"].median()
    desv = df.groupby("Status")["Life expectancy"].std()
    # Sin redondear: las ganancias y la brecha se calculan con los promedios exactos y solo se
    # redondean al mostrarlas (así se evita el doble redondeo)
    periodo = df.groupby(["Periodo", "Status"], observed=True)["Life expectancy"].mean().unstack()
    primero, ultimo = ETIQUETAS_PERIODO[0], ETIQUETAS_PERIODO[-1]
    mort = df.groupby(["Year", "Status"])["Adult Mortality"].median().unstack()
    esc = df.groupby("Schooling_cat", observed=True)["Life expectancy"].median()
    anio_ini, anio_fin = int(df["Year"].min()), int(df["Year"].max())
    return {
        "registros": len(df), "paises": df["Country"].nunique(),
        "anio_ini": anio_ini, "anio_fin": anio_fin,
        "media_dev": medias["Developed"], "media_ing": medias["Developing"],
        "mediana_dev": medianas["Developed"], "mediana_ing": medianas["Developing"],
        "desv_dev": desv["Developed"], "desv_ing": desv["Developing"],
        "ing_ini": periodo.loc[primero, "Developing"], "ing_fin": periodo.loc[ultimo, "Developing"],
        "dev_ini": periodo.loc[primero, "Developed"], "dev_fin": periodo.loc[ultimo, "Developed"],
        "brecha_ini": periodo.loc[primero, "Developed"] - periodo.loc[primero, "Developing"],
        "brecha_fin": periodo.loc[ultimo, "Developed"] - periodo.loc[ultimo, "Developing"],
        "mort_ing_ini": mort.loc[anio_ini, "Developing"], "mort_ing_fin": mort.loc[anio_fin, "Developing"],
        "mort_dev_ini": mort.loc[anio_ini, "Developed"], "mort_dev_fin": mort.loc[anio_fin, "Developed"],
        "esc_baja": esc["Baja"], "esc_muy_alta": esc["Muy alta"],
        "periodo_ini": primero, "periodo_fin": ultimo,
    }


# ---------------------------------------------------------------------------
# Carga de datos
# ---------------------------------------------------------------------------

st.title("🌍 Esperanza de vida en el mundo, 2000-2015")
st.caption("¿Cuánto viven las personas según el nivel de desarrollo de su país y cómo ha cambiado? "
           "Datos de la OMS y la ONU · Dataset «Life Expectancy (WHO)» de Kaggle (Rajarshi, 2018)")

try:
    if ARCHIVO_DATOS is not None:
        df = cargar_datos(str(ARCHIVO_DATOS))
    else:
        st.info(f"No encontré **{NOMBRES_CSV[0]}** junto a app.py. Puedes subirlo aquí:")
        subido = st.file_uploader("Archivo CSV de esperanza de vida", type="csv")
        if subido is None:
            st.stop()
        df = cargar_datos(subido.getvalue())
except ValueError as error:
    st.error(f"No se pudo leer el archivo: {error}")
    st.stop()

# ---------------------------------------------------------------------------
# Filtros (barra lateral)
# ---------------------------------------------------------------------------

anio_min, anio_max = int(df["Year"].min()), int(df["Year"].max())
with st.sidebar:
    st.header("Filtros")
    anio_ini, anio_fin = st.slider("Rango de años", anio_min, anio_max, (anio_min, anio_max))
    estados = st.multiselect("Estado de desarrollo", ORDEN_STATUS, default=ORDEN_STATUS,
                             format_func=NOMBRES_STATUS.get,
                             help="Clasificación del dataset (columna Status): Desarrollados = "
                                  "Developed; En desarrollo = Developing.")
    # Los países disponibles dependen de los años y estados elegidos. Antes de crear el widget
    # se quitan de la selección los países que ya no están entre las opciones; los demás se conservan.
    opciones_paises = sorted(df.loc[df["Year"].between(anio_ini, anio_fin) & df["Status"].isin(estados),
                                    "Country"].unique())
    if "paises" in st.session_state:
        st.session_state["paises"] = [p for p in st.session_state["paises"] if p in opciones_paises]
    paises = st.multiselect("Países (opcional)", opciones_paises, key="paises",
                            placeholder="Todos los países",
                            help="Déjalo vacío para incluir todos los países. Solo aparecen los "
                                 "países con datos en los años y estados elegidos.")
    st.divider()
    st.caption("Los filtros actualizan las métricas, los gráficos y la comparación entre grupos. "
               "La sección «Hallazgos globales del EDA» siempre usa todos los datos.")

if not estados:
    st.warning("Selecciona al menos un estado de desarrollo en la barra lateral.")
    st.stop()

df_f = df[df["Year"].between(anio_ini, anio_fin) & df["Status"].isin(estados)]
if paises:
    df_f = df_f[df_f["Country"].isin(paises)]
if df_f["Life expectancy"].notna().sum() == 0:
    st.warning("No hay datos de esperanza de vida con esos filtros. Prueba con otra selección.")
    st.stop()

# ---------------------------------------------------------------------------
# Métricas
# ---------------------------------------------------------------------------

vida = df_f["Life expectancy"].dropna()
m1, m2, m3, m4 = st.columns(4)
m1.metric("Registros (país-año)", es(len(df_f), 0), border=True,
          help=f"Cada registro es un país en un año. Incluye {df_f['Country'].nunique()} países.")
m2.metric("Esperanza de vida promedio", f"{es(vida.mean())} años", border=True,
          help=f"Promedio de los {es(len(vida), 0)} registros que tienen el dato.")
m3.metric("Desviación estándar", f"{es(vida.std())} años", border=True,
          help="Cuánto se alejan, en promedio, los registros del valor promedio. "
               "Cuanto más alta, más diferencias hay entre países y años.")
# Grupos que realmente quedaron con datos tras aplicar TODOS los filtros (no solo el de Status)
grupos_con_datos = set(df_f.dropna(subset=["Life expectancy"])["Status"])
hay_dos_grupos = grupos_con_datos == set(ORDEN_STATUS)
if hay_dos_grupos:
    medias = df_f.groupby("Status")["Life expectancy"].mean()
    m4.metric("Diferencia entre grupos", f"{es(medias['Developed'] - medias['Developing'])} años",
              border=True, help="Promedio de los países desarrollados menos el de los países en desarrollo.")
else:
    m4.metric("Diferencia entre grupos", "—", border=True,
              help="Con los filtros elegidos solo quedan datos de un grupo.")

# ---------------------------------------------------------------------------
# Gráficos
# ---------------------------------------------------------------------------

st.header("Gráficos")
g1, g2 = st.columns(2, gap="large")
with g1:
    mostrar(boxplot_status(df_f))
    st.caption("**Cómo leerlo:** la caja reúne la mitad central de los registros y la línea de "
               "en medio es la mediana. Los puntos sueltos son casos excepcionalmente bajos o altos.")
with g2:
    mostrar(barras_periodo(df_f))
    st.caption("**Cómo leerlo:** cada barra es la esperanza de vida media de un grupo en un periodo. "
               "Si la barra crece de un periodo a otro, ese grupo mejoró. **Nota:** las etiquetas están "
               "redondeadas a un decimal. Las ganancias y la brecha de los hallazgos se calculan con los "
               "promedios sin redondear, así que pueden diferir en 0,1 de la resta de las etiquetas.")

g3, g4 = st.columns(2, gap="large")
with g3:
    if categorias_con_datos(df_f, "Schooling_cat"):
        mostrar(violin_escolaridad(df_f))
        st.caption("**Cómo leerlo:** cuanto más ancha la figura, más registros tienen ese valor. "
                   "Las líneas internas marcan el 25 %, la mediana y el 75 %. Escolaridad: baja "
                   "(hasta 8 años), media (hasta 11), alta (hasta 14) y muy alta (más de 14).")
    else:
        st.info("No hay datos de escolaridad con los filtros elegidos.")
with g4:
    if df_f["Adult Mortality"].notna().any():
        mostrar(tendencia_mortalidad(df_f))
        st.caption("**Cómo leerlo:** muestra cuántos adultos de cada 1.000 mueren entre los 15 y los "
                   "60 años. Se usa la mediana porque unos pocos valores extremos no la desvían. "
                   "Una línea que baja es una buena noticia.")
    else:
        st.info("No hay datos de mortalidad adulta con los filtros elegidos.")

# ---------------------------------------------------------------------------
# ¿La diferencia es real?
# ---------------------------------------------------------------------------

st.header("¿La diferencia entre los dos grupos es real o puede ser casualidad?")
if not hay_dos_grupos:
    st.info("Con los filtros elegidos solo quedan datos de un grupo. Para comparar, incluye los dos "
            "estados de desarrollo y, si filtras por país, elige países de ambos grupos.")
else:
    r = comparar_grupos(df_f)
    if r is None:
        st.info("Hacen falta al menos 3 países en cada grupo para hacer la comparación. "
                "Amplía la selección de países.")
    else:
        diferencia = r["media_a"] - r["media_b"]
        st.markdown(
            f"Con los filtros elegidos, un país **desarrollado** tiene en promedio una esperanza de vida "
            f"de **{es(r['media_a'])} años** y uno **en desarrollo**, de **{es(r['media_b'])} años**: "
            f"una diferencia de **{es(abs(diferencia))} años**. Para no contar varias veces al mismo país, "
            f"se usa el promedio de cada país ({r['n_a']} desarrollados y {r['n_b']} en desarrollo)."
        )
        c1, c2 = st.columns(2, gap="large")
        with c1:
            st.markdown("##### ¿Puede ser casualidad?")
            if r["p"] < 0.05:
                st.markdown(f"**No parece.** Si en realidad los dos grupos vivieran lo mismo, la "
                            f"probabilidad de ver una diferencia así de grande por puro azar sería "
                            f"**{frase_azar(r['p'])}**.")
            else:
                st.markdown(f"**No se puede descartar.** Una diferencia como esta podría aparecer por "
                            f"azar con una probabilidad **{frase_azar(r['p'])}**, así que con estos "
                            f"datos no se puede asegurar que sea real.")
        with c2:
            st.markdown("##### ¿Cambia si se cuenta cada año por separado?")
            registros = es(r["n_reg_a"] + r["n_reg_b"], 0)
            if (r["p"] < 0.05) == (r["p_reg"] < 0.05):
                st.markdown(f"**No.** Si cada año de cada país se toma como un dato aparte ({registros} "
                            f"registros), la conclusión es la misma. Aun así, es más prudente usar un "
                            f"promedio por país: un mismo país aparece hasta 16 veces, y contarlo tantas "
                            f"veces hace que el resultado parezca más seguro de lo que es.")
            else:
                st.markdown(f"**Sí.** Tomando cada año de cada país como un dato aparte ({registros} "
                            f"registros), la conclusión cambiaría. Como un mismo país aparece hasta 16 "
                            f"veces, la conclusión prudente es la que usa un promedio por país.")
        st.caption("Ojo: esto muestra que los dos grupos son distintos, no por qué lo son. La clasificación "
                   "«desarrollado» resume muchos factores (ingresos, salud, educación) que no se separan aquí.")
        with st.expander("Detalle técnico"):
            def valor_p(p):
                return "< 0,001" if p < 0.001 else "= " + es(p, 3)
            st.markdown(
                f"Prueba t de Welch con α = 0,05, como en la sección 1.5 de la Tarea 3.\n\n"
                f"- **Promedio por país** (prueba de robustez): t = {es(r['t'], 2)}, p {valor_p(r['p'])} "
                f"(n = {r['n_a']} y {r['n_b']} países).\n"
                f"- **Registros país-año:** t = {es(r['t_reg'], 2)}, p {valor_p(r['p_reg'])} "
                f"(n = {es(r['n_reg_a'], 0)} y {es(r['n_reg_b'], 0)} registros)."
            )

# ---------------------------------------------------------------------------
# Hallazgos
# ---------------------------------------------------------------------------

h = cifras_hallazgos(df)
st.header("Hallazgos globales del EDA")
st.caption(f"Resultados del análisis exploratorio con todos los datos ({h['anio_ini']}-{h['anio_fin']}): "
           f"no cambian con los filtros de la barra lateral.")

st.subheader("1. ¿Qué analicé?")
st.markdown(
    f"Analicé **{es(h['registros'], 0)} registros de {h['paises']} países entre {h['anio_ini']} y "
    f"{h['anio_fin']}** para responder tres preguntas: ¿cuánto viven las personas según el nivel de "
    f"desarrollo de su país?, ¿cómo cambió eso con el tiempo? y ¿qué factores acompañan a una vida más larga? "
    f"Comparé a los países desarrollados con los países en desarrollo y revisé la mortalidad adulta y la escolaridad."
)

st.subheader("2. ¿Qué encontré?")
st.markdown(
    f"""
- **Hay una brecha grande entre los dos grupos.** La mitad de los registros de países desarrollados supera
  los **{es(h['mediana_dev'], 0)} años**; en los países en desarrollo, los **{es(h['mediana_ing'], 0)} años**.
  Además, los países en desarrollo son mucho más distintos entre sí: sus valores se alejan del promedio
  **{es(h['desv_ing'])} años**, frente a **{es(h['desv_dev'])}** en los desarrollados. Ahí aparecen casos
  extremos como Haití en 2010 (36,3 años, el año del terremoto) y Sierra Leona a comienzos de los 2000.
- **La brecha se está cerrando, pero despacio.** Entre {h['periodo_ini']} y {h['periodo_fin']}, los países en
  desarrollo ganaron **{es(h['ing_fin'] - h['ing_ini'])} años** de vida ({es(h['ing_ini'])} → {es(h['ing_fin'])})
  y los desarrollados **{es(h['dev_fin'] - h['dev_ini'])}** ({es(h['dev_ini'])} → {es(h['dev_fin'])}).
  La distancia entre ambos pasó de **{es(h['brecha_ini'])} a {es(h['brecha_fin'])} años**
  (se redujo {es(h['brecha_ini'] - h['brecha_fin'])} años).
- **La mortalidad adulta bajó, pero sigue siendo mucho más alta en los países en desarrollo.** De cada 1.000
  adultos, la mediana pasó de {es(h['mort_ing_ini'], 0)} a **{es(h['mort_ing_fin'], 0)}** en los países en
  desarrollo y de {es(h['mort_dev_ini'], 0)} a **{es(h['mort_dev_fin'], 0)}** en los desarrollados.
- **Más años de estudio van de la mano con una vida más larga.** La mediana de esperanza de vida pasa de
  **{es(h['esc_baja'], 0)} años** con escolaridad baja a **{es(h['esc_muy_alta'], 0)} años** con escolaridad muy alta.
"""
)

st.subheader("3. ¿Qué significa?")
st.markdown(
    f"""
- **El país donde se nace pesa mucho.** Una persona de un país en desarrollo vive, en promedio, alrededor de
  {es(h['media_dev'] - h['media_ing'], 0)} años menos ({es(h['media_ing'])} frente a {es(h['media_dev'])} años
  en los países desarrollados).
- **El progreso es real, pero lento.** Los países en desarrollo mejoran más rápido que los desarrollados,
  aunque en una década la brecha solo se redujo {es(h['brecha_ini'] - h['brecha_fin'])} años.
- **El promedio esconde desigualdades.** Dentro de los países en desarrollo hay realidades muy distintas: un
  solo número no describe bien a todo el grupo.
- **Escolaridad y mortalidad adulta acompañan a la esperanza de vida, pero eso no prueba que la causen.**
  Los países con más educación también suelen tener más ingresos y mejores servicios de salud.
"""
)

st.subheader("4. ¿Qué recomendaría?")
st.markdown(
    """
1. **Mirar más allá del promedio:** priorizar a los países en desarrollo con los valores más bajos, que
   son los que más pueden ganar y los que el promedio del grupo oculta.
2. **Usar la mortalidad adulta como señal de alerta:** se mueve en sentido contrario a la esperanza de vida
   y permite detectar retrocesos a tiempo.
3. **Tratar la educación como parte de la conversación sobre salud,** y estudiarla país por país para
   confirmar si la relación se mantiene antes de tomar decisiones basadas en ella.
4. **Revisar la calidad de los datos antes de decidir:** hay registros sospechosos, como mortalidades
   adultas de 1 por 1.000, escolaridad de 0 años o la población de Colombia, que en 2008, 2010 y 2011
   aparece con unos 4,5 millones de habitantes, diez veces menos que en los años vecinos.
"""
)

# ---------------------------------------------------------------------------
# Datos
# ---------------------------------------------------------------------------

with st.expander("Ver los datos filtrados"):
    st.caption(f"{es(len(df_f), 0)} registros · {df_f['Country'].nunique()} países · {anio_ini}-{anio_fin}. "
               "Los valores faltantes se conservan, igual que en la Tarea 3: no se imputaron ni se "
               "eliminaron filas.")
    vista = df_f.drop(columns=["Periodo", "Schooling_cat"])
    st.dataframe(vista, hide_index=True,
                 column_config={"Year": st.column_config.NumberColumn(format="%d")})
    st.download_button("Descargar CSV filtrado", vista.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"esperanza_vida_{anio_ini}_{anio_fin}.csv", mime="text/csv")
