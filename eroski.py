import re
import time
import requests
from bs4 import BeautifulSoup

URL_BUSQUEDA = "https://supermercado.eroski.es/es/search/results/"
CABECERAS = {
    # --- INICIO BLOQUE GENERADO CON IA --- (Cabeceras para simular un navegador real y evitar bloqueos)
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "es-ES,es;q=0.9"
    #--- FIN BLOQUE GENERADO CON IA ---
}

# busquedas = textos a buscar | si = palabras obligatorias | no = palabras prohibidas | si_alguna = al menos una
CESTA_PRODUCTOS = {
    # --- INICIO BLOQUE GENERADO CON IA (Estructura del diccionario de productos y términos de búsqueda) ---
    "leche_entera_1l": {"nombre": "Leche entera brik 1L", "busquedas": ["leche entera brik 1 litro"], "si": ["leche entera", "1 litro"], "no": ["sin lactosa", "pack", "ecol", "fresca", "condensada", "sin gluten"]},
    "huevos_l_12ud": {"nombre": "Huevos grandes L (12 ud)", "busquedas": ["huevos talla L 12", "huevos L docena"], "si": ["huevo", " l "], "si_alguna": [" 12 ud", " 1 docena", " 12 huevos"], "no": ["codorniz", "cocido", " m ", " xl ", " s ", "ecol", " bio ", "campero", "eusko label"]},
    "aceite_oliva_virgen_extra_1l": {"nombre": "Aceite oliva virgen extra 1L", "busquedas": ["aceite oliva virgen extra 1 litro"], "si": ["virgen extra", "1 l"], "no": ["spray", "ecol", "pack", " bio "]},
    "aceite_girasol_1l": {"nombre": "Aceite de girasol 1L", "busquedas": ["aceite girasol 1 litro"], "si": ["girasol", "1 l"], "no": ["oleico", "pack", "spray"]},
    "arroz_redondo_1kg": {"nombre": "Arroz redondo 1kg", "busquedas": ["arroz extra basic 1 kg", "arroz redondo 1 kg"], "si": ["arroz", "1 kg", "basic"], "no": ["integral", "basmati", "vaporizado", "bomba"]},
    "macarrones_1kg": {"nombre": "Macarrones 1kg", "busquedas": ["macarrones 1 kg"], "si": ["macarron", "1 kg"], "no": ["integral", "gluten", "huevo"]},
    "harina_trigo_1kg": {"nombre": "Harina de trigo 1kg", "busquedas": ["harina de trigo 1 kg"], "si": ["harina", "trigo", "1 kg"], "no": ["integral", "reposteria", "fuerza", "ecol", "maiz"]},
    "azucar_blanco_1kg": {"nombre": "Azúcar blanco 1kg", "busquedas": ["azucar eroski 1 kg", "azucar blanquilla 1 kg"], "si": ["azucar", "eroski"], "no": ["moreno", "glas", "estevia", "terron", "integral", "sobres", "sacarina", "edulcorante", "panela", " coco ", "vainilla", " cana ", "sin azucar"]},
    "sal_fina_1kg": {"nombre": "Sal fina 1kg", "busquedas": ["sal fina 1 kg"], "si": [" sal ", "fina", "1 kg"], "no": ["gruesa", "yodada"]},
    "pan_molde_blanco": {"nombre": "Pan de molde blanco con corteza", "busquedas": ["pan de molde blanco", "pan de molde", "pan bimbo molde"], "si": ["pan de molde"], "no": ["sin gluten", "integral", "sin corteza", "tostado", "hamburguesa", "perrito", "centeno", "semillas", "cereales", "sin azucar", "multicereal", "brioche"]},
    "tomate_frito_brik": {"nombre": "Tomate frito (3 briks)", "busquedas": ["tomate frito pack 3 briks", "tomate frito brik"], "si": ["tomate frito"], "si_alguna": ["pack", " x ", "3x", "x3", "3 briks", "3 uds", "3 unidades"], "no": ["ecol", " bio ", "casero", "picante", "chorizo", " bote ", "chili", "aceite de oliva", "sin azucar", "sin sal", "light", " 0 "]},
    "garbanzos_cocidos_tarro": {"nombre": "Garbanzos cocidos tarro", "busquedas": ["garbanzos cocidos tarro"], "si": ["garbanzo", "cocid"], "no": ["chorizo", "espinaca", "verdura"]},
    "atun_latas_pack": {"nombre": "Atún claro (pack latas)", "busquedas": ["atun claro aceite girasol pack"], "si": ["atun claro", "pack"], "no": ["natural", "escabeche", "tomate", "ecol"]},
    "platano_canarias_1kg": {"nombre": "Plátano de Canarias (1kg)", "busquedas": ["platano de canarias"], "si": ["platano", "canarias"], "no": ["macho", "chips"]},
    "manzana_1kg": {"nombre": "Manzana Golden", "busquedas": ["manzana golden"], "si": ["manzana", "golden"], "no": ["zumo", "compota", "pure"]},
    "patata_malla": {"nombre": "Patatas malla", "busquedas": ["patatas malla 3 kg"], "si": ["patata"], "no": ["frita", "chip", "pure", "cocida", "precocinada", "bravas", "dulce", "congelada", "ecol"]},
    "pechuga_pollo_filetes": {"nombre": "Filetes de pechuga de pollo", "busquedas": ["filetes pechuga pollo"], "si": ["pechuga", "filete"], "no": ["pavo", "empanad", "adobad"]},
    "papel_higienico_pack": {"nombre": "Papel higiénico doble rollo", "busquedas": ["papel higienico doble rollo"], "si": ["papel higienico", "doble rollo"], "no": ["humedo"]},
    "detergente_lavadora_marsella": {"nombre": "Detergente líquido Marsella Eroski 3L", "busquedas": ["detergente liquido marsella eroski", "detergente liquido eroski"], "si": ["detergente", "liquido", "marsella", "eroski", "50 dosis"], "no": ["capsula", "polvo", "pods", "discos", "suavizante", "mano"], "litros": 3},
    "lavavajillas_mano": {"nombre": "Lavavajillas a mano verde Eroski 1,3L", "busquedas": ["lavavajillas a mano verde eroski", "lavavajillas mano eroski"], "si": ["lavavajillas", "mano", "verde", "eroski"], "no": ["maquina", "pastilla", "abrillantador", "capsula"]}
    # --- FIN BLOQUE GENERADO CON IA ---
}

def obtener_precio_unitario(candidato): # obtención del precio unitario
    return candidato["precio_unitario"] 

def limpiar_texto(texto): # Se unifica el texto
    texto = texto.lower() # todo minusculas
    # --- INICIO BLOQUE GENERADO CON IA (Quitar tildes, cambiar vocales con tilde por vocales sin tildes) ---
    for con_tilde, sin_tilde in zip("áéíóú", "aeiou"):
        texto = texto.replace(con_tilde, sin_tilde)
    return " " + re.sub(r"[^a-z0-9]+", " ", texto).strip() + " " # solo numeros y letras, fuera espacios sobrantes
    # --- FIN BLOQUE GENERADO CON IA ---

def calcular_unitario(nombre, precio):
    # --- INICIO BLOQUE GENERADO CON IA (Busca el tamaño del producto, numero con ud de medida) ---
    tamano = re.search(r"(\d+(?:[.,]\d+)?)\s*(kg|g|l|litros?|ml)\b", nombre, re.I) # --- FIN BLOQUE GENERADO CON IA ---
    if not tamano: # Si no tiene unidad física de medida
        return precio, "ud" # se devuelve el precio por ud
    cantidad = float(tamano.group(1).replace(",", ".")) # captura 1er ()
    medida = tamano.group(2).lower() # captura 2o ()
    if medida in ("g", "ml"): # pasar a kg, L
        cantidad = cantidad / 1000
    unidad = "kg" if medida in ("kg", "g") else "L" # unifica medida
    return round(precio / cantidad, 2), unidad # precio unitario, 2 dec

def leer_tarjeta(enlace): # Recibe una etiqueta <a> del HTML y extrae el nombre, precio total, precio unitario y unidad
    nombre = enlace.get_text(" ", strip=True) 
    if nombre == "" or nombre == "Mostrar todas las opiniones": # imagen o opinion
        return None
    # Subir por el HTML desde el enlace hasta la caja completa del producto
    tarjeta, texto_tarjeta = enlace, ""
    for i in range(8):
        if tarjeta.parent is None:
            break
        tarjeta = tarjeta.parent
        texto = tarjeta.get_text(" | ", strip=True)
        if "€" in texto and len(texto) < 1200:
            texto_tarjeta = texto
    # --- INICIO BLOQUE GENERADO CON IA ---(Expresiones regulares para extraer el precio del envase y el precio por unidad)
    precio_buscado = re.search(r"Ahora\s*\|\s*(\d+[.,]\d{2})\s*\|\s*€", texto_tarjeta) # busca precio total en el texto_tarjeta
    if not precio_buscado:
        return None
    precio = float(precio_buscado.group(1).replace(",", "."))
    unitario = re.search(r"(?:1|el)\s+(kilo|litro|unidad|docena)\s+a\s+(\d+[.,]\d{2})\s*€", texto_tarjeta, re.I)  # busca precio unitario en el texto_tarjeta
    if unitario: # Saca numero y unidad
        precio_unitario = float(unitario.group(2).replace(",", "."))
        unidad = {"kilo": "kg", "litro": "L", "unidad": "ud", "docena": "docena"}[unitario.group(1).lower()]
    else: # Calcula el precio unitario
        precio_unitario, unidad = calcular_unitario(nombre, precio)
    # --- FIN BLOQUE GENERADO CON IA ---
    return nombre, precio, precio_unitario, unidad

def es_valido(nombre, info): # Comprueba si el producto encontrado en la web cumple los filtros
    n = limpiar_texto(nombre)
    for palabra in info["si"]:
        if palabra not in n:
            return False
    for palabra in info["no"]:
        if palabra in n:
            return False
    if "si_alguna" in info:
        for palabra in info["si_alguna"]:
            if palabra in n:
                return True
        return False
    return True

def consultar_producto(info):
    for texto_busqueda in info["busquedas"]:
        try:
            response = requests.get(URL_BUSQUEDA, params={"q": texto_busqueda}, headers=CABECERAS, timeout=15)
        except Exception as e: # guarda texto del error
            print(f"Error consultando '{texto_busqueda}': {e}") 
            continue
        time.sleep(1.2) # evitar bloqueos
        if response.status_code != 200:
            continue # probar otro nombre
        candidatos = []
        sopa = BeautifulSoup(response.text, "html.parser") # Convertir HTML en arbol navegable
        for enlace in sopa.find_all("a", href=True):
            if "productdetail/" not in enlace["href"]: # si no es un producto pasamos
                continue
            datos = leer_tarjeta(enlace)
            if datos and es_valido(datos[0], info):
                # --- INICIO BLOQUE GENERADO CON IA ---
                id_producto = re.search(r"productdetail/(\d+)", enlace["href"]).group(1)
                # --- FIN BLOQUE GENERADO CON IA ---
                candidatos.append({"nombre": datos[0], "id": id_producto, "precio": datos[1], "precio_unitario": datos[2], "unidad": datos[3]})
        if len(candidatos) > 0:
            return min(candidatos, key=obtener_precio_unitario)
    return None

def extraer_eroski():
    print("--- Iniciando extracción de la cesta de 20 productos EROSKI ---")
    resultados = []
    for canonical_id, info in CESTA_PRODUCTOS.items():
        producto = consultar_producto(info)
        if producto:
            precio, precio_unitario, formato = producto["precio"], producto["precio_unitario"], producto["unidad"]
            if "litros" in info: # Excepción puntual detergente
                precio_unitario = round(precio / info["litros"], 2)
                formato = "L"
            resultados.append({"canonical_id": canonical_id, "nombre": producto["nombre"], "id_supermercado": producto["id"], "precio_euros": precio, "precio_unitario_euros": precio_unitario, "unidad_referencia": formato})
            print(f"[OK] {producto['nombre'][:35]:<35} | {precio:>5.2f} € | ({precio_unitario:.2f} €/{formato})")
        else:
            print(f"[404 / Error] No encontrado: {info['nombre']}")
    print(f"\nProductos obtenidos con éxito: {len(resultados)} / {len(CESTA_PRODUCTOS)}")
    return resultados