
from metodos import metodo_biseccion
from metodos import metodo_reglaFalsa
from metodos import metodo_newtonRaphson
from metodos import metodo_secante
from metodos import metodo_puntoFijo


def mostrar_menu():
    print("\n==============================")
    print("     MÉTODOS NUMÉRICOS")
    print("==============================")
    print("1) Bisección")
    print("2) Regla Falsa")
    print("3) Newton-Raphson")
    print("4) Secante")
    print("5) Punto Fijo")
    print("0) Salir")
    print("==============================")


def main():
    while True:
        mostrar_menu()
        opcion = input("Elige una opción: ")

        if opcion == "1":
            metodo_biseccion.ejecutar()
        elif opcion == "2":
            metodo_reglaFalsa.ejecutar()
        elif opcion == "3":
            metodo_newtonRaphson.ejecutar()
        elif opcion == "4":
            metodo_secante.ejecutar()
        elif opcion == "5":
            metodo_puntoFijo.ejecutar()
        elif opcion == "0":
            print("Saliendo...")
            break
        else:
            print("Opción inválida")


if __name__ == "__main__":
    main()

