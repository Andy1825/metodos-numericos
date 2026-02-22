import math

try:
    import matplotlib.pyplot as plt
except Exception:
    plt = None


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
    Convierte un texto tipo 'x**3 + 4*x**2 - 10' en f(x).
    Permite usar sin, cos, exp, log, sqrt, pi, e, etc.
    """
    expr = expr.strip()
    permitidos = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
    permitidos["math"] = math

    def f(x):
        return eval(expr, {"__builtins__": {}}, {"x": x, **permitidos})

    return f


def _imprimir_tabla(tabla):
    print("\nTABLA (Bisección)")
    print(" i |     a_i     |     b_i     |     p_i     |    f(p_i)   | (b-a)/2")
    print("-" * 78)
    for fila in tabla:
        i, a, b, p, fp, half = fila
        print(f"{i:2d} | {a:11.6f} | {b:11.6f} | {p:11.6f} | {fp:11.4e} | {half:10.4e}")


def _percentil(vals_sorted, p):
    if not vals_sorted:
        return 0.0
    if len(vals_sorted) == 1:
        return vals_sorted[0]
    k = (len(vals_sorted) - 1) * (p / 100.0)
    f = int(k)
    c = min(f + 1, len(vals_sorted) - 1)
    if f == c:
        return vals_sorted[f]
    return vals_sorted[f] + (k - f) * (vals_sorted[c] - vals_sorted[f])


def _grafica_dinamica(f, tabla, pausa=0.6):
    if plt is None:
        raise RuntimeError("matplotlib no está instalado.")

    plt.ion()

    # rango en x basado en a,b,p
    xs_candidatos = []
    for fila in tabla:
        _, a, b, p, _, _ = fila
        xs_candidatos.extend([a, b, p])

    x_min = min(xs_candidatos)
    x_max = max(xs_candidatos)
    ancho = abs(x_max - x_min)
    if ancho == 0:
        ancho = 1.0
    margen = 0.5 * ancho

    xmin = x_min - margen
    xmax = x_max + margen

    # muestreo
    xs = []
    x = xmin
    paso = (xmax - xmin) / 900.0
    for _ in range(901):
        xs.append(x)
        x += paso
    ys = [f(x) for x in xs]

    fig, ax = plt.subplots()
    ax.set_title("Bisección (dinámico)")
    ax.set_xlabel("x")
    ax.set_ylabel("f(x)")
    ax.grid(True)

    ax.plot(xs, ys)
    ax.axhline(0)
    ax.set_xlim(xmin, xmax)

    # y-limits robustos
    ys_ord = sorted(ys)
    y1 = _percentil(ys_ord, 5)
    y2 = _percentil(ys_ord, 95)
    if y1 == y2:
        y1 -= 1
        y2 += 1
    my = 0.35 * abs(y2 - y1)
    ax.set_ylim(y1 - my, y2 + my)

    # elementos dinámicos: intervalo y punto medio
    linea_intervalo, = ax.plot([], [], linewidth=3)
    punto_p, = ax.plot([], [], marker="o", linestyle="None")
    info = ax.text(0.02, 0.95, "", transform=ax.transAxes, va="top")

    for fila in tabla:
        i, a, b, p, fp, half = fila

        linea_intervalo.set_data([a, b], [0, 0])
        punto_p.set_data([p], [fp])

        info.set_text(
            f"Iteración i={i}\n"
            f"a={a:.6f}, b={b:.6f}\n"
            f"p={(p):.6f}\n"
            f"f(p)={fp:.2e}\n"
            f"(b-a)/2={half:.2e}"
        )

        plt.pause(pausa)

    plt.ioff()
    plt.show()


def ejecutar():
    print("\n=== ALGORITMO: MÉTODO DE BISECCIÓN ===")
    print("Entrada: f(x), a, b, epsilon, M")
    print("Condición: f(a) * f(b) < 0 (signos opuestos)")
    print("Criterio (libro): parar si f(p)=0 o (b-a)/2 < epsilon\n")

    expr = input("Ingresa f(x) (ej: x**3 + 4*x**2 - 10): ").strip()
    f = _construir_funcion(expr)

    a = _pedir_float("Ingresa a: ")
    b = _pedir_float("Ingresa b: ")
    eps = _pedir_float("Ingresa epsilon (ej: 1e-6): ")
    M = _pedir_int("Máximo de iteraciones M: ")

    fa = f(a)
    fb = f(b)

    if fa == 0:
        print("\nÉXITO: a ya es raíz.")
        print(f"p = {a:.10f}")
        return
    if fb == 0:
        print("\nÉXITO: b ya es raíz.")
        print(f"p = {b:.10f}")
        return

    if fa * fb > 0:
        print("\n❌ FRACASO: f(a) y f(b) NO tienen signos opuestos.")
        print("Cambia el intervalo [a,b] hasta que f(a)*f(b) < 0.")
        return

    tabla = []
    exito = False
    motivo = None
    p_final = None

    # Algoritmo 2.1 (libro): i=1..N0, FA=f(a)
    FA = fa

    for i in range(1, M + 1):
        p = a + (b - a) / 2.0
        FP = f(p)
        half = (b - a) / 2.0

        tabla.append([i, a, b, p, FP, abs(half)])

        if FP == 0 or abs(half) < eps:
            exito = True
            p_final = p
            break

        # actualizar intervalo según signo
        if FA * FP > 0:
            a = p
            FA = FP
        else:
            b = p
            # FA no cambia

    _imprimir_tabla(tabla)

    if exito:
        last = tabla[-1]
        _, aL, bL, pL, fpL, halfL = last
        print("\nÉXITO: Se obtuvo una aproximación.")
        print(f"p ≈ {pL:.10f}")
        print(f"f(p) = {fpL:.3e}")
        print(f"(b-a)/2 = {halfL:.3e}")
    else:
        motivo = f"FRACASO: El método fracasó después de M={M} iteraciones."
        print(f"\n{motivo}")

    ver = _pedir_sn("\n¿Deseas ver la gráfica dinámica? (s/n): ")
    if ver:
        if plt is None:
            print("\n⚠️ No puedo graficar porque no tienes matplotlib.")
            print("Instálalo así: python -m pip install matplotlib")
            return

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
            print("Detalle:", e)
