# TFM - Cantera C.D. Pozoblanco

Plataforma inteligente para el análisis del rendimiento y apoyo a la toma de decisiones en la cantera del C.D. Pozoblanco.

## Resumen
Proyecto final individual desarrollado en Streamlit, con enfoque sobre la cantera del C.D. Pozoblanco y caso de uso principal en el equipo juvenil. La solución integra adquisición de datos, preparación, analítica descriptiva, visualización y una métrica de Machine Learning aplicada al riesgo de fatiga.

## Estructura
- `app/streamlit_app.py`: aplicación principal
- `src/`: funciones auxiliares
- `scripts/`: generación y preparación de datos
- `data/raw/`: datos base
- `data/processed/`: dataset procesado para la app
- `models/`: modelos de ML serializados
- `docs/`: documento marco del TFM

## Ejecución local
```bash
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

## Credenciales demo
- Usuario: `admin`
- Contraseña: `admin`

## Datos
El proyecto combina estructura de datos realista de cantera con un conjunto de datos sintéticos y verosímiles generado con fines académicos. Si se dispone de plantillas reales del club, pueden sustituirse por archivos propios manteniendo la misma estructura.

## Flujo de trabajo
1. `scripts/01_generate_synthetic_data.py`
2. `scripts/02_prepare_features.py`
3. `scripts/03_train_models.py`
4. Lanzamiento de `app/streamlit_app.py`

## Recursos a completar antes de la entrega final
- Repositorio GitHub
- Aplicación desplegada en Streamlit Cloud
- Video de presentación en YouTube
- ZIP de código en Drive o OneDrive
