"""
Sistema Avanzado de Gestión de Inventario
-----------------------------------------
- POO con clases Producto e Inventario.
- Uso de colecciones (dict, list, set, tuple) para gestión eficiente.
- Persistencia en SQLite (tabla productos) con operaciones CRUD.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Set, Tuple, Optional
import sqlite3


# -----------------------------
# Modelo de datos (POO)
# -----------------------------
@dataclass
class Producto:
    _id: int
    _nombre: str
    _cantidad: int
    _precio: float

    # Getters y setters (estilo Python con properties)
    @property
    def id(self) -> int:
        return self._id

    @id.setter
    def id(self, nuevo_id: int) -> None:
        if nuevo_id <= 0:
            raise ValueError("El ID debe ser un entero positivo.")
        self._id = nuevo_id

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, nuevo_nombre: str) -> None:
        if not nuevo_nombre or not nuevo_nombre.strip():
            raise ValueError("El nombre no puede estar vacío.")
        self._nombre = nuevo_nombre.strip()

    @property
    def cantidad(self) -> int:
        return self._cantidad

    @cantidad.setter
    def cantidad(self, nueva_cantidad: int) -> None:
        if nueva_cantidad < 0:
            raise ValueError("La cantidad no puede ser negativa.")
        self._cantidad = nueva_cantidad

    @property
    def precio(self) -> float:
        return self._precio

    @precio.setter
    def precio(self, nuevo_precio: float) -> None:
        if nuevo_precio < 0:
            raise ValueError("El precio no puede ser negativo.")
        self._precio = float(nuevo_precio)

    # Representación inmutable para mostrar (tuple)
    def como_tupla(self) -> Tuple[int, str, int, float]:
        return (self.id, self.nombre, self.cantidad, self.precio)


class Inventario:
    """
    - Diccionario para acceso O(1) por ID: {id: Producto}
    - Lista para historial simple.
    - Set para mantener un índice rápido de nombres (búsqueda casefold).
    """
    def __init__(self, ruta_db: str = "database/inventario.db") -> None:
        self.productos: Dict[int, Producto] = {}
        self.historial: List[str] = []
        self.indice_nombres: Set[str] = set()
        self.ruta_db = ruta_db
        self._init_db()
        self.cargar_desde_db()

    # -----------------------------
    # Persistencia SQLite
    # -----------------------------
    def _init_db(self) -> None:
        con = sqlite3.connect(self.ruta_db)
        with con:
            con.execute("""
                CREATE TABLE IF NOT EXISTS productos (
                    id INTEGER PRIMARY KEY,
                    nombre TEXT NOT NULL,
                    cantidad INTEGER NOT NULL,
                    precio REAL NOT NULL
                );
            """)
        con.close()

    def _ejecutar(self, query: str, params: tuple = ()) -> None:
        con = sqlite3.connect(self.ruta_db)
        with con:
            con.execute(query, params)
        con.close()

    def _consultar(self, query: str, params: tuple = ()) -> list:
        con = sqlite3.connect(self.ruta_db)
        cur = con.execute(query, params)
        filas = cur.fetchall()
        con.close()
        return filas

    def guardar_en_db(self, p: Producto) -> None:
        self._ejecutar(
            "INSERT OR REPLACE INTO productos (id, nombre, cantidad, precio) VALUES (?, ?, ?, ?);",
            (p.id, p.nombre, p.cantidad, p.precio),
        )

    def borrar_en_db(self, id_prod: int) -> None:
        self._ejecutar("DELETE FROM productos WHERE id = ?;", (id_prod,))

    def cargar_desde_db(self) -> None:
        filas = self._consultar("SELECT id, nombre, cantidad, precio FROM productos ORDER BY id;")
        self.productos.clear()
        self.indice_nombres.clear()
        for id_, nombre, cantidad, precio in filas:
            p = Producto(id_, nombre, cantidad, float(precio))
            self.productos[id_] = p
            self.indice_nombres.add(nombre.casefold())

    # -----------------------------
    # CRUD (usa colecciones)
    # -----------------------------
    def anadir_producto(self, p: Producto) -> None:
        if p.id in self.productos:
            raise KeyError(f"Ya existe un producto con ID {p.id}")
        self.productos[p.id] = p
        self.indice_nombres.add(p.nombre.casefold())
        self.historial.append(f"Añadido: {p.como_tupla()}")
        self.guardar_en_db(p)

    def eliminar_producto(self, id_prod: int) -> None:
        if id_prod not in self.productos:
            raise KeyError(f"No existe producto con ID {id_prod}")
        eliminado = self.productos.pop(id_prod)
        # Recalcular índice de nombres (simple y seguro)
        self.indice_nombres = {prod.nombre.casefold() for prod in self.productos.values()}
        self.historial.append(f"Eliminado: {eliminado.como_tupla()}")
        self.borrar_en_db(id_prod)

    def actualizar_producto(self, id_prod: int, *, nueva_cantidad: Optional[int] = None, nuevo_precio: Optional[float] = None) -> None:
        if id_prod not in self.productos:
            raise KeyError(f"No existe producto con ID {id_prod}")
        p = self.productos[id_prod]
        if nueva_cantidad is not None:
            p.cantidad = nueva_cantidad
        if nuevo_precio is not None:
            p.precio = nuevo_precio
        self.historial.append(f"Actualizado: {p.como_tupla()}")
        self.guardar_en_db(p)

    def buscar_por_nombre(self, nombre: str) -> List[Producto]:
        # Búsqueda simple lineal sobre el dict (colección pequeña/mediana)
        nombre_cf = nombre.casefold()
        resultados = [p for p in self.productos.values() if nombre_cf in p.nombre.casefold()]
        return resultados

    def listar_todos(self) -> List[Tuple[int, str, int, float]]:
        return [p.como_tupla() for p in self.productos.values()]

    # -----------------------------
    # Utilidades
    # -----------------------------
    def existe_nombre(self, nombre: str) -> bool:
        return nombre.casefold() in self.indice_nombres

    def resumen(self) -> str:
        total_items = sum(p.cantidad for p in self.productos.values())
        total_valorado = sum(p.cantidad * p.precio for p in self.productos.values())
        return f"Productos distintos: {len(self.productos)} | Ítems totales: {total_items} | Valor inventario: ${total_valorado:.2f}"


# -----------------------------
# Menú interactivo (consola)
# -----------------------------
def menu() -> None:
    inv = Inventario()
    opciones = {
        "1": "Añadir producto",
        "2": "Eliminar producto",
        "3": "Actualizar producto",
        "4": "Buscar por nombre",
        "5": "Mostrar todos",
        "6": "Resumen",
        "7": "Salir"
    }

    def imprimir_menu():
        print("\n=== Sistema de Inventario (SQLite + POO + Colecciones) ===")
        for k, v in opciones.items():
            print(f"{k}. {v}")

    while True:
        imprimir_menu()
        op = input("Seleccione una opción: ").strip()

        try:
            if op == "1":
                id_ = int(input("ID: "))
                nombre = input("Nombre: ").strip()
                cantidad = int(input("Cantidad: "))
                precio = float(input("Precio: "))
                p = Producto(id_, nombre, cantidad, precio)
                inv.anadir_producto(p)
                print("✅ Producto añadido.")
            elif op == "2":
                id_ = int(input("ID a eliminar: "))
                inv.eliminar_producto(id_)
                print("🗑️ Producto eliminado.")
            elif op == "3":
                id_ = int(input("ID a actualizar: "))
                c_txt = input("Nueva cantidad (dejar vacío para omitir): ").strip()
                p_txt = input("Nuevo precio (dejar vacío para omitir): ").strip()
                nueva_cantidad = int(c_txt) if c_txt else None
                nuevo_precio = float(p_txt) if p_txt else None
                inv.actualizar_producto(id_, nueva_cantidad=nueva_cantidad, nuevo_precio=nuevo_precio)
                print("✏️ Producto actualizado.")
            elif op == "4":
                nombre = input("Nombre a buscar: ").strip()
                resultados = inv.buscar_por_nombre(nombre)
                if resultados:
                    print("Coincidencias:")
                    for p in resultados:
                        print(p.como_tupla())
                else:
                    print("Sin resultados.")
            elif op == "5":
                print("Inventario actual:")
                for tupla in inv.listar_todos():
                    print(tupla)
            elif op == "6":
                print(inv.resumen())
            elif op == "7":
                print("Hasta pronto 👋")
                break
            else:
                print("Opción no válida.")
        except Exception as e:
            print(f"⚠️ Error: {e}")


if __name__ == "__main__":
    menu()
