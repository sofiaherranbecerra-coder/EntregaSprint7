
Proyecto Sprint 7 — Dashboard de anuncios de coches

Estructura :

- README.md
- app.py
- vehicles_us.csv
- requirements.txt
- notebooks/EDA.ipynb

Ejecución local:

    pip install -r requirements.txt
    streamlit run app.py

Despliegue en Render:

Build command:

    pip install --upgrade pip && pip install -r requirements.txt

Start command:

    streamlit run app.py --server.port $PORT --server.address 0.0.0.0

Render:
https://entregasprint7-7u66.onrender.com