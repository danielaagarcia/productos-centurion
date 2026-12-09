# Productos del sitio: cómo mantenerlos

## Dónde están los datos

| Archivo | Qué contiene | Dónde se usa |
|---|---|---|
| `assets/data/productos.json` | **Maestro de productos**: 4 líneas, familias, 76 productos y sus presentaciones con códigos | `productos.html`, home (cantidades), `catalogo/build_catalogo.py` |
| `assets/data/complementos.json` | Estanterías, exhibidores y (ocultos) materiales POP | `distribuidores.html`, sección «Soluciones de exhibición y apoyo comercial» |
| `assets/js/catalogo-productos.js` | Arma el listado, buscador, filtros, fichas, cantidades de la home y la sección de exhibición | las páginas de arriba |

No hay productos escritos a mano en el HTML. Para cambiar un producto se edita el JSON y se sube ese archivo.

## Tareas frecuentes

- **Agregar la foto de un producto**: copiar el PNG (fondo transparente) a `assets/img/productos/` y en el producto poner
  `"imagen": "assets/img/productos/archivo.png"` y `"imagen_estado": "real"`.
  Nunca usar la foto de otro producto: si no hay foto, dejar `"imagen": null` (se muestra «Foto en preparación»).
- **Agregar una descripción**: completar `"descripcion"` (solo textos validados).
- **Ocultar un producto** (en desarrollo o discontinuado): `"estado": "en-desarrollo"` o `"inactivo"`.
  Solo `"activo"` aparece en el listado, el buscador, los filtros y los conteos.
- **Producto nuevo** (por ejemplo CentuChoc): agregarlo con `"estado": "en-desarrollo"` y pasarlo a `"activo"` cuando se lance.
- **Ofrecer el catálogo PDF**: completar `catalogo_pdf.general` con la ruta del PDF (por ejemplo `assets/catalogo/centurion-catalogo-general.pdf`). Vacío = no se muestra el botón.
- **Exhibidores**: editar `assets/data/complementos.json`. Los materiales POP están cargados con `"estado": "en-desarrollo"` (no se ven); al validarlos, cambiar el grupo `pop` y sus ítems a `"activo"` y completar imagen, descripción y ficha.

## Regenerar el maestro desde el sistema

```
python3 catalogo/importar_maestro.py "/ruta/Modelo_capacidad_almacenamiento_v2.xlsm - PRODUCTOS.csv"
```

El script valida que cada registro del CSV quede clasificado (si aparece un producto nuevo en el sistema, avisa y hay que sumarlo a la tabla `CLASIFICACION`).
**Atención:** regenerar pisa lo editado a mano en el JSON. Antes, pasar fotos, descripciones y estados a las tablas `IMAGENES`, `DESCRIPCIONES` y `CLASIFICACION` del script.

## Futura sección «Centurión a granel»

Cada presentación tiene `"granel": true/false` (tomado de `Tipo_envasado = A granel` del sistema, más las cajas/bolsas de una sola unidad de 10 kg).
Una página nueva puede listar solo esas presentaciones con `Centurion.presentacionesGranel()` (definido en `assets/js/catalogo-productos.js`), sin duplicar datos. Todavía no hay página ni enlace público.

## Enlaces

- Línea: `productos.html#especias`, `#instantaneos`, `#reposteria`, `#postres`
- Ficha: `productos.html#producto-<slug>` (por ejemplo `#producto-oregano`)
- Las anclas viejas (`#prod-hierbas`, `#prod-salsas`, etc.) redirigen a la línea nueva.

## Probar en local

Los datos se cargan con `fetch`, así que hay que abrir el sitio con un servidor (no con doble clic):

```
python3 -m http.server 8000
```
y entrar a http://localhost:8000/productos.html
