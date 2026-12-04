from socket import *

# El serverName = '10.236.13.162' es el IP del ordenador de Andreu, para local usar '127.0.0.1'
serverName = '10.236.13.162' # IP servidor
serverPort = 10564 # puerto servidor

while True:
    print("\n==============================================")
    print("[1] Ver resumen de la cesta (más barato y diferencias)")
    print("[2] Consultar última fecha de actualización")
    print("[3] Buscar y comparar un producto específico")
    print("[4] Ver productos de un supermercado concreto")
    print("[5] Ver catálogo completo de productos")
    print("[0] Salir")
    print("==============================================")

    opcion = input("Elige una opción: ").strip() # elige opción

    if opcion == "1": # elegida por cliente
        peticion = "1" # enviada al servidor
    elif opcion == "2":
        peticion = "2"
    elif opcion == "3":
        producto = input("Introduce el nombre del producto a buscar (ej. leche, arroz): ").strip()
        peticion = "3:" + producto
    elif opcion == "4":
        supermercado = input("Introduce el supermercado (mercadona, consum, eroski, dia): ").strip()
        peticion = "4:" + supermercado
    elif opcion == "5":
        peticion = "5"
    elif opcion == "0":
        print("Saliendo...")
        break
    else:
        print("Opción no válida. Inténtalo de nuevo.")
        continue

    # Conexión TCP al servidor (igual que en el ejemplo de clase)
    clientSocket = socket(AF_INET, SOCK_STREAM) # crea socket cliente
    clientSocket.connect((serverName, serverPort)) # conecta con servidor

    # Enviamos la petición codificada en UTF-8
    clientSocket.send(peticion.encode('utf-8'))

    # Recibimos la respuesta (8192 bytes para que quepan listas largas como la opción 4 o 5)
    respuesta = clientSocket.recv(8192).decode('utf-8')

    print("\n--- RESPUESTA DEL SERVIDOR ---")
    print(respuesta)

    # Cerramos el socket de esta consulta
    clientSocket.close()