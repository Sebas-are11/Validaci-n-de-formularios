# Reporte: Colecciones y Conexión a SQLite

**Objetivo**: Explicar cómo el programa usa colecciones y cómo se implementó la persistencia con SQLite.

## Colecciones
- `dict[int, Producto] productos`: permite buscar, añadir y eliminar productos por ID con complejidad promedio O(1).
- `list[str] historial`: registro de acciones realizadas para auditoría básica.
- `set[str] indice_nombres`: mantiene un índice de nombres normalizados (casefold) para verificar existencia y apoyar búsquedas rápidas.
- `tuple`: cada producto se puede mostrar como tupla inmutable `(id, nombre, cantidad, precio)` para evitar modificaciones accidentales al imprimir.

## SQLite
- Se inicializa la tabla `productos` al crear el inventario.
- Cada operación CRUD actúa sobre memoria y base de datos:
  - `INSERT OR REPLACE` al añadir/actualizar.
  - `DELETE` al eliminar.
- Al iniciar, `cargar_desde_db` sincroniza el diccionario desde SQLite.

## Decisiones de diseño
- Validaciones en `Producto` mediante properties (evitan datos inválidos).
- Persistencia inmediata para evitar inconsistencias entre ejecuciones.
- Búsqueda por nombre con normalización `casefold()` para mejorar coincidencias.
