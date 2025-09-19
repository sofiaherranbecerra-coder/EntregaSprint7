
import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO

st.set_page_config(page_title="Proyecto Sprint 7 — Dashboard", layout="wide")
st.title("Proyecto Sprint 7 — Dashboard de anuncios de coches")

def find_column(df, candidates):
    for c in candidates:
        if c in df.columns:
            return c
    lower_map = {c.lower(): c for c in df.columns}
    for cand in candidates:
        if cand.lower() in lower_map:
            return lower_map[cand.lower()]
    for c in df.columns:
        for cand in candidates:
            if cand.lower() in c.lower():
                return c
    return None

def standardize_columns(df):
    odometer_candidates = ['odometer','mileage','km','kilometraje','odo','miles']
    price_candidates = ['price','precio','price_usd','cost','amount','precio_usd']
    year_candidates = ['year','año','anio']

    od = find_column(df, odometer_candidates)
    pr = find_column(df, price_candidates)
    yr = find_column(df, year_candidates)

    rename_map = {}
    if od and od != 'odometer':
        rename_map[od] = 'odometer'
    if pr and pr != 'price':
        rename_map[pr] = 'price'
    if yr and yr != 'year':
        rename_map[yr] = 'year'
    if rename_map:
        df = df.rename(columns=rename_map)
    return df

uploaded = st.sidebar.file_uploader("Sube un CSV (opcional)", type=["csv"])
if uploaded is not None:
    df = pd.read_csv(uploaded)
    st.sidebar.success("CSV cargado desde upload")
else:
    try:
        df = pd.read_csv("vehicles_us.csv")
        st.sidebar.info("Dataset por defecto cargado: vehicles_us.csv")
    except Exception:
        df = pd.DataFrame()

if df.empty:
    st.warning("No hay datos. Coloca 'vehicles_us.csv' en la raíz del proyecto o sube un CSV.")
    st.stop()

df.columns = [c.strip() for c in df.columns]
df = standardize_columns(df)

present = {c: (c in df.columns) for c in ['odometer','price','year','make','model','state','mileage']}
st.sidebar.write("Columnas detectadas:")
for k, v in present.items():
    st.sidebar.write(f"- {k}: {'✅' if v else '❌'}")

for c in ['odometer','price','year']:
    if c in df.columns:
        df[c] = pd.to_numeric(df[c].astype(str).str.replace(r'[^0-9.-]', '', regex=True), errors='coerce')

if 'price' not in df.columns:
    df['price'] = pd.NA
if 'odometer' not in df.columns:
    df['odometer'] = pd.NA

st.sidebar.header("Filtros")
make_vals = ["All"]
if 'make' in df.columns:
    try:
        make_vals += sorted(df['make'].dropna().unique().tolist())
    except Exception:
        pass
make = st.sidebar.selectbox("Make", make_vals)

if 'year' in df.columns:
    try:
        min_year = int(df['year'].min())
        max_year = int(df['year'].max())
        year_range = st.sidebar.slider("Rango de año", min_year, max_year, (min_year, max_year))
    except Exception:
        year_range = None
else:
    year_range = None

if 'price' in df.columns and df['price'].notna().any():
    try:
        pmin = int(df['price'].min())
        pmax = int(df['price'].max())
        price_range = st.sidebar.slider("Rango de precio", pmin, pmax, (pmin, pmax))
    except Exception:
        price_range = None
else:
    price_range = None

mask = pd.Series(True, index=df.index)
if make != "All" and 'make' in df.columns:
    mask &= df['make'] == make
if year_range and 'year' in df.columns:
    mask &= (df['year'] >= year_range[0]) & (df['year'] <= year_range[1])
if price_range and 'price' in df.columns:
    mask &= (df['price'] >= price_range[0]) & (df['price'] <= price_range[1])

df_f = df[mask].copy()

st.subheader("Resumen rápido")
c1, c2, c3 = st.columns(3)
c1.metric("Registros", len(df_f))
c2.metric("Precio medio", f"${int(df_f['price'].mean()):,}" if 'price' in df_f.columns and df_f['price'].notna().any() else "N/A")
c3.metric("Kilometraje medio", f"{int(df_f['odometer'].mean()):,}" if 'odometer' in df_f.columns and df_f['odometer'].notna().any() else "N/A")

st.markdown("---")

if st.button("Histograma (odometer)"):
    if 'odometer' in df_f.columns and df_f['odometer'].notna().any():
        fig = px.histogram(df_f, x='odometer', nbins=40, title='Histograma: odometer')
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.error("Faltan 'odometer' o no hay valores numéricos en esa columna. Revisa tu CSV o ajusta nombre de columna.")

if st.button("Dispersión (odometer vs price)"):
    if 'odometer' in df_f.columns and 'price' in df_f.columns and df_f['odometer'].notna().any() and df_f['price'].notna().any():
        fig = px.scatter(df_f, x='odometer', y='price', hover_data=[c for c in ['make','model','state','year'] if c in df_f.columns])
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.error("Faltan 'odometer' o 'price' o no hay valores numéricos. Revisa tu CSV.")

st.markdown("---")
st.subheader("Controles alternativos (checkboxes)")
if st.checkbox("Mostrar histograma (checkbox)"):
    if 'odometer' in df_f.columns and df_f['odometer'].notna().any():
        st.plotly_chart(px.histogram(df_f, x='odometer', nbins=40), use_container_width=True)
    else:
        st.warning("No hay datos numéricos en 'odometer'.")

if st.checkbox("Dispersión (checkbox)"):
    if 'odometer' in df_f.columns and 'price' in df_f.columns and df_f['odometer'].notna().any() and df_f['price'].notna().any():
        st.plotly_chart(px.scatter(df_f, x='odometer', y='price'), use_container_width=True)
    else:
        st.warning("No hay datos numéricos suficientes para dispersión.")

st.markdown("---")
st.subheader("Primeros registros (filtrados)")
st.dataframe(df_f.head(200), use_container_width=True)

def to_csv_bytes(df_in):
    buf = BytesIO()
    df_in.to_csv(buf, index=False)
    buf.seek(0)
    return buf

st.download_button("Descargar CSV filtrado", data=to_csv_bytes(df_f), file_name="vehicles_filtered.csv", mime="text/csv")
