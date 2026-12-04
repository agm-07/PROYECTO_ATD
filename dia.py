import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import re


# --- INICIO BLOQUE GENERADO CON IA: (Estructura del diccionario de productos y términos de búsqueda) ---
CESTA_PRODUCTOS = {
    "leche_entera_1l": {"nombre": "Leche entera brik 1L", "busqueda": "leche entera"},
    "huevos_l_12ud": {"nombre": "Huevos grandes L (12 ud)", "busqueda": "huevos grandes"},
    "aceite_oliva_virgen_extra_1l": {"nombre": "Aceite oliva virgen extra 1L", "busqueda": "aceite de oliva virgen extra"},
    "aceite_girasol_1l": {"nombre": "Aceite de girasol 1L", "busqueda": "aceite girasol"},
    "arroz_redondo_1kg": {"nombre": "Arroz redondo 1kg", "busqueda": "arroz extra dia"},
    "macarrones_1kg": {"nombre": "Macarrones 1kg", "busqueda": "macarrones"},
    "harina_trigo_1kg": {"nombre": "Harina de trigo 1kg", "busqueda": "harina trigo"},
    "azucar_blanco_1kg": {"nombre": "Azúcar blanco 1kg", "busqueda": "azucar blanco"},
    "sal_fina_1kg": {"nombre": "Sal fina 1kg", "busqueda": "sal fina"},
    "pan_molde_blanco": {"nombre": "Pan de molde blanco con corteza", "busqueda": "pan molde"},
    "tomate_frito_brik": {"nombre": "Tomate frito (3 briks)", "busqueda": "tomate frito"},
    "garbanzos_cocidos_tarro": {"nombre": "Garbanzos cocidos tarro", "busqueda": "garbanzos cocidos"},
    "atun_latas_pack": {"nombre": "Atún claro (pack latas)", "busqueda": "atun claro"},
    "platano_canarias_1kg": {"nombre": "Plátano de Canarias (1kg)", "busqueda": "platano canarias"},
    "manzana_1kg": {"nombre": "Manzana Golden", "busqueda": "manzana golden 1 Kg"},
    "patata_malla": {"nombre": "Patatas 4 Kg", "busqueda": "patatas 4 kg"},
    "pechuga_pollo_filetes": {"nombre": "Filetes de pechuga de pollo", "busqueda": "filetes de pollo"},
    "papel_higienico_pack": {"nombre": "Papel higiénico doble rollo", "busqueda": "papel higienico"},
    "detergente_lavadora_marsella": {"nombre": "Detergente líquido marsella lavadora", "busqueda": "detergente"},
    "lavavajillas_mano": {"nombre": "Lavavajillas concentrado a mano", "busqueda": "lavavajillas"}
}
# --- FIN BLOQUE GENERADO CON IA ---


def extraer_dia():
    print(f"--- Iniciando extracción de la cesta de 20 productos ---")
    resultados = []
    total_cesta = 0.0
    total_relativo_cesta = 0.0

    options = Options()
    driver = webdriver.Chrome(options=options)

    for canonical_id, info in CESTA_PRODUCTOS.items():
        nombre_estandar = info["nombre"]
        termino_busqueda = info["busqueda"]
        
        url = f"https://www.dia.es/search?q={termino_busqueda.replace(' ', '%20')}"
        driver.get(url)
        time.sleep(2.5)

        
        # # Aceptar el aviso de cookies si aparece
        try:
            cookie_button = driver.find_element(By.ID, "onetrust-accept-btn-handler")
            cookie_button.click()
            time.sleep(1)
        except:
            pass
        
        
        nombres = driver.find_elements(By.CLASS_NAME, "search-product-card__product-name")
        precios = driver.find_elements(By.CLASS_NAME, "search-product-card__active-price")
        precios_unitarios = driver.find_elements(By.CLASS_NAME, "search-product-card__price-per-unit")
        
        if nombres and precios:
            nombre_real = nombres[0].text
            
            precio_texto = precios[0].text.replace("€", "").replace(",", ".").strip()
            precio = float(precio_texto)
            
            precio_unitario = precio
            formato = "ud"


            # --- INICIO BLOQUE GENERADO CON IA:(Expresión regular para extraer el precio unitario y la unidad de medida)---
            if precios_unitarios:
                p_unit_texto = precios_unitarios[0].text
                
                match = re.search(r'([\d,\.]+)\s*€\s*/\s*([a-zA-ZáéíóúÁÉÍÓÚ]+)', p_unit_texto)
                if match:
                    precio_unitario = float(match.group(1).replace(",", "."))
                    formato = match.group(2).strip().lower()
            # --- FIN BLOQUE GENERADO CON IA ---
            
            # Ajustes específicos para frutas y detergente
            # Gestión de frutas (plátano y manzana con sus pesos aproximados reales)
            if "platano" in canonical_id:
                precio_por_unidad_estimado = round(precio_unitario * 0.16, 2)  # 160 gramos por pieza
                precio_euros_final = precio_por_unidad_estimado
                precio_unitario_final = precio_unitario
                formato_final = "kg"
            elif "manzana" in canonical_id:
                precio_por_unidad_estimado = round(precio_unitario * 0.25, 2)  # 250 gramos por pieza
                precio_euros_final = precio_por_unidad_estimado
                precio_unitario_final = precio_unitario
                formato_final = "kg"
            elif "detergente" in canonical_id and "marsella" in nombre_real.lower():
                volumen_litros = 3.97
                precio_euros_final = precio
                precio_unitario_final = round(precio / volumen_litros, 2)
                formato_final = "L"
            else:
                precio_euros_final = precio
                precio_unitario_final = precio_unitario
                if "lavado" in formato or "dosis" in formato:
                    formato_final = "L"
                elif "litro" in formato:
                    formato_final = "L"
                elif "kilo" in formato:
                    formato_final = "kg"
                elif "docena" in formato:
                    formato_final = "dc"
                else:
                    formato_final = "ud"

            producto_limpio = {
                "canonical_id": canonical_id,
                "nombre": nombre_real,
                "id_supermercado": "dia_web",
                "precio_euros": precio_euros_final,
                "precio_unitario_euros": precio_unitario_final,
                "unidad_referencia": formato_final
            }
            resultados.append(producto_limpio)
            total_cesta += precio_euros_final
            total_relativo_cesta += precio_unitario_final

            print(f"[OK] {nombre_real[:35]:<35} | {precio_euros_final:>5.2f} € | ({precio_unitario_final:.2f} €/{formato_final})")
        else:
            print(f"[No encontrado] {nombre_estandar}")

        time.sleep(1.2)

    driver.quit()

    print("\n" + "="*50)
    print(f"Productos obtenidos con éxito: {len(resultados)} / {len(CESTA_PRODUCTOS)}")
    print(f"Coste total aproximado de la cesta: {total_cesta:.2f} €")
    print(f"Coste relativo aproximado de la cesta (para comparar): {total_relativo_cesta:.2f} €")
    print("="*50)
    return resultados