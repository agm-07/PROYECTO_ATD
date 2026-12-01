import os
from datetime import date
import pandas as pd

# ایمپورت کردن توابع استخراج از ۴ فایل خودتان
# (فرض بر این است که اسم فایل‌ها را اینطور گذاشته‌اید و تابع main هر کدام resultados را برمی‌گرداند)
from mercadona import extraer_mercadona
from consum import extraer_consum
from eroski import extraer_eroski
from dia import extraer_dia

# نام‌های استاندارد و یکسان برای حذف نیاز به OpenRefine
NOMBRES_CANONICOS = {
    "leche_entera_1l": "Leche entera 1L",
    "huevos_l_12ud": "Huevos grandes L (12 ud)",
    "aceite_oliva_virgen_extra_1l": "Aceite de oliva virgen extra 1L",
    "aceite_girasol_1l": "Aceite de girasol 1L",
    "arroz_redondo_1kg": "Arroz redondo 1kg",
    "macarrones_1kg": "Macarrones 1kg",
    "harina_trigo_1kg": "Harina de trigo 1kg",
    "azucar_blanco_1kg": "Azúcar blanco 1kg",
    "sal_fina_1kg": "Sal fina 1kg",
    "pan_molde_blanco": "Pan de molde blanco",
    "tomate_frito_brik": "Tomate frito (pack 3)",
    "garbanzos_cocidos_tarro": "Garbanzos cocidos",
    "atun_latas_pack": "Atún claro (pack)",
    "platano_canarias_1kg": "Plátano de Canarias",
    "manzana_1kg": "Manzana Golden",
    "patata_malla": "Patatas malla",
    "pechuga_pollo_filetes": "Filetes de pechuga de pollo",
    "papel_higienico_pack": "Papel higiénico doble rollo",
    "detergente_lavadora_marsella": "Detergente líquido Marsella",
    "lavavajillas_mano": "Lavavajillas concentrado mano"
}

def limpiar_datos(df):
    """پاک‌سازی و یکسان‌سازی خودکار داده‌ها به جای OpenRefine"""
    # 1. یکسان‌سازی واحدهای اندازه‌گیری (همه حروف کوچک و استاندارد)
    mapa_unidades = {
        "litro": "l", "litros": "l", "lv": "l",
        "kilo": "kg", "kilos": "kg",
        "docena": "dc", "unidad": "ud", "unidades": "ud"
    }
    df["unidad_referencia"] = df["unidad_referencia"].astype(str).str.lower().str.strip().replace(mapa_unidades)
    
    # 2. اصلاح کلید اشتباه در فایل اروسکی (detergente_lavadora_ariel -> detergente_lavadora_marsella)
    df["canonical_id"] = df["canonical_id"].replace({"detergente_lavadora_ariel": "detergente_lavadora_marsella"})
    # تبدیل خودکار واحد تخم‌مرغ به dc برای همه سوپرمارکت‌ها (از جمله Eroski)
    df.loc[df["canonical_id"] == "huevos_l_12ud", "unidad_referencia"] = "dc"
    # 3. اضافه کردن ستون نام استاندارد برای مقایسه راحت بین ۴ فروشگاه
    df["producto_estandar"] = df["canonical_id"].map(NOMBRES_CANONICOS)
    
    # 4. اطمینان از عددی بودن قیمت‌ها
    df["precio_euros"] = pd.to_numeric(df["precio_euros"], errors="coerce").round(2)
    df["precio_unitario_euros"] = pd.to_numeric(df["precio_unitario_euros"], errors="coerce").round(2)
    
    return df

def main():
    print("=== INICIANDO EXTRACCIÓN AUTOMÁTICA UNIFICADA (4 SUPERMERCADOS) ===\n")
    hoy = str(date.today())
    todos_los_registros = []

    # لیست ماژول‌ها برای اجرا به صورت خودکار
    fuentes = [
        ("mercadona", extraer_mercadona),
        ("consum", extraer_consum),
        ("eroski", extraer_eroski),
        ("dia", extraer_dia)
    ]

    for nombre_super, funcion_extraccion in fuentes:
        print(f"\n>>> Ejecutando módulo: {nombre_super.upper()}...")
        try:
            datos = funcion_extraccion()
            for item in datos:
                item["supermercado"] = nombre_super
                item["fecha"] = hoy
            todos_los_registros.extend(datos)
            print(f">>> {nombre_super.upper()} completado: {len(datos)} productos.")
        except Exception as e:
            print(f"[ERROR] Fallo en {nombre_super}: {e}")

    if not todos_los_registros:
        print("No se obtuvieron datos de ningún supermercado.")
        return

    # تبدیل کل داده‌ها به یک جدول واحد و پاک‌سازی خودکار
    df_nuevo = pd.DataFrame(todos_los_registros)
    df_nuevo = limpiar_datos(df_nuevo)

    archivo_maestro = "historico_cesta_unificado.csv"

    # ادغام با تاریخچه قبلی و جلوگیری از ثبت داده‌های تکراری در یک روز
    if os.path.exists(archivo_maestro) and os.path.getsize(archivo_maestro) > 0:
        df_historico = pd.read_csv(archivo_maestro, encoding="utf-8")
        df_final = pd.concat([df_historico, df_nuevo], ignore_index=True)
        df_final.drop_duplicates(subset=["supermercado", "canonical_id"], keep="last", inplace=True)
    else:
        df_final = df_nuevo

    df_final.to_csv(archivo_maestro, index=False, encoding="utf-8")
    print("\n" + "="*60)
    print(f"¡PROCESO COMPLETADO! Total de registros hoy: {len(df_nuevo)}")
    print(f"Datos limpios y unificados guardados en '{archivo_maestro}'")
    print("="*60)

if __name__ == "__main__":
    main()