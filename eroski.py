import re, time, unicodedata                          # re: expresiones regulares | time: pausas | unicodedata: quitar acentos
from urllib.parse import quote_plus                   # convierte "leche entera" en "leche+entera" para la URL
import requests                                       # peticiones HTTP a la web
from bs4 import BeautifulSoup                         # lectura del HTML

# ---------------------------------------------------------------- 1. CONFIGURACIÓN
CABECERAS = {                                         # nos identificamos como un Edge normal
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36 Edg/124.0.0.0",
    "Accept-Language": "es-ES,es;q=0.9"}
URL_BUSQUEDA = "https://supermercado.eroski.es/es/search/results/?q={q}"   # {q} = texto buscado
# Cada producto: busqueda = textos a buscar (se prueban en orden)
#                si = palabras que TODAS deben salir en el nombre | no = palabras que NINGUNA puede salir
#                si_alguna (opcional) = al menos UNA debe salir
# Las palabras van en minúsculas y sin acentos. Un espacio alrededor (" l ") = palabra suelta.
CESTA = {
    "leche_entera_1l": {"nombre": "Leche entera brik 1L", "busqueda": ["leche entera brik 1 litro"],
        "si": ["leche entera", "1 litro"], "no": ["sin lactosa", "pack", "ecol", "fresca", "condensada", "sin gluten"]},
    "huevos_l_12ud": {"nombre": "Huevos grandes L (12 ud)", "busqueda": ["huevos talla L 12", "huevos L docena"],
        "si": ["huevo", " l "], "si_alguna": [" 12 ud", " 1 docena", " 12 huevos"],
        "no": ["codorniz", "cocido", " m ", " xl ", " s ", "ecol", " bio ", "campero", "eusko label"]},
    "aceite_oliva_virgen_extra_1l": {"nombre": "Aceite oliva virgen extra 1L", "busqueda": ["aceite oliva virgen extra 1 litro"],
        "si": ["virgen extra", "1 l"], "no": ["spray", "ecol", "pack", " bio "]},
    "aceite_girasol_1l": {"nombre": "Aceite de girasol 1L", "busqueda": ["aceite girasol 1 litro"],
        "si": ["girasol", "1 l"], "no": ["oleico", "pack", "spray"]},
     "arroz_redondo_1kg": {"nombre": "Arroz redondo 1kg", "busqueda": ["arroz extra basic 1 kg", "arroz redondo 1 kg"],
        "si": ["arroz", "1 kg", "basic"], "no": ["integral", "basmati", "vaporizado", "bomba"]},
    "macarrones_1kg": {"nombre": "Macarrones 1kg", "busqueda": ["macarrones 1 kg"],
        "si": ["macarron", "1 kg"], "no": ["integral", "gluten", "huevo"]},
    "harina_trigo_1kg": {"nombre": "Harina de trigo 1kg", "busqueda": ["harina de trigo 1 kg"],
        "si": ["harina", "trigo", "1 kg"], "no": ["integral", "reposteria", "fuerza", "ecol", "maiz"]},
    "azucar_blanco_1kg": {"nombre": "Azúcar blanco 1kg", "busqueda": ["azucar eroski 1 kg", "azucar blanquilla 1 kg"],
        "si": ["azucar", "eroski"], "no": ["moreno", "glas", "estevia", "terron", "integral", "sobres", "sacarina",
                                           "edulcorante", "panela", " coco ", "vainilla", " cana ", "sin azucar"]},
    "sal_fina_1kg": {"nombre": "Sal fina 1kg", "busqueda": ["sal fina 1 kg"],
        "si": [" sal ", "fina", "1 kg"], "no": ["gruesa", "yodada"]},
    "pan_molde_blanco": {"nombre": "Pan de molde blanco con corteza", "busqueda": ["pan de molde blanco", "pan de molde", "pan bimbo molde"],
        "si": ["pan de molde"], "no": ["sin gluten", "integral", "sin corteza", "tostado", "hamburguesa", "perrito",
                                       "centeno", "semillas", "cereales", "sin azucar", "multicereal", "brioche"]},
    "tomate_frito_brik": {"nombre": "Tomate frito (3 briks)", "busqueda": ["tomate frito pack 3 briks", "tomate frito brik"],
        "si": ["tomate frito"], "si_alguna": ["pack", " x ", "3x", "x3", "3 briks", "3 uds", "3 unidades"],
        "no": ["ecol", " bio ", "casero", "picante", "chorizo", " bote ", "chili", "aceite de oliva",
               "sin azucar", "sin sal", "light", " 0 "]},
    "garbanzos_cocidos_tarro": {"nombre": "Garbanzos cocidos tarro", "busqueda": ["garbanzos cocidos tarro"],
        "si": ["garbanzo", "cocid"], "no": ["chorizo", "espinaca", "verdura"]},
    "atun_latas_pack": {"nombre": "Atún claro (pack latas)", "busqueda": ["atun claro aceite girasol pack"],
        "si": ["atun claro", "pack"], "no": ["natural", "escabeche", "tomate", "ecol"]},
    "platano_canarias_1kg": {"nombre": "Plátano de Canarias (1kg)", "busqueda": ["platano de canarias"],
        "si": ["platano", "canarias"], "no": ["macho", "chips"]},
    "manzana_1kg": {"nombre": "Manzana Golden", "busqueda": ["manzana golden"],
        "si": ["manzana", "golden"], "no": ["zumo", "compota", "pure"]},
    "patata_malla": {"nombre": "Patatas malla", "busqueda": ["patatas malla 3 kg"],
        "si": ["patata"], "no": ["frita", "chip", "pure", "cocida", "precocinada", "bravas", "dulce", "congelada", "ecol"]},
    "pechuga_pollo_filetes": {"nombre": "Filetes de pechuga de pollo", "busqueda": ["filetes pechuga pollo"],
        "si": ["pechuga", "filete"], "no": ["pavo", "empanad", "adobad"]},
    "papel_higienico_pack": {"nombre": "Papel higiénico doble rollo", "busqueda": ["papel higienico doble rollo"],
        "si": ["papel higienico", "doble rollo"], "no": ["humedo"]},
        "detergente_lavadora_marsella": {"nombre": "Detergente líquido Marsella Eroski 3L", "busqueda": ["detergente liquido marsella eroski", "detergente liquido eroski"],
        "si": ["detergente", "liquido", "marsella", "eroski", "50 dosis"], "no": ["capsula", "polvo", "pods", "discos", "suavizante", "mano"],
        "litros": 3},
    "lavavajillas_mano": {"nombre": "Lavavajillas a mano verde Eroski 1,3L", "busqueda": ["lavavajillas a mano verde eroski", "lavavajillas mano eroski"],
        "si": ["lavavajillas", "mano", "verde", "eroski"], "no": ["maquina", "pastilla", "abrillantador", "capsula"]},
}

# Patrones para leer el texto de cada tarjeta de producto
RE_PRECIO = re.compile(r"Ahora\s*\|\s*(\d+[.,]\d{2})\s*\|\s*€")                       # "Ahora | 4,05 | €"  -> precio del envase
RE_UNITARIO = re.compile(r"1\s+(KILO|LITRO|UNIDAD|DOCENA)\s+A\s+(\d+[.,]\d{2})\s*€", re.I)  # "1 KILO A 14,46 €" -> precio por kg/l/ud
RE_TAMANO = re.compile(r"(\d+(?:[.,]\d+)?)\s*(kg|g|l|litros?|ml)\b", re.I)            # "brik 1 litro", "paquete 820 g"
RE_DOSIS = re.compile(r"(\d+)\s*dosis", re.I)                                          # "garrafa 70 dosis"
UNIDADES = {"kilo": "kg", "litro": "l", "unidad": "ud", "docena": "docena"}            # nombre de la web -> abreviatura
BASURA = {"Previous", "Next", "Cerrar"}                                                # botones del carrusel de fotos

# ---------------------------------------------------------------- 2. FUNCIONES
def limpiar(texto):                                                  # "Azúcar, 1 kg" -> " azucar 1 kg "
    texto = unicodedata.normalize("NFD", texto)                      # separa letra y acento (á -> a + ´)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn").lower()  # quita acentos y pasa a minúsculas
    return " " + re.sub(r"[^a-z0-9]+", " ", texto).strip() + " "     # signos -> espacios; espacios en los extremos

def precio_unitario(nombre, precio):                                 # calcula €/kg o €/l cuando la tarjeta no lo trae
    m = RE_TAMANO.search(nombre)                                     # busca el tamaño en el nombre
    if m:
        cantidad, unidad = float(m.group(1).replace(",", ".")), m.group(2).lower()
        if unidad == "kg": return round(precio / cantidad, 2), "kg"
        if unidad == "g":  return round(precio / (cantidad / 1000), 2), "kg"   # gramos -> kilos
        if unidad == "ml": return round(precio / (cantidad / 1000), 2), "l"    # ml -> litros
        return round(precio / cantidad, 2), "l"                      # l / litro / litros
    m = RE_DOSIS.search(nombre)                                      # detergentes: precio por dosis
    if m: return round(precio / int(m.group(1)), 2), "dosis"
    return precio, "ud"                                              # sin tamaño: precio tal cual

def leer_tarjeta(enlace):                                            # devuelve (nombre, precio, precio_unitario, unidad) o None
    tarjeta = enlace
    for _ in range(6):                                               # sube por el HTML hasta la "caja" completa del producto
        tarjeta = tarjeta.parent
        texto = tarjeta.get_text(" | ", strip=True)                  # todo el texto de la caja separado por " | "
        if "€" in texto and len(texto) < 700: break                  # caja con precio y de tamaño razonable
    trozos = [t for t in texto.split(" | ") if t not in BASURA and not t.isupper() and len(t) >= 4]  # quita botones y carteles "ENVÍO GRATIS"
    m = RE_PRECIO.search(texto)                                      # precio del envase
    if not trozos or not m: return None                              # tarjeta sin nombre o sin precio: se ignora
    nombre, precio = trozos[0], float(m.group(1).replace(",", "."))  # el primer trozo limpio es el nombre
    u = RE_UNITARIO.search(texto)                                    # ¿la tarjeta trae el precio por kg/l?
    if u: pu, unidad = float(u.group(2).replace(",", ".")), UNIDADES[u.group(1).lower()]
    else: pu, unidad = precio_unitario(nombre, precio)               # si no, lo calculamos con el tamaño del nombre
    if unidad == "ud" and RE_DOSIS.search(nombre): pu, unidad = precio_unitario(nombre, precio)  # detergente: €/dosis
    return nombre, precio, pu, unidad

def buscar_producto(busquedas, si, no, si_alguna=None, unidad_exigida=None):   # unidad_exigida: "l", "kg"... (opcional)
    for texto in busquedas:                                          # prueba cada búsqueda hasta encontrar algo
        r = requests.get(URL_BUSQUEDA.format(q=quote_plus(texto)), headers=CABECERAS, timeout=15)
        time.sleep(1.2)                                              # pausa para que la web no nos bloquee
        if r.status_code != 200: continue                            # error HTTP: probamos la siguiente búsqueda
        candidatos, vistos = [], set()
        for enlace in BeautifulSoup(r.text, "html.parser").select('a[href*="productdetail"]'):  # cada producto = un enlace a su ficha
            id_prod = re.search(r"productdetail/(\d+)", enlace["href"]).group(1)  # ID numérico del producto
            datos = leer_tarjeta(enlace)
            if id_prod in vistos or not datos: continue              # repetido o ilegible
            vistos.add(id_prod)
            nombre, precio, pu, unidad = datos
            n = limpiar(nombre)                                      # nombre sin acentos para comparar
            if (all(p in n for p in si)                              # tiene todas las palabras obligatorias
                    and not any(p in n for p in no)                  # no tiene ninguna prohibida
                    and (not si_alguna or any(p in n for p in si_alguna))   # y al menos una de si_alguna
                    and (not unidad_exigida or unidad == unidad_exigida)):  # y, si se pide, su precio unitario está en esa unidad
                            candidatos.append({"nombre": nombre, "id": id_prod, "precio": precio, "pu": pu, "unidad": unidad})
        if candidatos: return min(candidatos, key=lambda c: c["pu"])  # el de menor precio por kg/l: la marca blanca más barata
    return None                                                      # ninguna búsqueda dio resultado válido

# ---------------------------------------------------------------- 3. PROGRAMA PRINCIPAL
def extraer_eroski():
    print("--- Iniciando extracción de la cesta de 20 productos en Eroski ---")
    resultados, total = [], 0.0
    for canonical_id, info in CESTA.items():                         # recorre los 20 productos
        d = buscar_producto(info["busqueda"], info["si"], info["no"], info.get("si_alguna"), info.get("unidad"))
        if d and info.get("litros"):                                 # producto con litros conocidos: €/l = precio del envase / litros
            d["pu"], d["unidad"] = round(d["precio"] / info["litros"], 2), "l"
        if d:
            resultados.append({"canonical_id": canonical_id, "nombre": d["nombre"], "id_supermercado": d["id"],
                               "precio_euros": d["precio"], "precio_unitario_euros": d["pu"], "unidad_referencia": d["unidad"]})
            total += d["precio"]
            print(f"[OK] {d['nombre'][:70]:<70} | {d['precio']:>5.2f} € | ({d['pu']:.2f} €/{d['unidad']})")
        else:
            print(f"[404 / Error] No encontrado: {info['nombre']}")

    print(f"\nProductos obtenidos: {len(resultados)} / {len(CESTA)} | Coste total aproximado: {total:.2f} €")

    return resultados