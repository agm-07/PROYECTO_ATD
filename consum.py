import requests
import time

CODIGO_POSTAL = "46001"

CABECERAS = {
    #IA (La cabecera usada para determinar el navegador y la dirección)
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    #FIN IA
    "Accept": "application/json",
    "Origin": "https://tienda.consum.es",
    "Referer": "https://tienda.consum.es/"
}


CESTA_PRODUCTOS = {
    #IA (Hemos realizado las primeras filas y la IA ha autocompletado el resto por ser un proceso largo y tedioso, finalmente hemos cambiado los ID erróneos)
    "leche_entera_1l": {"nombre": "Leche entera brik 1L", "id_consum": "7080596"},
    "huevos_l_12ud": {"nombre": "Huevos grandes L (12 ud)", "id_consum": "7098395"},
    "aceite_oliva_virgen_extra_1l": {"nombre": "Aceite oliva virgen extra 1L", "id_consum": "7265705"},
    "aceite_girasol_1l": {"nombre": "Aceite de girasol 1L", "id_consum": "7285166"},
    "arroz_redondo_1kg": {"nombre": "Arroz redondo 1kg", "id_consum": "7022762"},
    "macarrones_1kg": {"nombre": "Macarrones 1kg", "id_consum": "7259104"},
    "harina_trigo_1kg": {"nombre": "Harina de trigo 1kg", "id_consum": "7426091"},
    "azucar_blanco_1kg": {"nombre": "Azúcar blanco 1kg", "id_consum": "2453884"},
    "sal_fina_1kg": {"nombre": "Sal fina 1kg", "id_consum": "7080745"},
    "pan_molde_blanco": {"nombre": "Pan de molde blanco con corteza", "id_consum": "7194884"},
    "tomate_frito_brik": {"nombre": "Tomate frito brik", "id_consum": "7290521"},
    "garbanzos_cocidos_tarro": {"nombre": "Garbanzos cocidos tarro", "id_consum": "7043987"},
    "atun_latas_pack": {"nombre": "Atún claro (pack latas)", "id_consum": "7083236"},
    "platano_canarias_1kg": {"nombre": "Plátano de Canarias (1kg)", "id_consum": "26104"},
    "manzana_1kg": {"nombre": "Manzana Golden (1kg)", "id_consum": "11155"},
    "patata_malla": {"nombre": "Patatas malla", "id_consum": "303677"},
    "pechuga_pollo_filetes": {"nombre": "Filetes de pechuga de pollo", "id_consum": "601609"},
    "papel_higienico_pack": {"nombre": "Papel higiénico", "id_consum": "7216666"},
    "detergente_lavadora_marsella": {"nombre": "Detergente lavadora", "id_consum": "7468317"},
    "lavavajillas_mano": {"nombre": "Lavavajillas concentrado a mano", "id_consum": "7406619"}
    #FIN IA
}

def consultar_producto(id_producto: str):
    url = "https://tienda.consum.es/api/rest/V1.0/catalog/searcher/products"
    params = {
        "q": id_producto,
        "limit": 5,
        "showRecommendations": "false",
        "showProducts": "true",
        "showRecipes": "false"
    }
    
    try:
        response = requests.get(url, params=params, headers=CABECERAS, timeout=10)
        if response.status_code == 200:
            datos = response.json()
            #IA (busca las categorias en el JSON, y si no existen devuelve un elemento vacio del tipo correspondiente)
            productos = datos.get("catalog", {}).get("products", [])
            #FIN IA
            for prod in productos:
                if str(prod.get("id")) == str(id_producto):
                    return prod
            if productos:
                return productos[0]
        return None
    #IA (Nos recomendó esta excepción)
    except Exception as e:
        print(f"Error consultando ID {id_producto}: {e}")
        return None
    #FIN IA

def extraer_consum():
    print(f"--- Iniciando extracción de la cesta de 20 productos CONSUM por ID (CP: {CODIGO_POSTAL}) ---")
    resultados = []
    total_cesta = 0.0
    total_relativo_cesta = 0.0

    for canonical_id, info in CESTA_PRODUCTOS.items():
        id_con = str(info["id_consum"])
        nombre_estandar = info["nombre"]
        
        producto = consultar_producto(id_con)
        
        if producto:
            nombre_real = producto.get("productData", {}).get("name", nombre_estandar)
            id_real = str(producto.get("id", id_con))
            price_data = producto.get("priceData", {})
            
            # IA (Obtención precios)
            precios_lista = price_data.get("prices", [])
            if precios_lista and isinstance(precios_lista, list):
                valor_info = precios_lista[0].get("value", {})
                precio = float(valor_info.get("centAmount", 0.0))
                precio_unitario = float(valor_info.get("centUnitAmount", precio))
            else:
                precio = float(price_data.get("value", 0.0))
                precio_unitario = float(price_data.get("unitPrice", precio))
            #FIN IA

        
            formato_raw = str(price_data.get("unitPriceUnitType", "ud")).lower()

            if "docena" in formato_raw or "dc" in formato_raw:
                precio_unitario = precio
                formato = "dc"
            elif canonical_id == "detergente_lavadora_marsella" or "lavado" in formato_raw or "lv" in formato_raw:
                litros_botella = 3.0
                precio_unitario = round(precio / litros_botella, 2)
                formato = "L"
            elif "l" in formato_raw:
                formato = "L"
            elif "kilo" in formato_raw or "kg" in formato_raw:
                formato = "kg"
            else:
                formato = "ud"

            producto_limpio = {
                "canonical_id": canonical_id,
                "nombre": nombre_real,
                "id_supermercado": id_real,
                "precio_euros": precio,
                "precio_unitario_euros": precio_unitario,
                "unidad_referencia": formato
            }
            resultados.append(producto_limpio)
            total_cesta += precio
            total_relativo_cesta += precio_unitario

            print(f"[OK] {nombre_real[:35]:<35} | {precio:>5.2f} € | ({precio_unitario:.2f} €/{formato})")
        else:
            print(f"[404 / Error] No encontrado ID {id_con} ({nombre_estandar})")

        time.sleep(1.2)

    print("\n" + "="*50)
    print(f"Productos obtenidos con éxito: {len(resultados)} / {len(CESTA_PRODUCTOS)}")
    print(f"Coste total aproximado de la cesta: {total_cesta:.2f} €")
    print(f"Coste relativo aproximado de la cesta: {total_relativo_cesta:.2f} €")
    print("="*50)

    return resultados