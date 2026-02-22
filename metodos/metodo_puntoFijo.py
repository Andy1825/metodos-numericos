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


def _derivada_central(f, x, h=1e-6):
    # f'(x) ≈ (f(x+h) - f(x-h)) / (2h)
    return (f(x + h) - f(x - h)) / (2.0 * h)


def _imprimir_tabla(tabla):
    print("\nTABLA (Punto Fijo automático)")
    print(" n |     x_n     |   x_{n+1}   |   e_n = |x_{n+1}-x_n|")
    print("-" * 64)
    for n, xn, xnext, err in tabla:
        print(f"{n:2d} | {xn:11.6f} | {xnext:11.6f} | {err:18.6e}")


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


def _grafica_cobweb(g, tabla, pausa=0.6):
    """
    Cobweb:
    - y = g(x)
    - y = x
    - pasos vertical/horizontal mostrando iteraciones
    """
    if plt is None:
        raise RuntimeError("matplotlib no está instalado.")

    plt.ion()

    # rango basado en todos los x_n y x_{n+1}
    xs_cand = []
    for _, xn, xnext, _ in tabla:
        xs_cand.extend([xn, xnext])

    x_min = min(xs_cand)
    x_max = max(xs_cand)
    ancho = abs(x_max - x_min)
    if ancho == 0:
        ancho = 1.0
    margen = 0.6 * ancho
    xmin = x_min - margen
    xmax = x_max + margen

    # muestreo para g(x) y y=x
    xs = []
    x = xmin
    paso = (xmax - xmin) / 900.0
    for _ in range(901):
        xs.append(x)
        x += paso

    ys_g = [g(x) for x in xs]
    ys_id = xs[:]  # y=x

    fig, ax = plt.subplots()
    ax.set_title("Punto Fijo (dinámico) - Cobweb")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.grid(True)

    ax.plot(xs, ys_g)   # y=g(x)
    ax.plot(xs, ys_id)  # y=x

    # límites y robustos
    ys_all = ys_g + ys_id
    ys_ord = sorted(ys_all)
    y1 = _percentil(ys_ord, 5)
    y2 = _percentil(ys_ord, 95)
    if y1 == y2:
        y1 -= 1
        y2 += 1
    my = 0.35 * abs(y2 - y1)
    ax.set_ylim(y1 - my, y2 + my)
    ax.set_xlim(xmin, xmax)

    linea, = ax.plot([], [], linewidth=2)
    punto, = ax.plot([], [], marker="o", linestyle="None")
    info = ax.text(0.02, 0.95, "", transform=ax.transAxes, va="top")

    # construir trayectoria cobweb
    path_x = []
    path_y = []

    # arrancar desde (x0, 0)
    x0 = tabla[0][1]
    path_x.append(x0)
    path_y.append(0.0)

    for n, xn, xnext, err in tabla:
        gx = xnext

        # vertical: (xn, y_prev)->(xn, g(xn))
        path_x.append(xn)
        path_y.append(gx)

        # horizontal: (xn, g(xn))->(g(xn), g(xn))
        path_x.append(gx)
        path_y.append(gx)

        linea.set_data(path_x, path_y)
        punto.set_data([xn], [gx])

        info.set_text(
            f"Iteración n={n}\n"
            f"x_n={xn:.6f}\n"
            f"x_(n+1)=g(x_n)={xnext:.6f}\n"
            f"e_n={err:.2e}"
        )

        plt.pause(pausa)

    plt.ioff()
    plt.show()


def ejecutar():
    print("\n=== PUNTO FIJO (AUTOMÁTICO) ===")
    print("Tú ingresas f(x) y el programa construye g(x)=x-λ f(x).")
    print("Entrada: f(x), x0, epsilon, M\n")

    expr_f = input("Ingresa f(x) (ej: x**3 + 4*x**2 - 10): ").strip()
    f = _construir_funcion(expr_f)

    x0 = _pedir_float("Ingresa x0 (valor inicial): ")
    eps = _pedir_float("Ingresa epsilon (ej: 1e-6): ")
    M = _pedir_int("Máximo de iteraciones M: ")

    # 1) estimar derivada en x0 para escoger λ
    try:
        fp0 = _derivada_central(f, x0, h=1e-6)
    except Exception as e:
        print("\n❌ FRACASO: No pude calcular la derivada numérica en x0.")
        print("Detalle:", e)
        return

    if abs(fp0) < 1e-12:
        print("\n❌ FRACASO: f'(x0) ≈ 0, no puedo escoger λ automáticamente.")
        print("Cambia x0.")
        return

    # 2) escoger λ con “damping” para que |1 - λ f'(x0)| < 1
    #    condición suficiente: 0 < λ*f'(x0) < 2 (si f'(x0)>0)
    #    o  -2 < λ*f'(x0) < 0 (si f'(x0)<0)
    lam = 1.0 / fp0

    # ajustar lam para que cumpla |1 - lam*fp0| < 1
    # (si fp0 exacto, lam=1/fp0 da 0; si hay ruido, igual lo “suavizamos”)
    for _ in range(30):
        if abs(1.0 - lam * fp0) < 0.95:  # margen de seguridad
            break
        lam *= 0.5

    print(f"\nλ elegido automáticamente = {lam:.6f}")
    print("g(x) = x - λ f(x)\n")

    def g(x):
        return x - lam * f(x)

    # Iteración de punto fijo
    tabla = []
    xn = x0
    exito = False
    motivo_fracaso = None

    for n in range(0, M):
        try:
            xnext = g(xn)
        except Exception as e:
            motivo_fracaso = f"FRACASO: g(x) no pudo evaluarse en x={xn}. ({e})"
            break

        err = abs(xnext - xn)
        tabla.append((n, xn, xnext, err))

        if err < eps:
            exito = True
            break

        xn = xnext

    _imprimir_tabla(tabla)

    if not tabla:
        print("\n❌ FRACASO: no se pudo iniciar el método.")
        return

    n_last, xn_last, xnext_last, err_last = tabla[-1]

    if exito:
        print("\nÉXITO: Se obtuvo una aproximación de p.")
        print(f"p ≈ {xnext_last:.10f}")
        print(f"e_n = {err_last:.3e}  (en n={n_last})")
    else:
        if motivo_fracaso is None:
            motivo_fracaso = f"FRACASO: No se logró la precisión deseada después de M={M} iteraciones."
        print(f"\n{motivo_fracaso}")
        print(f"Último x_(n+1) ≈ {xnext_last:.10f}, e_n = {err_last:.3e}")

    # gráfica opcional
    ver = _pedir_sn("\n¿Deseas ver la gráfica dinámica (cobweb)? (s/n): ")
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
            _grafica_cobweb(g, tabla, pausa=pausa)
        except Exception as e:
            print("\n⚠️ No pude mostrar la gráfica dinámica.")
            print("Detalle:", e)