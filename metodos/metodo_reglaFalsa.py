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


def _imprimir_tabla(tabla):
    print("\nTABLA (Regla Falsa)")
    print(" n |     a_n     |     b_n     |    f(a_n)   |    f(b_n)   |     x_n     |    f(x_n)   |    e_n")
    print("-" * 110)
    for fila in tabla:
        n, a, b, fa, fb, xn, fxn, en = fila
        en_str = "   ---" if en is None else f"{en:9.2e}"
        print(
            f"{n:2d} | {a:11.6f} | {b:11.6f} | {fa:11.4e} | {fb:11.4e} | {xn:11.6f} | {fxn:11.4e} | {en_str}"
        )


def _percentil(valores_ordenados, p):
    # p en [0,100]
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
    """
    Gráfica dinámica:
    - f(x)
    - eje x
    - puntos (a, f(a)) y (b, f(b))
    - secante entre ellos
    - x_n (intersección con eje x)
    """
    plt.ion()

    # Rango X basado en TODOS los a_n, b_n, x_n que aparecieron
    xs_candidatos = []
    for fila in tabla:
        _, a, b, _, _, xn, _, _ = fila
        xs_candidatos.extend([a, b, xn])

    x_min = min(xs_candidatos)
    x_max = max(xs_candidatos)
    ancho = abs(x_max - x_min)
    if ancho == 0:
        ancho = 1.0
    margen = 0.35 * ancho
    xmin = x_min - margen
    xmax = x_max + margen

    # Muestreo de la curva
    xs = []
    x = xmin
    paso = (xmax - xmin) / 800.0
    for _ in range(801):
        xs.append(x)
        x += paso

    ys = [f(x) for x in xs]

    fig, ax = plt.subplots()
    ax.set_title("Método de la Regla Falsa (dinámico)")
    ax.set_xlabel("x")
    ax.set_ylabel("f(x)")
    ax.grid(True)

    ax.plot(xs, ys)
    ax.axhline(0)

    # Ajuste Y robusto (evita que un pico enorme aplaste todo)
    ys_ord = sorted(ys)
    y1 = _percentil(ys_ord, 5)
    y2 = _percentil(ys_ord, 95)

    if y1 == y2:
        y1 -= 1
        y2 += 1

    # margen en y
    my = 0.25 * abs(y2 - y1)
    ax.set_ylim(y1 - my, y2 + my)
    ax.set_xlim(xmin, xmax)

    # Elementos dinámicos
    punto_a, = ax.plot([], [], marker="o", linestyle="None")
    punto_b, = ax.plot([], [], marker="o", linestyle="None")
    punto_xn, = ax.plot([], [], marker="o", linestyle="None")
    secante, = ax.plot([], [], linestyle="-")
    info = ax.text(0.02, 0.95, "", transform=ax.transAxes, va="top")

    for fila in tabla:
        n, a, b, fa, fb, xn, fxn, en = fila

        punto_a.set_data([a], [fa])
        punto_b.set_data([b], [fb])
        punto_xn.set_data([xn], [0])  # intersección con el eje x
        secante.set_data([a, b], [fa, fb])

        en_txt = "---" if en is None else f"{en:.2e}"
        info.set_text(
            f"Iteración n={n}\n"
            f"a={a:.6f}, b={b:.6f}\n"
            f"x_n={xn:.6f}\n"
            f"f(x_n)={fxn:.2e}\n"
            f"e_n={en_txt}"
        )

        plt.pause(pausa)

    plt.ioff()
    plt.show()


def ejecutar():
    print("\n=== ALGORITMO: REGLA FALSA ===")
    print("Condición: f(a)*f(b) < 0\n")

    expr = input("Ingresa f(x) (ej: x**3 + 4*x**2 - 10): ").strip()
    f = _construir_funcion(expr)

    a = _pedir_float("Ingresa a: ")
    b = _pedir_float("Ingresa b: ")
    eps = _pedir_float("Ingresa epsilon (ej: 1e-6): ")
    m = _pedir_int("Máximo de iteraciones M: ")

    fa = f(a)
    fb = f(b)

    if fa * fb >= 0:
        print("\nFRACASO: No se cumple f(a)*f(b) < 0. Elige otro intervalo.")
        return

    tabla = []
    x_prev = None

    for n in range(0, m):
        fa = f(a)
        fb = f(b)

        denom = (fb - fa)
        if denom == 0:
            print("\nFRACASO: f(b) - f(a) = 0 (división por cero).")
            break

        # x_n = (a_n f(b_n) - b_n f(a_n)) / (f(b_n) - f(a_n))
        x_n = (a * fb - b * fa) / denom
        fxn = f(x_n)

        # e_n = |(x_n - x_{n-1})/x_n| (si x_n=0 => absoluto)
        if x_prev is None:
            e_n = None
        else:
            if x_n != 0:
                e_n = abs((x_n - x_prev) / x_n)
            else:
                e_n = abs(x_n - x_prev)

        tabla.append([n, a, b, fa, fb, x_n, fxn, e_n])

        # Paradas
        if abs(fxn) < 1e-15:
            print("\nÉXITO: Se encontró una raíz exacta (numéricamente).")
            break
        if e_n is not None and e_n <= eps:
            print("\nÉXITO: Se obtuvo una aproximación con la precisión deseada.")
            break

        # Actualización como en tu hoja:
        if fxn * fa < 0:
            b = x_n
        else:
            a = x_n

        x_prev = x_n

    _imprimir_tabla(tabla)

    if tabla:
        n_last, _, _, _, _, x_last, fx_last, e_last = tabla[-1]
        if e_last is not None and e_last <= eps:
            print(f"\n✅ Resultado: p ≈ {x_last:.10f}  con e_n={e_last:.3e} en n={n_last}")
        elif abs(fx_last) < 1e-15:
            print(f"\n✅ Resultado: p ≈ {x_last:.10f}  (raíz numérica) en n={n_last}")
        else:
            print(f"\n❌ FRACASO: Después de M={m} iteraciones no se logró la precisión deseada.")
            print(f"   Último x_n ≈ {x_last:.10f}")

    # Gráfica opcional
    ver_grafica = _pedir_sn("\n¿Deseas ver la gráfica dinámica? (s/n): ")
    if ver_grafica:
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