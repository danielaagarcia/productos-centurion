#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Genera assets/data/productos.json (maestro de productos del sitio) a partir de:
  - el CSV de productos del sistema (registros originales con códigos), y
  - la clasificación comercial definida abajo (líneas, familias y productos).

El JSON resultante es la ÚNICA fuente de datos de productos del sitio
(productos.html, home y catálogo PDF lo leen). Se puede editar a mano; este
script sirve para regenerarlo cuando cambie el maestro del sistema.

Uso:
  python3 catalogo/importar_maestro.py "/ruta/Modelo_capacidad_almacenamiento_v2.xlsm - PRODUCTOS.csv"

ATENCIÓN: regenerar pisa los campos editados a mano en el JSON (descripcion,
imagen, estado). Si se editó el JSON, conviene pasar esos cambios a este script
(tablas CLASIFICACION / IMAGENES / DESCRIPCIONES) antes de regenerar.
"""
import csv, json, os, re, sys, unicodedata
from collections import OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "data", "productos.json")

# ---------------------------------------------------------------------------
# Líneas comerciales (nivel 1) y familias (nivel 2)
# ---------------------------------------------------------------------------
LINEAS = [
    {"id": "especias", "nombre": "Especias y condimentos", "color": "#888B59",
     "concepto": "El sabor de todos los días.",
     "descripcion": "Una amplia variedad de especias, hierbas aromáticas y condimentos para realzar el sabor de las comidas, con diferentes presentaciones que se adaptan a las necesidades de cada comercio.",
     "familias": [
         {"id": "especias-simples", "nombre": "Especias y condimentos simples"},
         {"id": "hierbas", "nombre": "Hierbas y aromáticos"},
         {"id": "mezclas", "nombre": "Mezclas y condimentos preparados"},
         {"id": "salsas-liquidas", "nombre": "Salsas y aderezos líquidos"},
     ]},
    {"id": "instantaneos", "nombre": "Instantáneos", "color": "#E47F33",
     "concepto": "Listo en minutos.",
     "descripcion": "Soluciones prácticas para preparar comidas de todos los días de manera sencilla y rápida.",
     "familias": [
         {"id": "caldos", "nombre": "Caldos"},
         {"id": "sopas", "nombre": "Sopas"},
         {"id": "pure-salsas", "nombre": "Puré y salsas"},
     ]},
    {"id": "reposteria", "nombre": "Repostería", "color": "#AB8CB9",
     "concepto": "Ingredientes para crear.",
     "descripcion": "Ingredientes, aromas y complementos para acompañar la elaboración de preparaciones dulces, desde recetas tradicionales hasta nuevas creaciones.",
     "familias": [
         {"id": "aromas", "nombre": "Aromas y saborizantes"},
         {"id": "cacao", "nombre": "Cacao"},
         {"id": "decoracion", "nombre": "Decoración y complementos"},
         {"id": "ingredientes", "nombre": "Ingredientes y bases"},
     ]},
    {"id": "postres", "nombre": "Postres", "color": "#795A95",
     "concepto": "Un momento dulce.",
     "descripcion": "Preparaciones dulces en polvo para elaborar flanes, gelatinas y postres de manera práctica.",
     "familias": [
         {"id": "flanes", "nombre": "Flanes"},
         {"id": "gelatinas", "nombre": "Gelatinas"},
         {"id": "postres-polvo", "nombre": "Postres en polvo"},
     ]},
]

# ---------------------------------------------------------------------------
# Productos (nivel 3): (linea, familia, nombre comercial, NOMBRE_PROD en CSV, filtro de códigos)
# El filtro permite separar productos que el sistema tiene bajo un mismo nombre.
# ---------------------------------------------------------------------------
# Bajo "CONDIMENTO P/ ARROZ" el sistema mezcla dos productos: la serie 13xx
# (1320-1335) es el condimento para aves; la serie 12xx es el de arroz.
# Confirmado con el listado del sistema (10/12/2026).
# (Especias surtidas tiene su propia serie 1300-1318 bajo otro nombre.)
SERIE_1300 = lambda c: 1300 <= c < 1400
NO_1300 = lambda c: not SERIE_1300(c)
CLASIFICACION = [
    # Especias y condimentos · simples
    ("especias", "especias-simples", "Ají molido", "AJI MOLIDO", None),
    ("especias", "especias-simples", "Ajo en polvo", "AJO EN POLVO", None),
    ("especias", "especias-simples", "Ajo granulado", "AJO GRANULADO", None),
    ("especias", "especias-simples", "Cayena roja triturada", "CAYENA ROJA TRITURADA", None),
    ("especias", "especias-simples", "Comino molido", "COMINO MOLIDO", None),
    ("especias", "especias-simples", "Coriandro", "CORIANDRO", None),
    ("especias", "especias-simples", "Cúrcuma", "CURCUMA", None),
    ("especias", "especias-simples", "Curry", "CURRY", None),
    ("especias", "especias-simples", "Nuez moscada en grano", "NUEZ MOSCADA EN GRANO", None),
    ("especias", "especias-simples", "Nuez moscada molida", "NUEZ MOSCADA MOLIDA", None),
    ("especias", "especias-simples", "Paprika", "PAPRIKA", None),
    ("especias", "especias-simples", "Pimentón ahumado", "PIMENTON AHUMADO", None),
    ("especias", "especias-simples", "Pimentón seleccionado", "PIMENTON SELECCIONADO", None),
    ("especias", "especias-simples", "Pimienta blanca en grano", "PIMIENTA BLANCA EN GRANO", None),
    ("especias", "especias-simples", "Pimienta blanca molida", "PIMIENTA BLANCA MOLIDA", None),
    ("especias", "especias-simples", "Pimienta negra en grano", "PIMIENTA NEGRA EN GRANO", None),
    ("especias", "especias-simples", "Pimienta negra molida", "PIMIENTA NEGRA MOLIDA", None),
    # Especias y condimentos · hierbas
    ("especias", "hierbas", "Albahaca", "ALBAHACA", None),
    ("especias", "hierbas", "Cebolla deshidratada", "CEBOLLA DESHIDRATADA", None),
    ("especias", "hierbas", "Laurel en hojas", "LAUREL EN HOJAS", None),
    ("especias", "hierbas", "Laurel molido", "LAUREL MOLIDO", None),
    ("especias", "hierbas", "Orégano", "OREGANO", None),
    ("especias", "hierbas", "Perejil deshidratado", "PEREJIL DESHIDRATADO", None),
    ("especias", "hierbas", "Romero", "ROMERO", None),
    ("especias", "hierbas", "Tomillo", "TOMILLO", None),
    # Especias y condimentos · mezclas
    ("especias", "mezclas", "Adobo para pizzas", "ADOBO PARA PIZZAS", None),
    ("especias", "mezclas", "Chimichurri deshidratado", "CHIMICHURRI DESHIDRAT", None),
    ("especias", "mezclas", "Condimento para arroz", "CONDIMENTO P/ ARROZ", NO_1300),
    ("especias", "mezclas", "Condimento para aves", "CONDIMENTO P/ ARROZ", SERIE_1300),
    ("especias", "mezclas", "Condimento para empanadas", "CONDIMENTO P/EMPANADAS", None),
    ("especias", "mezclas", "Condimento para guiso y tuco", "CONDIMENTO P/GUISO Y TUCO", None),
    ("especias", "mezclas", "Condimento para pescados", "CONDIMENTO P/PESCADOS", None),
    ("especias", "mezclas", "Especias surtidas", "ESPECIAS SURTIDAS", None),
    ("especias", "mezclas", "Pesto deshidratado", "PESTO DESHIDRATADO", None),
    ("especias", "mezclas", "Provenzal deshidratado", "PROVENZAL DESHIDRATADO", None),
    # Especias y condimentos · líquidos
    ("especias", "salsas-liquidas", "Chimichurri líquido picante", "CHIMICHURRI LIQ PICANTE", None),
    ("especias", "salsas-liquidas", "Chimichurri líquido suave", "CHIMICHURRI LIQ SUAVE", None),
    ("especias", "salsas-liquidas", "Provenzal líquido", "PROVENZAL LIQUIDO", None),
    # Instantáneos
    ("instantaneos", "caldos", "Caldo de carne", "CALDO DE CARNE", None),
    ("instantaneos", "caldos", "Caldo de gallina", "CALDO DE GALLINA", None),
    ("instantaneos", "caldos", "Caldo de verduras", "CALDO DE VERDURAS", None),
    ("instantaneos", "sopas", "Sopa de arvejas", "SOPA DE ARVEJAS", None),
    ("instantaneos", "sopas", "Sopa de choclo", "SOPA DE CHOCLO", None),
    ("instantaneos", "sopas", "Sopa de espárragos", "SOPA DE ESPARRAGOS", None),
    ("instantaneos", "sopas", "Sopa de vegetales", "SOPA DE VEGETALES", None),
    ("instantaneos", "pure-salsas", "Puré de papas instantáneo", "PURE DE PAPAS INSTANTANEO", None),
    ("instantaneos", "pure-salsas", "Salsa blanca", "SALSA BLANCA", None),
    # Repostería
    ("reposteria", "aromas", "Anís en grano", "ANIS EN GRANO", None),
    ("reposteria", "aromas", "Canela en rama", "CANELA EN RAMA", None),
    ("reposteria", "aromas", "Canela molida", "CANELA MOLIDA", None),
    ("reposteria", "aromas", "Clavo de olor en grano", "CLAVO DE OLOR EN GRANO", None),
    ("reposteria", "aromas", "Clavo de olor molido", "CLAVO DE OLOR MOLIDO", None),
    ("reposteria", "aromas", "Extracto de vainilla", "EXTRACTO DE VAINILLA", None),
    ("reposteria", "cacao", "Alimento de cacao", "ALIMENTO DE CACAO", None),
    ("reposteria", "decoracion", "Caramelo líquido", "CARAMELO LIQUIDO", None),
    ("reposteria", "decoracion", "Coco rallado", "COCO RALLADO", None),
    ("reposteria", "decoracion", "Grageas para repostería", "GRAGEAS P/REPOSTERIA", None),
    ("reposteria", "decoracion", "Granas para repostería", "GRANAS P/REPOSTERIA", None),
    ("reposteria", "decoracion", "Pasas de uva sultanina", "PASAS DE UVA SULTANINA", None),
    ("reposteria", "ingredientes", "Azúcar impalpable", "AZUCAR IMPALPABLE", None),
    ("reposteria", "ingredientes", "Azúcar negra", "AZUCAR NEGRA", None),
    ("reposteria", "ingredientes", "Bicarbonato de sodio", "BICARBONATO DE SODIO", None),
    ("reposteria", "ingredientes", "Fécula de maíz", "FECULA DE MAIZ", None),
    ("reposteria", "ingredientes", "Fécula de mandioca", "FECULA DE MANDIOCA", None),
    ("reposteria", "ingredientes", "Harina de arroz", "HARINA DE ARROZ", None),
    ("reposteria", "ingredientes", "Polvo para hornear", "POLVO PARA HORNEAR", None),
    # Postres
    ("postres", "flanes", "Flan de chocolate", "FLAN CHOCOLATE", None),
    ("postres", "flanes", "Flan de vainilla", "FLAN VAINILLA", None),
    ("postres", "gelatinas", "Gelatina de ananá", "GELAT ANANA", None),
    ("postres", "gelatinas", "Gelatina de cereza", "GELAT CEREZA", None),
    ("postres", "gelatinas", "Gelatina de durazno", "GELAT DURAZNO", None),
    ("postres", "gelatinas", "Gelatina de frutilla", "GELAT FRUTILLA", None),
    ("postres", "gelatinas", "Gelatina de naranja", "GELAT NARANJA", None),
    ("postres", "gelatinas", "Gelatina sin sabor", "GELAT SIN SABOR", None),
    ("postres", "postres-polvo", "Postre de chocolate", "POSTRE CHOCOLATE", None),
    ("postres", "postres-polvo", "Postre de vainilla", "POSTRE VAINILLA", None),
]

# Productos de la planilla que NO son alimentos (van a assets/data/complementos.json)
NO_ALIMENTOS = {"ESTANTERIA", "EXHIBIDOR DE MOSTRADOR", "EXHIBIDOR DE PIE"}

# Fotos reales disponibles (solo el envase del producto correcto).
# Los archivos de assets/img/productos que muestran OTRO producto no se usan.
IMAGENES = {
    "aji-molido": "assets/img/productos/sobre-aji.png",
    "albahaca": "assets/img/productos/sobre-albahaca.png",
    "coco-rallado": "assets/img/productos/sobre-coco.png",
    "comino-molido": "assets/img/productos/sobre-comino.png",
    "especias-surtidas": "assets/img/productos/sobre-especias-surtidas.png",
    "oregano": "assets/img/productos/sobre-oregano.png",
    "perejil-deshidratado": "assets/img/productos/sobre-perejil.png",
    "pimenton-seleccionado": "assets/img/productos/sobre-pimenton.png",
    "pure-de-papas-instantaneo": "assets/img/productos/sobre-pure.png",
    "romero": "assets/img/productos/sobre-romero.png",
    "salsa-blanca": "assets/img/productos/sobre-salsa-blanca.png",
}

# Catálogos PDF para descargar (vacío = no se ofrece el botón).
CATALOGO_PDF = OrderedDict([
    ("_nota", "Ruta del catálogo general en PDF que se ofrece para descargar. Vacío = no se muestra el botón. "
              "Para actualizarlo, reemplazar el archivo manteniendo el nombre. Actual: Catálogo General v09 (validado 10/12/2026). "
              "Los PDF anteriores (catalogo-centurion-completo/resumido.pdf) usan la clasificación vieja de 8 líneas."),
    ("general", "assets/catalogo/catalogo-centurion-general.pdf"),
    ("granel", ""),
])

# Descripciones breves validadas por producto (vacío = no se muestra nada).
DESCRIPCIONES = {}


def slugify(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def num(s):
    s = (s or "").strip().replace(",", ".")
    try:
        f = float(s)
        return int(f) if f.is_integer() else f
    except ValueError:
        return None


def fmt(n):
    return str(n).replace(".", ",")


UNIDAD = {"g": "g", "kg": "kg", "cc": "cc", "litro": "L", "uds": "unidades"}

# Tipo de envase normalizado → (id de formato, etiqueta para filtros)
FORMATOS = OrderedDict([
    ("caja", "Cajas"),
    ("estuche", "Estuches"),
    ("paquete", "Paquetes"),
    ("bolsa", "Bolsas"),
    ("botella", "Botellas"),
])


def gramos(peso, u):
    return (peso or 0) * (1000 if u in ("kg", "L") else 1)


def envase_interno(env, peso, u):
    """Regla comercial validada (10/12/2026) para lo que va dentro de una caja:
    líquidos -> botellas; hasta 99 g -> sobres; de 100 g a 1 kg -> paquetes;
    10 kg o más -> bolsas. Fuera de esos rangos no se nombra el envase."""
    if env == "botella" or u in ("cc", "ml", "L"):
        return "botellas"
    g = gramos(peso, u)
    if u not in ("g", "kg") or not g:
        return None
    if g < 100:
        return "sobres"
    if g <= 1000:
        return "paquetes"
    if g >= 10000:
        return "bolsas"
    return None


def presentacion(r):
    """Normaliza una fila del CSV en una presentación comercial."""
    tipo = r["TIPO_ENVASE"].strip().lower()
    env = r.get("Envase", "").strip().lower()
    cant = num(r["CANTIDAD"]) or 1
    peso = num(r["PESO_PRODUCTO"])
    um = r["UNIDAD_MEDIDA"].strip().lower()
    orig = r["PRESENTACION_ORIGINAL"].strip()
    p = {"codigo": r["ID_PROD"].strip(), "presentacion_original": orig}

    if tipo.startswith("estuche"):
        m = re.search(r"(\d+)\s*x\s*([\d,]+)\s*g", r["UNIDAD_MEDIDA"].lower())
        n, c = int(m.group(1)), num(m.group(2))
        # Confirmado 10/12/2026: los caldos vienen en cubos y las sopas en sobres.
        nom = r["NOMBRE_PROD"].strip().upper()
        dentro = "cubos" if nom.startswith("CALDO") else "sobres" if nom.startswith("SOPA") else None
        p.update(formato="estuche", unidades=n, contenido=c, unidad="g",
                 etiqueta=f"Estuche de {n} {dentro} de {fmt(c)} g" if dentro else f"Estuche de {n} × {fmt(c)} g")
    elif tipo.startswith("caja") and cant > 1:
        u = UNIDAD.get(um, um)
        if um == "uds":
            p.update(formato="caja", unidades=cant, contenido=peso, unidad="unidades",
                     etiqueta=f"Caja de {cant} sobres de {peso} unidades")  # nuez moscada: sobres con unidades (10/12/2026)
        else:
            env_txt = envase_interno(env, peso, u)
            et = f"Caja de {cant} {env_txt} de {fmt(peso)} {u}" if env_txt else f"Caja de {cant} × {fmt(peso)} {u}"
            p.update(formato="caja", unidades=cant, contenido=peso, unidad=u, etiqueta=et)
    elif tipo.startswith("caja"):  # una sola unidad a granel
        # Pasas de uva 10 kg: es el único producto que se vende en caja de 10 kg
        # (confirmado 10/12/2026); no se le aplica la regla "10 kg o más = bolsa".
        u = UNIDAD.get(um, um)
        p.update(formato="caja", unidades=1, contenido=peso, unidad=u, etiqueta=f"Caja de {fmt(peso)} {u}")
    elif tipo.startswith("paquete"):
        u = UNIDAD.get(um, um)
        p.update(formato="paquete", unidades=1, contenido=peso, unidad=u, etiqueta=f"Paquete de {fmt(peso)} {u}")
    elif tipo.startswith("bolsa"):
        u = UNIDAD.get(um, um)
        p.update(formato="bolsa", unidades=1, contenido=peso, unidad=u, etiqueta=f"Bolsa de {fmt(peso)} {u}")
    elif tipo.startswith("botella"):
        u = UNIDAD.get(um, um)
        p.update(formato="botella", unidades=1, contenido=peso, unidad=u, etiqueta=f"Botella de {fmt(peso)} {u}")
    else:
        raise ValueError(f"Tipo de envase desconocido: {r['TIPO_ENVASE']} ({r['ID_PROD']})")
    p["granel"] = (r.get("Tipo_envasado", "").strip().lower() == "a granel"
                   or (p["formato"] in ("caja", "bolsa") and p["unidades"] == 1))
    return p


def orden(p):
    """Orden de presentaciones: cajas, estuches, paquetes, botellas, bolsas; luego por tamaño."""
    rank = {"caja": 0, "estuche": 1, "paquete": 2, "botella": 3, "bolsa": 4}[p["formato"]]
    g = p["contenido"] or 0
    if p["unidad"] in ("kg", "L"):
        g *= 1000
    if p["formato"] == "caja" and p["unidades"] == 1:
        rank = 5
    return (rank, g, p["unidades"])


def main(csv_path):
    rows = list(csv.reader(open(csv_path, encoding="utf-8-sig")))
    hi = next(i for i, r in enumerate(rows) if r and r[0].strip() == "ID_PROD")
    head = rows[hi]
    data = [dict(zip(head, r)) for r in rows[hi + 1:] if r and r[0].strip()]
    por_nombre = OrderedDict()
    for r in data:
        por_nombre.setdefault(r["NOMBRE_PROD"].strip(), []).append(r)

    usados = set()
    productos = []
    for linea, familia, nombre, clave, filtro in CLASIFICACION:
        filas = [r for r in por_nombre.get(clave, []) if not filtro or filtro(int(r["ID_PROD"]))]
        if not filas:
            raise SystemExit(f"Sin registros en el CSV para {nombre} ({clave})")
        usados.update(r["ID_PROD"] for r in filas)
        slug = slugify(nombre)
        pres = sorted((presentacion(r) for r in filas), key=orden)
        productos.append(OrderedDict([
            ("id", slug), ("slug", slug), ("nombre", nombre),
            ("linea", linea), ("familia", familia),
            ("descripcion", DESCRIPCIONES.get(slug, "")),
            ("imagen", IMAGENES.get(slug)),
            ("imagen_estado", "real" if slug in IMAGENES else "pendiente"),
            ("estado", "activo"),
            ("rnpa", filas[0].get("R.N.P.A.", "").strip()),
            ("presentaciones", pres),
        ]))

    sobrantes = [r for r in data if r["ID_PROD"] not in usados and r["NOMBRE_PROD"].strip() not in NO_ALIMENTOS]
    if sobrantes:
        raise SystemExit("Registros del CSV sin clasificar: " + ", ".join(f"{r['ID_PROD']} {r['NOMBRE_PROD']}" for r in sobrantes))

    out = OrderedDict([
        ("_info", "Maestro de productos del sitio. Fuente única para productos.html, la home y el catálogo PDF. "
                  "estado: activo | en-desarrollo | inactivo (solo 'activo' se publica). "
                  "imagen_estado: real | pendiente. granel: presentación apta para la futura sección 'Centurión a granel'."),
        ("catalogo_pdf", CATALOGO_PDF),
        ("formatos", [{"id": k, "nombre": v} for k, v in FORMATOS.items()]),
        ("lineas", LINEAS),
        ("productos", productos),
    ])
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    from collections import Counter
    print("OK", OUT)
    print("Productos:", len(productos), dict(Counter(p["linea"] for p in productos)))
    print("Presentaciones:", sum(len(p["presentaciones"]) for p in productos))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
