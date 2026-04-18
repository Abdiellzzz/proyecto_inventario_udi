from flask import Flask, render_template, request, redirect, url_for
import json
import os

app = Flask(__name__)

class Producto:
    def __init__(self, id, nombre, cantidad, precio):
        self.id = id
        self.nombre = nombre
        self.precio = precio
        self.cantidad = cantidad

class Inventario:
    def __init__(self):
        self.productos = {}
        self.cargar()

    def guardar(self):
        datos = {}
        for id, p in self.productos.items():
            datos[id] = {
                "id": p.id,
                "nombre": p.nombre,
                "cantidad": p.cantidad,
                "precio": p.precio
            }
        with open("inventario.json", "w") as f:
            json.dump(datos, f, indent=4)

    def cargar(self):
        if os.path.exists("inventario.json"):
            with open("inventario.json", "r") as f:
                datos = json.load(f)
            for id, p in datos.items():
                self.productos[int(id)] = Producto(p["id"], p["nombre"], p["cantidad"], p["precio"])

    def agregar_producto(self, producto):
        if producto.id in self.productos:
            self.productos[producto.id].cantidad += producto.cantidad
        else:
            self.productos[producto.id] = producto
        self.guardar()

    def eliminar_producto(self, id):
        if id in self.productos:
            del self.productos[id]
            self.guardar()

    def actualizar_producto(self, id, cantidad=None, precio=None):
        if id in self.productos:
            if cantidad is not None:
                self.productos[id].cantidad = cantidad
            if precio is not None:
                self.productos[id].precio = precio
            self.guardar()

inventario = Inventario()

@app.route("/")
def index():
    productos = inventario.productos.values()
    return render_template("index.html", productos=productos)

@app.route("/agregar", methods=["POST"])
def agregar():
    id       = int(request.form["id"])
    nombre   = request.form["nombre"]
    cantidad = int(request.form["cantidad"])
    precio   = float(request.form["precio"])
    inventario.agregar_producto(Producto(id, nombre, cantidad, precio))
    return redirect(url_for("index"))

@app.route("/eliminar/<int:id>")
def eliminar(id):
    inventario.eliminar_producto(id)
    return redirect(url_for("index"))

@app.route("/actualizar/<int:id>", methods=["POST"])
def actualizar(id):
    cantidad = int(request.form["cantidad"])
    precio   = float(request.form["precio"])
    inventario.actualizar_producto(id, cantidad=cantidad, precio=precio)
    return redirect(url_for("index"))

@app.route("/guardar")
def guardar():
    inventario.guardar()
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)