# Sistema Avanzado de Gestión de Inventario (Consola, POO, Colecciones, SQLite)

Este proyecto de consola implementa un **sistema de inventario** para una tienda (ferretería / panadería / librería, etc.) aplicando **POO**, **colecciones de Python** y **persistencia en SQLite**.

## Estructura
```
inventario_avanzado/
├── inventory.py        # Clases Producto e Inventario + menú
├── main.py             # Punto de entrada
├── database/
│   └── inventario.db   # Se crea automáticamente si no existe
├── docs/
│   └── reporte_colecciones_sqlite.md
├── requirements.txt    # Solo sqlite3 estándar (no requiere instalar)
└── .gitignore
```

## Cómo ejecutar
```bash
# (Opcional) Crear entorno virtual
python -m venv venv
# Activar (Windows)
venv\Scripts\activate
# Activar (Linux/Mac)
source venv/bin/activate

# Ejecutar
python main.py
```

## Operaciones disponibles (CRUD + utilidades)
1. Añadir producto (ID, nombre, cantidad, precio)
2. Eliminar producto por ID
3. Actualizar cantidad o precio
4. Buscar por nombre (parcial, no sensible a mayúsculas/minúsculas)
5. Mostrar todos los productos
6. Resumen del inventario (conteo y valoración total)

## Colecciones usadas
- **dict** (`self.productos`) para acceso O(1) por ID.
- **list** (`self.historial`) para un registro de acciones.
- **set** (`self.indice_nombres`) para verificaciones rápidas de existencia por nombre.
- **tuple** (salida `como_tupla`) para mostrar datos inmutables en consola.

## SQLite
- Base de datos: `database/inventario.db`
- Tabla: `productos(id INTEGER PRIMARY KEY, nombre TEXT, cantidad INTEGER, precio REAL)`
- Se crean automáticamente si no existen.
- Las operaciones CRUD actualizan la base de datos y la memoria en espejo.

## Diseño y decisiones
- Se usan **properties** para validar ID, nombre, cantidad y precio.
- La clase `Inventario` sincroniza los cambios con SQLite de forma inmediata (simple y segura).
- Búsqueda por nombre implementada por contención (útil para catálogos medianos).

## Pruebas rápidas
- Añade varios productos y observa `Mostrar todos` + `Resumen`.
- Reinicia el programa y comprueba que los datos persisten (SQLite).

---

© Proyecto educativo – tono estudiantil, claro y sin plagio.
