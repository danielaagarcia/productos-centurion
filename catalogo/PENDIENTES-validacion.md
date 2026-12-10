# Pendientes de validación: clasificación comercial en la web

## Fuentes
- **No se encontró `Centurion_matriz_editorial_catalogo_v2.xlsx`.** La clasificación (líneas, familias y los 76 productos) se tomó del pedido; los códigos y presentaciones, del CSV `Modelo_capacidad_almacenamiento_v2.xlsm - PRODUCTOS.csv` (versión del 8/12); se contrastó con `Centurion_Catalogo_General_v09.pdf` y coincide. Cuando esté la matriz, comparar.

## Datos de productos
1. ~~**Condimento para aves**~~ — **Confirmado (10/12/2026)** con el listado del sistema: aves = 1320, 1321, 1333, 1334, 1335; arroz = 1261, 1265, 1273, 1274, 1275, 1278. Coincide con lo cargado. Aves no tiene bolsa de 10 kg.
2. ~~**Tipo de unidad dentro de las cajas**~~ — **Confirmado (10/12/2026)**, regla comercial: hasta 99 g → sobres; de 100 g a 1 kg → paquetes; 10 kg o más → bolsas; líquidos (vainilla, chimichurris líquidos, provenzal líquido, caramelo) → botellas. Aplicada en `importar_maestro.py` (`envase_interno`). Excepción: las pasas de uva de 10 kg se venden en **caja** (único producto de 10 kg en caja); se muestran como «Caja de 10 kg». Nuez moscada en grano: sobres con unidades («Caja de 10 sobres de 2 unidades»).
3. ~~**Extracto de vainilla y provenzal líquido**~~ — **Confirmado (10/12/2026)**: son botellas (incluido en la regla del punto 2).
4. ~~**Caldos y sopas**~~ — **Confirmado (10/12/2026)**: caldos = estuches con cubos («Estuche de 12 cubos de 9,5 g»); sopas = estuches con sobres («Estuche de 5 sobres de 13 g»).
5. **Descripciones por producto**: ninguna validada; las fichas muestran solo nombre, línea, familia, presentaciones, códigos y R.N.P.A.
6. ~~**Datos públicos**~~ — **Confirmado (10/12/2026)**: se muestran los códigos de producto y el R.N.P.A. en las fichas (los 76 tienen R.N.P.A. cargado).

## Complementos comerciales
7. El código 6203 (Exhibidor de pie) agrupa en la web dos modelos: «Exhibidor mediano de piso» y «Exhibidor de piso con estante superior». ¿Son el mismo artículo?
8. Las dimensiones siguen «A confirmar con el equipo comercial» en estantería, exhibidor mediano y exhibidor con estante (ya estaba así).
9. Los materiales POP (cenefas, wobblers, stoppers, flejes, cabezales, cartelería, lanzamientos y otros) están cargados como «en desarrollo»: no se ven.

## Imágenes
10. **65 de los 76 productos no tienen foto real** (se ve «Foto en preparación»). Fotos reales usadas: ají molido, albahaca, coco rallado, comino molido, especias surtidas (baja resolución), orégano, perejil, pimentón seleccionado, puré de papas, romero y salsa blanca.
11. Varios archivos de `assets/img/productos/` muestran **otro producto** y dejaron de usarse: caja-caldo-gallina, caja-flan, caja-gelatina, caja-sopa-esparrago, frasco-chimichurri, frasco-provenzal, sobre-adobo-pizza, sobre-ajo-polvo, sobre-azucar-impalpable, sobre-cacao, sobre-canela, sobre-cebolla, sobre-chimichurri, sobre-curcuma, sobre-pasas, sobre-pimienta-negra, sobre-vainilla.
12. Las imágenes de líneas de la home (`assets/img/lineas/`) son **composiciones provisorias**: un fondo generado con IA más los sobres reales montados. Postres no tiene foto: se resolvió con un bloque de color. Reemplazar por fotografía publicitaria definitiva cuando exista.

## Identidad y catálogo
13. ~~**Fertigo Pro**~~ — **Confirmado (10/12/2026)**: la licencia cubre el uso web.
14. ~~**Catálogo PDF**~~ — **Resuelto (10/12/2026)**: se publica el Catálogo General v09 como `assets/catalogo/catalogo-centurion-general.pdf`; el botón «Descargar catálogo PDF» de Productos queda visible. Para actualizarlo, reemplazar ese archivo con el mismo nombre.

## Fuera de la web (atención)
15. En la carpeta de subida `centurion-proximamente/assets/img/logos/` hay dos CSV del sistema (PRODUCTOS y Lineas) con EAN y R.N.P.A. **No deben subirse al servidor.**
