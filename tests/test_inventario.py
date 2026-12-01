# Pruebas automatizadas con Selenium (Python + pytest)
# Cada historia de usuario (HU) tiene su camino feliz, prueba negativa y prueba de limites.
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from paginas import (BASE_URL, crear_producto, esperar, hacer_login, llenar_producto,
                     mensajes_de_error, nombres_en_tabla)


# ---------------------------------------------------------------
# HU-01: Inicio de sesion
# ---------------------------------------------------------------
def test_hu01_login_camino_feliz(driver):
    # Con credenciales correctas el usuario llega a la lista de productos
    hacer_login(driver)
    esperar(driver, (By.ID, "tabla-productos"))
    assert "/productos" in driver.current_url


def test_hu01_login_negativo_clave_incorrecta(driver):
    # Con clave incorrecta se muestra un error y no se entra al sistema
    hacer_login(driver, clave="ClaveMala1")
    mensaje = esperar(driver, (By.ID, "mensaje-error")).text
    assert "incorrectas" in mensaje
    assert "/login" in driver.current_url


def test_hu01_login_limite_campos_vacios_y_texto_largo(driver):
    # Limite 1: campos vacios -> mensaje de obligatorios
    hacer_login(driver, usuario="", clave="")
    assert "obligatorios" in esperar(driver, (By.ID, "mensaje-error")).text
    # Limite 2: usuario de 256 caracteres -> el sistema lo rechaza sin fallar
    hacer_login(driver, usuario="a" * 256, clave="Admin123!")
    assert "incorrectas" in esperar(driver, (By.ID, "mensaje-error")).text


# ---------------------------------------------------------------
# HU-02: Crear producto
# ---------------------------------------------------------------
def test_hu02_crear_producto_camino_feliz(driver, limpiar_db):
    hacer_login(driver)
    crear_producto(driver, "Shampoo 400ml", "250.50", "30")
    assert "Producto creado correctamente." in esperar(driver, (By.ID, "mensaje-ok")).text
    assert "Shampoo 400ml" in nombres_en_tabla(driver)


def test_hu02_crear_producto_negativo_nombre_vacio(driver, limpiar_db):
    hacer_login(driver)
    crear_producto(driver, "", "100", "5")
    esperar(driver, (By.CSS_SELECTOR, ".error"))
    assert any("nombre es obligatorio" in m for m in mensajes_de_error(driver))


def test_hu02_crear_producto_limites_nombre_y_precio(driver, limpiar_db):
    hacer_login(driver)
    # Limite superior valido: nombre de exactamente 50 caracteres
    nombre_50 = "N" * 50
    crear_producto(driver, nombre_50, "10", "1")
    esperar(driver, (By.ID, "mensaje-ok"))
    assert nombre_50 in nombres_en_tabla(driver)
    # Limite invalido: nombre de 51 caracteres
    crear_producto(driver, "N" * 51, "10", "1")
    esperar(driver, (By.CSS_SELECTOR, ".error"))
    assert any("mas de 50" in m for m in mensajes_de_error(driver))
    # Limite invalido: precio igual a 0
    llenar_producto(driver, "Producto cero", "0", "1")
    esperar(driver, (By.CSS_SELECTOR, ".error"))
    assert any("mayor que 0" in m for m in mensajes_de_error(driver))


# ---------------------------------------------------------------
# HU-03: Consultar la lista de productos
# ---------------------------------------------------------------
def test_hu03_listar_camino_feliz(driver, limpiar_db, sembrar):
    sembrar("Detergente 1L", 320.0, 12)
    hacer_login(driver)
    fila = esperar(driver, (By.CSS_SELECTOR, "#tabla-productos tbody tr"))
    assert "Detergente 1L" in fila.text
    assert "320.00" in fila.text
    assert "12" in fila.text


def test_hu03_listar_negativo_sin_sesion(driver):
    # Sin iniciar sesion, /productos redirige al login
    driver.get(BASE_URL + "/productos")
    esperar(driver, (By.ID, "form-login"))
    assert "/login" in driver.current_url


def test_hu03_listar_limite_lista_vacia(driver, limpiar_db):
    # Limite: sin productos se muestra el mensaje de lista vacia
    hacer_login(driver)
    assert "No hay productos registrados" in esperar(driver, (By.ID, "fila-vacia")).text


# ---------------------------------------------------------------
# HU-04: Editar producto
# ---------------------------------------------------------------
def test_hu04_editar_camino_feliz(driver, limpiar_db, sembrar):
    sembrar("Crema corporal", 200.0, 10)
    hacer_login(driver)
    esperar(driver, (By.CSS_SELECTOR, ".btn-editar")).click()
    llenar_producto(driver, "Crema corporal 500ml", "275", "8")
    assert "actualizado correctamente" in esperar(driver, (By.ID, "mensaje-ok")).text
    assert "Crema corporal 500ml" in nombres_en_tabla(driver)


def test_hu04_editar_negativo_precio_negativo(driver, limpiar_db, sembrar):
    sembrar("Cepillo dental", 50.0, 40)
    hacer_login(driver)
    esperar(driver, (By.CSS_SELECTOR, ".btn-editar")).click()
    llenar_producto(driver, "Cepillo dental", "-5", "40")
    esperar(driver, (By.CSS_SELECTOR, ".error"))
    assert any("mayor que 0" in m for m in mensajes_de_error(driver))


def test_hu04_editar_limites_stock(driver, limpiar_db, sembrar):
    sembrar("Papel higienico", 90.0, 100)
    hacer_login(driver)
    esperar(driver, (By.CSS_SELECTOR, ".btn-editar")).click()
    # Limite superior valido: stock = 10000
    llenar_producto(driver, "Papel higienico", "90", "10000")
    assert "actualizado correctamente" in esperar(driver, (By.ID, "mensaje-ok")).text
    # Limite superior invalido: stock = 10001
    driver.find_element(By.CSS_SELECTOR, ".btn-editar").click()
    llenar_producto(driver, "Papel higienico", "90", "10001")
    esperar(driver, (By.CSS_SELECTOR, ".error"))
    assert any("entre 0 y 10000" in m for m in mensajes_de_error(driver))


# ---------------------------------------------------------------
# HU-05: Eliminar producto
# ---------------------------------------------------------------
def test_hu05_eliminar_camino_feliz(driver, limpiar_db, sembrar):
    sembrar("Jabon de manos", 80.0, 15)
    hacer_login(driver)
    esperar(driver, (By.CSS_SELECTOR, ".btn-eliminar")).click()
    WebDriverWait(driver, 5).until(EC.alert_is_present()).accept()  # Confirma el dialogo
    assert "eliminado correctamente" in esperar(driver, (By.ID, "mensaje-ok")).text
    assert "Jabon de manos" not in nombres_en_tabla(driver)


def test_hu05_eliminar_negativo_cancelar_dialogo(driver, limpiar_db, sembrar):
    sembrar("Desodorante", 120.0, 25)
    hacer_login(driver)
    esperar(driver, (By.CSS_SELECTOR, ".btn-eliminar")).click()
    WebDriverWait(driver, 5).until(EC.alert_is_present()).dismiss()  # Cancela el dialogo
    # El producto debe seguir en la lista
    assert "Desodorante" in nombres_en_tabla(driver)


def test_hu05_eliminar_limite_ultimo_producto(driver, limpiar_db, sembrar):
    sembrar("Unico producto", 10.0, 1)
    hacer_login(driver)
    esperar(driver, (By.CSS_SELECTOR, ".btn-eliminar")).click()
    WebDriverWait(driver, 5).until(EC.alert_is_present()).accept()
    # Al borrar el ultimo producto aparece el mensaje de lista vacia
    assert "No hay productos registrados" in esperar(driver, (By.ID, "fila-vacia")).text
