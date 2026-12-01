# Pruebas automatizadas con Selenium - Inventario de productos


## Requisitos
- Python 3.10 o superior
- Google Chrome instalado (Selenium Manager descarga el driver automaticamente)

## Instalacion
```
pip install -r requirements.txt
```

## Ejecutar las pruebas
La aplicacion se levanta sola durante las pruebas (puerto 5001, base de datos temporal).
```
pytest                  # abre Chrome y ejecuta las 15 pruebas
set HEADLESS=1 && pytest   # Windows, sin ventana
HEADLESS=1 pytest          # Linux/Mac, sin ventana
```
Resultados:
- Reporte HTML: `reports/reporte.html` (incluye la captura de cada prueba)
- Capturas automaticas: `reports/capturas/`

## Ejecutar la aplicacion manualmente (opcional)
```
cd app
python app.py
```
Abrir http://127.0.0.1:5000 - usuario `admin`, contrasena `Admin123!`

## Estructura
- `app/` aplicacion de inventario (login + CRUD de productos)
- `tests/test_inventario.py` pruebas (5 historias de usuario x camino feliz, negativa y limites)
- `tests/paginas.py` funciones de apoyo
- `tests/conftest.py` arranque de la app, navegador, capturas y reporte
