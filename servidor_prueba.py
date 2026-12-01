from socket import *
import csv

serverPort = 10564
serverSocket = socket(AF_INET, SOCK_STREAM)
serverSocket.bind(('', serverPort))
serverSocket.listen(1)
print('The server is ready to receive')

def obtener_precio_unitario(fila):
    return float(fila[4])

def obtener_total_supermercado(pareja):
    return pareja[1]

while True:
    connectionSocket, addr = serverSocket.accept()
    message = connectionSocket.recv(1024).decode()

    # Leemos el CSV y guardamos las filas en una lista (saltando la cabecera)
    archivo = open('historico_cesta_unificado.csv', 'r', encoding='utf-8')
    lector = csv.reader(archivo)
    cabecera = next(lector)
    filas = list(lector)
    archivo.close()

    respuesta = ""

    # [1] Ver resumen de la cesta (más barato y diferencias)
    if message == "1":
        totales = {}
        for fila in filas:
            supermercado = fila[6]
            precio = float(fila[4])
            if supermercado not in totales:
                totales[supermercado] = 0.0
            totales[supermercado] += precio

        # Ordenamos los supermercados de más barato a más caro
        ordenados = sorted(totales.items(), key=obtener_total_supermercado)
        mas_barato_nombre, mas_barato_precio = ordenados[0]

        respuesta = f"Supermercado más barato: {mas_barato_nombre.upper()} ({mas_barato_precio:.2f} €)\n\n"
        respuesta += "Comparativa total de la cesta:\n"
        for sup, total in ordenados:
            diferencia = total - mas_barato_precio
            respuesta += f"- {sup.capitalize()}: {total:.2f} € (+{diferencia:.2f} €)\n"

    # [2] Consultar última fecha de actualización
    elif message == "2":
        fechas = [fila[7] for fila in filas]
        ultima_fecha = max(fechas)
        respuesta = f"Última fecha de actualización de datos: {ultima_fecha}"

    # [3] Buscar y comparar un producto específico
    elif message.startswith("3:"):
        busqueda = message.split(":", 1)[1].lower().strip()
        encontrados = []
        for fila in filas:
            if busqueda in fila[1].lower() or busqueda in fila[8].lower():
                encontrados.append(fila)

        if len(encontrados) > 0:
            # Ordenamos por precio unitario (fila[4]) de menor a mayor
            encontrados.sort(key=obtener_precio_unitario)
            respuesta = f"Resultados para '{busqueda}' (ordenados por precio unitario):\n"
            for fila in encontrados:
                respuesta += f"- {fila[6].capitalize()}: {fila[1]} -> {fila[4]} €/{fila[5]} (Envase: {fila[3]} €)\n"
        else:
            respuesta = "No se encontró ningún producto con ese nombre."

    # [4] Ver productos de un supermercado concreto (ej. cliente envía "4:mercadona")
    elif message.startswith("4:"):
        sup_buscado = message.split(":", 1)[1].lower().strip()
        respuesta = f"Productos en {sup_buscado.upper()}:\n"
        contador = 0
        for fila in filas:
            if fila[6].lower() == sup_buscado:
                respuesta += f"- {fila[8]} ({fila[1]}): {fila[3]} €\n"
                contador += 1

        if contador == 0:
            respuesta = "Supermercado no encontrado. Prueba con: mercadona, consum, eroski o dia."

    # [5] Ver catálogo completo de productos (los 20 productos estándar)
    elif message == "5":
        catalogo = []
        for fila in filas:
            prod_estandar = fila[8]
            if prod_estandar not in catalogo:
                catalogo.append(prod_estandar)

        respuesta = "Catálogo de productos estándar disponibles:\n"
        for i, prod in enumerate(catalogo, 1):
            respuesta += f"{i}. {prod}\n"

    else:
        respuesta = "Petición no válida."

    # Enviamos la respuesta completa (usamos un tamaño grande en el cliente para que quepa todo)
    connectionSocket.send(respuesta.encode('utf-8'))
    connectionSocket.close()