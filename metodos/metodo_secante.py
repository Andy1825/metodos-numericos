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
    expr = expr.strip()
    permitidos = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
    permitidos["math"] = math

    def f(x):
        return eval(expr, {"__builtins__": {}}, {"x": x, **permitidos})

    return f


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


def _imprimir_tabla(tabla):
    print("\nTABLA (Método de la Secante)")
    print(" n |   x_{n-1}   |     x_n     |  f(x_{n-1}) |    f(x_n)   |   x_{n+1}   |  f(x_{n+1}) | |x_{n+1}-x_n| |   e_{n+1}")
    print("-" * 140)
    for fila in tabla:
        (n, xnm1, xn, fxnm1, fxn, xnp1, fxnp1, absdiff, errrel) = fila
        errrel_str = "   ---" if errrel is None else f"{errrel:9.2e}"
        print(
            f"{n:2d} | {xnm1:11.6f} | {xn:11.6f} | {fxnm1:11.4e} | {fxn:11.4e} | {xnp1:11.6f} | {fxnp1:11.4e} | {absdiff:13.6e} | {errrel_str}"
        )


def _grafica_dinamica(f, tabla, pausa=0.6):
    """
    Gráfica dinámica:
    - Curva f(x)
    - puntos (x_{n-1}, f(x_{n-1})) y (x_n, f(x_n))
    - recta secante
    - intersección con eje x: x_{n+1}
    """
    plt.ion()

    # Rango X basado en x_{n-1}, x_n, x_{n+1}
    xs_candidatos = []
    for fila in tabla:
        _, xnm1, xn, _, _, xnp1, _, _, _ = fila
        xs_candidatos.extend([xnm1, xn, xnp1])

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
    ax.set_title("Método de la Secante (dinámico)")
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

    # Elementos dinámicos
    punto_xnm1, = ax.plot([], [], marker="o", linestyle="None")
    punto_xn, = ax.plot([], [], marker="o", linestyle="None")
    punto_xnp1, = ax.plot([], [], marker="o", linestyle="None")
    secante, = ax.plot([], [], linestyle="-")
    info = ax.text(0.02, 0.95, "", transform=ax.transAxes, va="top")

    for fila in tabla:
        n, xnm1, xn, fxnm1, fxn, xnp1, fxnp1, absdiff, errrel = fila

        punto_xnm1.set_data([xnm1], [fxnm1])
        punto_xn.set_data([xn], [fxn])
        punto_xnp1.set_data([xnp1], [0])  # corte con eje x

        secante.set_data([xnm1, xn], [fxnm1, fxn])

        errtxt = "---" if errrel is None else f"{errrel:.2e}"
        info.set_text(
            f"Iteración n={n}\n"
            f"x_(n-1)={xnm1:.6f}, x_n={xn:.6f}\n"
            f"x_(n+1)={xnp1:.6f}\n"
            f"f(x_(n+1))={fxnp1:.2e}\n"
            f"|x_(n+1)-x_n|={absdiff:.2e}\n"
            f"e_(n+1)={errtxt}"
        )

        plt.pause(pausa)

    plt.ioff()
    plt.show()


def ejecutar():
    print("\n=== ALGORITMO: MÉTODO DE LA SECANTE ===")
    print("Entrada: f(x), x0, x1, epsilon, M\n")
    print("Fórmula: x_(n+1) = (x_(n-1) f(x_n) - x_n f(x_(n-1))) / ( f(x_n) - f(x_(n-1)) )")
    print("Error:   e_(n+1) = |(x_(n+1)-x_n)/x_(n+1)|\n")

    expr = input("Ingresa f(x) (ej: x**3 + 4*x**2 - 10): ").strip()
    f = _construir_funcion(expr)

    x0 = _pedir_float("Ingresa x0: ")
    x1 = _pedir_float("Ingresa x1: ")
    eps = _pedir_float("Ingresa epsilon (ej: 1e-6): ")
    M = _pedir_int("Máximo de iteraciones M: ")

    tabla = []
    exito = False
    motivo_fracaso = None

    xnm1 = x0
    xn = x1

    for n in range(1, M + 1):
        fxnm1 = f(xnm1)
        fxn = f(xn)

        denom = (fxn - fxnm1)
        if denom == 0:
            motivo_fracaso = "FRACASO: f(x_n) - f(x_{n-1}) = 0 (división por cero)."
            break

        # Fórmula EXACTA del cuaderno
        xnp1 = (xnm1 * fxn - xn * fxnm1) / denom
        fxnp1 = f(xnp1)

        absdiff = abs(xnp1 - xn)

        # Error relativo del cuaderno
        if xnp1 != 0:
            errrel = abs((xnp1 - xn) / xnp1)
        else:
            errrel = absdiff  # evita división por 0

        tabla.append([n, xnm1, xn, fxnm1, fxn, xnp1, fxnp1, absdiff, errrel])

        # Criterio de parada: e_(n+1) < epsilon
        if errrel < eps:
            exito = True
            break

        # avanzar
        xnm1, xn = xn, xnp1

    _imprimir_tabla(tabla)

    if not tabla:
        print("\n❌ FRACASO: no se pudo iniciar el método.")
        return

    last = tabla[-1]
    n_last, _, _, _, _, x_last, fx_last, absdiff_last, errrel_last = last

    if exito:
        print("\nÉXITO: Se obtuvo una aproximación de p.")
        print(f"p ≈ {x_last:.10f}")
        print(f"e_(n+1) = {errrel_last:.3e}  (en n={n_last})")
    else:
        if motivo_fracaso is None:
            motivo_fracaso = f"FRACASO: No se logró la precisión deseada después de M={M} iteraciones."
        print(f"\n{motivo_fracaso}")
        print(f"Último x_(n+1) ≈ {x_last:.10f}, e_(n+1) = {errrel_last:.3e}")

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
