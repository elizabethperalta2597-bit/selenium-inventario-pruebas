# Aplicacion base: Inventario de productos (login + CRUD)
# Se usa como sistema bajo prueba para la automatizacion con Selenium.
import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash, g

app = Flask(__name__)
app.secret_key = "clave-de-desarrollo"  # Solo para entorno de pruebas

# Ruta de la base de datos SQLite (se puede cambiar con la variable DB_PATH)
DB_PATH = os.environ.get("DB_PATH", os.path.join(os.path.dirname(__file__), "inventario.db"))

# Credenciales del usuario de prueba
USUARIO = "admin"
CLAVE = "Admin123!"


def get_db():
    # Abre una conexion a la base de datos por cada peticion
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def cerrar_db(_error):
    # Cierra la conexion al terminar la peticion
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    # Crea la tabla de productos si no existe
    db = sqlite3.connect(DB_PATH)
    db.execute(
        "CREATE TABLE IF NOT EXISTS productos ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT,"
        "nombre TEXT NOT NULL,"
        "precio REAL NOT NULL,"
        "stock INTEGER NOT NULL)"
    )
    db.commit()
    db.close()


def validar_producto(nombre, precio, stock):
    # Devuelve una lista de errores de validacion (vacia si todo esta bien)
    errores = []
    nombre = (nombre or "").strip()
    if not nombre:
        errores.append("El nombre es obligatorio.")
    elif len(nombre) > 50:
        errores.append("El nombre no puede tener mas de 50 caracteres.")
    try:
        p = float(precio)
        if p <= 0 or p > 999999:
            errores.append("El precio debe ser mayor que 0 y no mayor que 999999.")
    except (TypeError, ValueError):
        errores.append("El precio debe ser un numero valido.")
    try:
        s = int(stock)
        if s < 0 or s > 10000:
            errores.append("El stock debe estar entre 0 y 10000.")
    except (TypeError, ValueError):
        errores.append("El stock debe ser un numero entero.")
    return errores


def requiere_login():
    # True si el usuario NO ha iniciado sesion
    return "usuario" not in session


@app.route("/", methods=["GET"])
def inicio():
    return redirect(url_for("productos"))


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        usuario = request.form.get("usuario", "").strip()
        clave = request.form.get("clave", "")
        if not usuario or not clave:
            error = "Usuario y contrasena son obligatorios."
        elif usuario == USUARIO and clave == CLAVE:
            session["usuario"] = usuario
            return redirect(url_for("productos"))
        else:
            error = "Credenciales incorrectas."
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/productos")
def productos():
    if requiere_login():
        return redirect(url_for("login"))
    filas = get_db().execute("SELECT * FROM productos ORDER BY id DESC").fetchall()
    return render_template("productos.html", productos=filas)


@app.route("/productos/nuevo", methods=["GET", "POST"])
def nuevo():
    if requiere_login():
        return redirect(url_for("login"))
    errores = []
    if request.method == "POST":
        nombre = request.form.get("nombre", "")
        precio = request.form.get("precio", "")
        stock = request.form.get("stock", "")
        errores = validar_producto(nombre, precio, stock)
        if not errores:
            db = get_db()
            db.execute("INSERT INTO productos (nombre, precio, stock) VALUES (?, ?, ?)",
                       (nombre.strip(), float(precio), int(stock)))
            db.commit()
            flash("Producto creado correctamente.")
            return redirect(url_for("productos"))
    return render_template("formulario.html", titulo="Nuevo producto", errores=errores,
                           producto=request.form)


@app.route("/productos/<int:pid>/editar", methods=["GET", "POST"])
def editar(pid):
    if requiere_login():
        return redirect(url_for("login"))
    db = get_db()
    producto = db.execute("SELECT * FROM productos WHERE id = ?", (pid,)).fetchone()
    if producto is None:
        return redirect(url_for("productos"))
    errores = []
    if request.method == "POST":
        nombre = request.form.get("nombre", "")
        precio = request.form.get("precio", "")
        stock = request.form.get("stock", "")
        errores = validar_producto(nombre, precio, stock)
        if not errores:
            db.execute("UPDATE productos SET nombre=?, precio=?, stock=? WHERE id=?",
                       (nombre.strip(), float(precio), int(stock), pid))
            db.commit()
            flash("Producto actualizado correctamente.")
            return redirect(url_for("productos"))
        producto = request.form
    return render_template("formulario.html", titulo="Editar producto", errores=errores,
                           producto=producto)


@app.route("/productos/<int:pid>/eliminar", methods=["POST"])
def eliminar(pid):
    if requiere_login():
        return redirect(url_for("login"))
    db = get_db()
    db.execute("DELETE FROM productos WHERE id = ?", (pid,))
    db.commit()
    flash("Producto eliminado correctamente.")
    return redirect(url_for("productos"))


if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=False)
