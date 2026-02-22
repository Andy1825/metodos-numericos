import math
import matplotlib.pyplot as plt


def _pedir_float(msg):
    while True:
        try:
            return float(input(msg))
        except ValueError:
            print("Entrada inválida. Debe ser un número.")


def _pedir_int(msg):
    while True:
        try:
            return int(input(msg))
        except ValueError:
            print("Entrada inválida. Debe ser un entero.")


def _pedir_sn(msg):
    while True:
        r = input(msg).strip().lower()
        if r in ("s", "si", "sí", "y", "yes"):
            return True
        if r in ("n", "no"):
            return False
        print("Responde con s/n.")


def _construir_funcion(expr):
    """
    Convierte un texto como 'x**3 + 4*x**2 - 10' en f(x).
    Permite usar sin, cos, exp, log, sqrt, pi, e, etc.
    """
    expr = expr.strip()
    permitidos = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
    permitidos["math"] = math

    def f(x):
        return eval(expr, {"__builtins__": {}}, {"x": x, **permitidos})

    return f


def _derivada_central(f, x, h=1e-6):
    # f'(x) ≈ (f(x+h) - f(x-h)) / (2h)
    return (f(x + h) - f(x - h)) / (2.0 * h)


def _imprimir_tabla(tabla):
    print("\nTABLA (Newton-Raphson)")
    print(" n |     x_n     |    f(x_n)   |   f'(x_n)   |   x_{n+1}   |  |x_{n+1}-x_n|")
    print("-" * 96)
    for fila in tabla:
        n, xn, fxn, dfxn, xnext, err = fila
        print(
            f"{n:2d} | {xn:11.6f} | {fxn:11.4e} | {dfxn:11.4e} | {xnext:11.6f} | {err:14.6e}"
        )


def _percentil(valores_ordenados, p):
    if not valores_ordenados:
        return 0.0
    if len(valores_ordenados) == 1:
        return valores_ordenados[0]
    k = (len(valores_ordenados) - 1) * (p / 100.0)
    f = int(k)
    c = min(f + 1, len(valores_ordenados) - 1)
    if f == c:
        return valores_ordenados[f]
    return valores_ordenados[f] + (k - f) * (valores_ordenados[c] - valores_ordenados[f])


def _grafica_dinamica(f, tabla, pausa=0.6):
    plt.ion()

    # Rango X basado en x_n y x_{n+1}
    xs_candidatos = []
    for fila in tabla:
        _, xn, _, _, xnext, _ = fila
        xs_candidatos.extend([xn, xnext])

    x_min = min(xs_candidatos)
    x_max = max(xs_candidatos)
    ancho = abs(x_max - x_min)
    if ancho == 0:
        ancho = 1.0
    margen = 0.5 * ancho
    xmin = x_min - margen
    xmax = x_max + margen

    xs = []
    x = xmin
    paso = (xmax - xmin) / 900.0
    for _ in range(901):
        xs.append(x)
        x += paso

    ys = [f(x) for x in xs]

    fig, ax = plt.subplots()
    ax.set_title("Newton-Raphson (dinámico)")
    ax.set_xlabel("x")
    ax.set_ylabel("f(x)")
    ax.grid(True)

    ax.plot(xs, ys)
    ax.axhline(0)

    # Ajuste Y robusto
    ys_ord = sorted(ys)
    y1 = _percentil(ys_ord, 5)
    y2 = _percentil(ys_ord, 95)
    if y1 == y2:
        y1 -= 1
        y2 += 1
    my = 0.35 * abs(y2 - y1)
    ax.set_ylim(y1 - my, y2 + my)
    ax.set_xlim(xmin, xmax)

    punto_xn, = ax.plot([], [], marker="o", linestyle="None")
    punto_xnext, = ax.plot([], [], marker="o", linestyle="None")
    tangente, = ax.plot([], [], linestyle="-")
    info = ax.text(0.02, 0.95, "", transform=ax.transAxes, va="top")

    for fila in tabla:
        n, xn, fxn, dfxn, xnext, err = fila

        punto_xn.set_data([xn], [fxn])
        punto_xnext.set_data([xnext], [0])

        # tangente: y = f(xn) + f'(xn)*(x-xn)
        xA = xn - 0.15 * ancho
        xB = xnext + 0.15 * ancho
        yA = fxn + dfxn * (xA - xn)
        yB = fxn + dfxn * (xB - xn)
        tangente.set_data([xA, xB], [yA, yB])

        info.set_text(
            f"Iteración n={n}\n"
            f"x_n={xn:.6f}\n"
            f"f(x_n)={fxn:.2e}\n"
            f"f'(x_n)≈{dfxn:.2e}\n"
            f"x_(n+1)={xnext:.6f}\n"
            f"e_n=|x_(n+1)-x_n|={err:.2e}"
        )

        plt.pause(pausa)

    plt.ioff()
    plt.show()


def ejecutar():
    print("\n=== ALGORITMO: NEWTON-RAPHSON ===")
    print("Entrada: f(x), x0, epsilon, M")
    print("La derivada f'(x) la calcula el programa (aproximación numérica).\n")
    print("Ejemplo: f(x) = x**3 + 4*x**2 - 10\n")

    expr_f = input("Ingresa f(x): ").strip()
    f = _construir_funcion(expr_f)

    x0 = _pedir_float("Ingresa x0 (valor inicial): ")
    eps = _pedir_float("Ingresa epsilon (ej: 1e-6): ")
    M = _pedir_int("Máximo de iteraciones M: ")

    tabla = []
    xn = x0
    exito = False
    motivo_fracaso = None

    for n in range(0, M):
        fxn = f(xn)

        # derivada numérica
        dfxn = _derivada_central(f, xn, h=1e-6)

        # si la derivada es ~0, puede explotar
        if abs(dfxn) < 1e-12:
            motivo_fracaso = "FRACASO: f'(x_n) ≈ 0, no se puede dividir."
            break

        xnext = xn - (fxn / dfxn)
        err = abs(xnext - xn)

        tabla.append([n, xn, fxn, dfxn, xnext, err])

        # criterio del cuaderno: e_n < epsilon
        if err < eps:
            exito = True
            break

        xn = xnext

    _imprimir_tabla(tabla)

    if not tabla:
        print("\n❌ FRACASO: no se pudo iniciar el método.")
        return

    n_last, xn_last, fxn_last, dfxn_last, xnext_last, err_last = tabla[-1]

    if exito:
        print("\nÉXITO: Se obtuvo una aproximación.")
        print(f"p ≈ {xnext_last:.10f}")
        print(f"e_n = {err_last:.3e}  (en n={n_last})")
    else:
        if motivo_fracaso is None:
            motivo_fracaso = f"FRACASO: Después de M={M} iteraciones no se logró la precisión deseada."
        print(f"\n{motivo_fracaso}")
        print(f"Último x_(n+1) ≈ {xnext_last:.10f}, e_n = {err_last:.3e}")

    ver = _pedir_sn("\n¿Deseas ver la gráfica dinámica? (s/n): ")
    if ver:
        pausa = input("Pausa entre iteraciones en segundos (Enter=0.6): ").strip()
        if pausa == "":
            pausa = 0.6
        else:
            try:
                pausa = float(pausa)
            except ValueError:
                pausa = 0.6

        try:
            _grafica_dinamica(f, tabla, pausa=pausa)
        except Exception as e:
            print("\n⚠️ No pude mostrar la gráfica dinámica.")
            print("   Instala matplotlib: python -m pip install matplotlib")
            print("   Detalle:", e)