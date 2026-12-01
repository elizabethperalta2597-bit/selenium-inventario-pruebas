# Funciones de apoyo (patron Page Object simplificado) para escribir pruebas legibles
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = "http://127.0.0.1:5001"
USUARIO_VALIDO = "admin"
CLAVE_VALIDA = "Admin123!"


def esperar(driver, localizador, segundos=5):
    # Espera a que el elemento sea visible y lo devuelve
    return WebDriverWait(driver, segundos).until(EC.visibility_of_element_located(localizador))


def hacer_login(driver, usuario=USUARIO_VALIDO, clave=CLAVE_VALIDA):
    # Abre la pagina de login, llena el formulario y presiona Entrar
    driver.get(BASE_URL + "/login")
    esperar(driver, (By.ID, "usuario")).send_keys(usuario)
    driver.find_element(By.ID, "clave").send_keys(clave)
    driver.find_element(By.ID, "btn-login").click()
    # Espera a que el login termine: o se sale de /login (exito) o aparece un mensaje de error.
    # Sin esta espera, la siguiente accion puede ejecutarse antes de que la sesion exista.
    WebDriverWait(driver, 5).until(
        lambda d: "/login" not in d.current_url or d.find_elements(By.ID, "mensaje-error")
    )


def llenar_producto(driver, nombre, precio, stock):
    # Llena el formulario de producto (limpia primero cada campo)
    for id_campo, valor in (("nombre", nombre), ("precio", precio), ("stock", stock)):
        campo = esperar(driver, (By.ID, id_campo))
        campo.clear()
        campo.send_keys(str(valor))
    driver.find_element(By.ID, "btn-guardar").click()


def crear_producto(driver, nombre, precio, stock):
    # Flujo completo: ir a Nuevo producto y guardar
    driver.get(BASE_URL + "/productos/nuevo")
    llenar_producto(driver, nombre, precio, stock)


def nombres_en_tabla(driver):
    # Devuelve la lista de nombres que aparecen en la tabla de productos
    return [e.text for e in driver.find_elements(By.CSS_SELECTOR, "#tabla-productos .col-nombre")]


def mensajes_de_error(driver):
    # Devuelve los textos de error visibles en la pagina
    return [e.text for e in driver.find_elements(By.CSS_SELECTOR, ".error")]