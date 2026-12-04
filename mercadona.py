import requests
import time


CODIGO_POSTAL = "46001"
CABECERAS = {
    #IA (Las cabeceras usadas para determinar el navegador y la dirección)
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    #FIN IA
    "Accept": "application/json"
}

CESTA_PRODUCTOS = {
    #IA (Hemos realizado las primeras filas y la IA ha autocompletado el resto por ser un proceso largo y tedioso, finalmente hemos cambiado los ID erróneos)
    "leche_entera_1l": {"nombre": "Leche entera brik 1L", "id_mercadona": "10379"},
    "huevos_l_12ud": {"nombre": "Huevos grandes L (12 ud)", "id_mercadona": "31504"},
    "aceite_oliva_virgen_extra_1l": {"nombre": "Aceite oliva virgen extra 1L", "id_mercadona": "4740"},
    "aceite_girasol_1l": {"nombre": "Aceite de girasol 1L", "id_mercadona": "4040"},
    "arroz_redondo_1kg": {"nombre": "Arroz redondo 1kg", "id_mercadona": "5044"},
    "macarrones_1kg": {"nombre": "Macarrones 1kg", "id_mercadona": "6250"},
    "harina_trigo_1kg": {"nombre": "Harina de trigo 1kg", "id_mercadona": "29100"},
    "azucar_blanco_1kg": {"nombre": "Azúcar blanco 1kg", "id_mercadona": "19897"},
    "sal_fina_1kg": {"nombre": "Sal fina 1kg", "id_mercadona": "19731"},
    "pan_molde_blanco": {"nombre": "Pan de molde blanco con corteza", "id_mercadona": "13810"},
    "tomate_frito_brik": {"nombre": "Tomate frito (3 briks)", "id_mercadona": "17132"},
    "garbanzos_cocidos_tarro": {"nombre": "Garbanzos cocidos tarro", "id_mercadona": "26029"},
    "atun_latas_pack": {"nombre": "Atún claro (pack latas)", "id_mercadona": "18092"},
    "platano_canarias_1kg": {"nombre": "Plátano de Canarias (1kg)", "id_mercadona": "3819"},
    "manzana_1kg": {"nombre": "Manzana Golden", "id_mercadona": "3028"},
    "patata_malla": {"nombre": "Patatas malla (3kg)", "id_mercadona": "69166"},
    "pechuga_pollo_filetes": {"nombre": "Filetes de pechuga de pollo", "id_mercadona": "2787"},
    "papel_higienico_pack": {"nombre": "Papel higiénico doble rollo", "id_mercadona": "47818"},
    "detergente_lavadora_marsella": {"nombre": "Detergente líquido marsella lavadora", "id_mercadona": "18795"},
    "lavavajillas_mano": {"nombre": "Lavavajillas concentrado a mano", "id_mercadona": "35998"}
    #FIN IA
}

def consultar_producto(id_producto: str):
    url = f"https://tienda.mercadona.es/api/products/{id_producto}/"
    params = {"postal_code": CODIGO_POSTAL}
    
    try:
        response = requests.get(url, params=params, headers=CABECERAS, timeout=10)
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 404:
            return None
        else:
            print(f"Error {response.status_code} al consultar el ID {id_producto}")
            return None
    #IA (Nos recomendó esta excepción)
    except Exception as e:
        print(f"Excepción de conexión en ID {id_producto}: {e}")
        return None
    #FIN IA

def extraer_mercadona():
    print(f"--- Iniciando extracción de la cesta de 20 productos (CP: {CODIGO_POSTAL}) ---")
    resultados = []
    total_cesta = 0.0
    total_relativo_cesta= 0.0

    for canonical_id, info in CESTA_PRODUCTOS.items():
        id_merc = info["id_mercadona"]
        nombre_estandar = info["nombre"]
        
        datos = consultar_producto(id_merc)
        
        if datos:
            nombre_real = datos.get("display_name", nombre_estandar)
            precio_info = datos.get("price_instructions", {})
            precio = float(precio_info.get("unit_price", 0.0))
            formato = precio_info.get("reference_format", "ud")
            precio_unitario = float(precio_info.get("bulk_price", precio))
            if formato == "dc":
                precio_unitario = precio  # Serán 3.05 € / docena
            elif formato == "lv":
                formato = "L"
            producto_limpio = {
                "canonical_id": canonical_id,
                "nombre": nombre_real,
                "id_supermercado": id_merc,
                "precio_euros": precio,
                "precio_unitario_euros": precio_unitario,
                "unidad_referencia": formato
            }
            resultados.append(producto_limpio)
            total_cesta += precio
            total_relativo_cesta += precio_unitario

            print(f"[OK] {nombre_real[:35]:<35} | {precio:>5.2f} € | ({precio_unitario:.2f} €/{formato})")
        else:
            print(f"[404 / Error] No encontrado ID {id_merc} ({nombre_estandar})")

        time.sleep(1.2)

    print("\n" + "="*50)
    print(f"Productos obtenidos con éxito: {len(resultados)} / {len(CESTA_PRODUCTOS)}")
    print(f"Coste total aproximado de la cesta: {total_cesta:.2f} €")
    print(f"Coste relativo aproximado de la cesta (para comparar): {total_relativo_cesta:.2f} €")
    print("="*50)

    return resultados