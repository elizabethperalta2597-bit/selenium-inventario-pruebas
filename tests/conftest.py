# Configuracion de pytest: arranque de la app, navegador y capturas automaticas
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import time

import pytest
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

# Direccion y ubicaciones usadas por las pruebas
BASE_URL = "http://127.0.0.1:5001"
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA_CAPTURAS = os.path.join(RAIZ, "reports", "capturas")
os.makedirs(CARPETA_CAPTURAS, exist_ok=True)


@pytest.fixture(scope="session")
def db_path():
    # Base de datos temporal, para no tocar datos reales
    carpeta = tempfile.mkdtemp()
    return os.path.join(carpeta, "pruebas.db")


@pytest.fixture(scope="session", autouse=True)
def servidor(db_path):
    # Levanta la aplicacion Flask en el puerto 5001 antes de las pruebas
    entorno = dict(os.environ, DB_PATH=db_path)
    codigo = (
        "import app; app.init_db(); "
        "app.app.run(host='127.0.0.1', port=5001, debug=False)"
    )
    proceso = subprocess.Popen(
        [sys.executable, "-c", codigo],
        cwd=os.path.join(RAIZ, "app"),
        env=entorno,
    )
    # Espera hasta que la app responda
    for _ in range(40):
        try:
            requests.get(BASE_URL + "/login", timeout=1)
            break
        except requests.exceptions.RequestException:
            time.sleep(0.5)
    yield
    proceso.terminate()


@pytest.fixture()
def driver():
    # Abre Chrome. Con HEADLESS=1 se ejecuta sin ventana.
    opciones = Options()
    if os.environ.get("HEADLESS") == "1":
        opciones.add_argument("--headless=new")
    opciones.add_argument("--window-size=1280,900")
    navegador = webdriver.Chrome(options=opciones)  # Selenium Manager descarga el driver
    navegador.implicitly_wait(0)
    yield navegador
    navegador.quit()


@pytest.fixture()
def limpiar_db(db_path):
    # Vacia la tabla de productos antes de la prueba
    def _limpiar():
        con = sqlite3.connect(db_path)
        con.execute("DELETE FROM productos")
        con.commit()
        con.close()
    _limpiar()
    return _limpiar


@pytest.fixture()
def sembrar(db_path):
    # Inserta un producto directamente en la BD para preparar la prueba
    def _sembrar(nombre="Jabon liquido", precio=150.0, stock=20):
        con = sqlite3.connect(db_path)
        con.execute("INSERT INTO productos (nombre, precio, stock) VALUES (?, ?, ?)",
                    (nombre, precio, stock))
        con.commit()
        con.close()
    return _sembrar


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    # Despues de cada prueba toma una captura y la agrega al reporte HTML
    salida = yield
    reporte = salida.get_result()
    if reporte.when == "call":
        navegador = item.funcargs.get("driver")
        if navegador is not None:
            nombre = re.sub(r"[^A-Za-z0-9_]+", "_", item.name)
            estado = "OK" if reporte.passed else "FALLO"
            ruta = os.path.join(CARPETA_CAPTURAS, f"{nombre}_{estado}.png")
            navegador.save_screenshot(ruta)
            # Incrusta la imagen en el reporte (pytest-html)
            import base64
            from pytest_html import extras
            with open(ruta, "rb") as f:
                imagen = base64.b64encode(f.read()).decode("utf-8")
            extra = getattr(reporte, "extras", [])
            extra.append(extras.image(imagen, name=nombre))
            reporte.extras = extra
