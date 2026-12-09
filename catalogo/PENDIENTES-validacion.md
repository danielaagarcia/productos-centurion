# Pendientes de validación: clasificación comercial en la web

## Fuentes
- **No se encontró `Centurion_matriz_editorial_catalogo_v2.xlsx`.** La clasificación (líneas, familias y los 76 productos) se tomó del pedido; los códigos y presentaciones, del CSV `Modelo_capacidad_almacenamiento_v2.xlsm - PRODUCTOS.csv` (versión del 8/12); se contrastó con `Centurion_Catalogo_General_v09.pdf` y coincide. Cuando esté la matriz, comparar.

## Datos de productos
1. **Condimento para aves**: en el sistema figura bajo «CONDIMENTO P/ ARROZ». Se tomaron como aves los códigos 1320, 1321, 1333, 1334 y 1335 (serie 13xx); arroz queda con la serie 12xx (1261, 1265, 1273-1275, 1278). Especias surtidas conserva su serie 1300-1318. Aves no tiene bolsa de 10 kg. Confirmar.
2. **Tipo de unidad dentro de las cajas**: se escribe «sobres» solo cuando el sistema indica envase *Bobina* (y hasta 100 g) y «botellas» cuando indica *Botella*. En el resto se muestra, por ejemplo, «Caja de 10 × 10 g» sin nombrar la unidad. Confirmar si corresponde «sobres», «pouches» u otra en:
   - envase *Pouche*: ajo en polvo, azúcar negra, canela en rama, canela molida, cebolla deshidratada, clavo de olor (grano y molido), cúrcuma, fécula de maíz, fécula de mandioca, harina de arroz, laurel en hojas, laurel molido, nuez moscada en grano, pesto, romero y algunas cajas de pimienta blanca y negra;
   - azúcar impalpable 10 × 200 g y 10 × 500 g (*Bobina*, pero más de 100 g).
3. **Extracto de vainilla y provenzal líquido**: sus cajas no tienen tipo de envase en el sistema (se muestran como «Caja de 12 × 250 cc»). Los chimichurris líquidos sí figuran como botellas. ¿Son botellas?
4. **Caldos**: «Estuche de 12 × 9,5 g»; **sopas**: «Estuche de 5 × 13 g». ¿Cubos o sobres?
5. **Descripciones por producto**: ninguna validada; las fichas muestran solo nombre, línea, familia, presentaciones, códigos y R.N.P.A.
6. **Datos públicos**: confirmar que se pueden mostrar los **códigos de producto** y el **R.N.P.A.** en las fichas.

## Complementos comerciales
7. El código 6203 (Exhibidor de pie) agrupa en la web dos modelos: «Exhibidor mediano de piso» y «Exhibidor de piso con estante superior». ¿Son el mismo artículo?
8. Las dimensiones siguen «A confirmar con el equipo comercial» en estantería, exhibidor mediano y exhibidor con estante (ya estaba así).
9. Los materiales POP (cenefas, wobblers, stoppers, flejes, cabezales, cartelería, lanzamientos y otros) están cargados como «en desarrollo»: no se ven.

## Imágenes
10. **65 de los 76 productos no tienen foto real** (se ve «Foto en preparación»). Fotos reales usadas: ají molido, albahaca, coco rallado, comino molido, especias surtidas (baja resolución), orégano, perejil, pimentón seleccionado, puré de papas, romero y salsa blanca.
11. Varios archivos de `assets/img/productos/` muestran **otro producto** y dejaron de usarse: caja-caldo-gallina, caja-flan, caja-gelatina, caja-sopa-esparrago, frasco-chimichurri, frasco-provenzal, sobre-adobo-pizza, sobre-ajo-polvo, sobre-azucar-impalpable, sobre-cacao, sobre-canela, sobre-cebolla, sobre-chimichurri, sobre-curcuma, sobre-pasas, sobre-pimienta-negra, sobre-vainilla.
12. Las imágenes de líneas de la home (`assets/img/lineas/`) son **composiciones provisorias**: un fondo generado con IA más los sobres reales montados. Postres no tiene foto: se resolvió con un bloque de color. Reemplazar por fotografía publicitaria definitiva cuando exista.

## Identidad y catálogo
13. **Fertigo Pro**: el archivo `assets/fonts/FertigoPro-Regular.woff2` ya estaba en el sitio y ahora se usa en los nombres de líneas y productos (con Roboto Slab como alternativa). Confirmar que la licencia incluye uso web. Si no, borrar el `@font-face` y queda Roboto Slab.
14. **Catálogo PDF**: el botón de descarga quedó oculto. Los PDF anteriores (`assets/catalogo/`) usan la clasificación vieja y el v09 todavía tiene fotos pendientes. Cuando esté el definitivo, cargar su ruta en `productos.json` → `catalogo_pdf.general`.

## Fuera de la web (atención)
15. En la carpeta de subida `centurion-proximamente/assets/img/logos/` hay dos CSV del sistema (PRODUCTOS y Lineas) con EAN y R.N.P.A. **No deben subirse al servidor.**
