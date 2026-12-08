"""Proyecto A o B con QAOA: el MISMO QUBO del ejercicio 1 de D-Wave, en un ordenador de IBM.

Tenemos dos proyectos y solo podemos hacer UNO: A da un beneficio de 3 y B de 2.
El QUBO se escribe con dimod exactamente igual que en practicas/dwave/ejercicio1_beneficio.py:

    H = -3·xA - 2·xB + 4·(xA + xB - 1)²

y se traduce al idioma de IBM con comun/qubo.py:

    QUBO (x = 0/1) → Ising (z = +1/-1, x = (1 - z)/2) → Pauli (Z, X) → circuito QAOA

Pasos del script:
  1. El QUBO con dimod y sus 4 energías (fuerza bruta).
  2. La traducción: las 4 energías coinciden en QUBO y en Pauli.
  3. Optimización de los ángulos γ y β en el ordenador clásico (simulación exacta).
  4. Ejecución del circuito: simulador ideal, simulador con ruido u ordenador cuántico real.
  5. Resultados: cuántas veces se mide la respuesta buena ('01' = A) frente al azar (25 %).

Cada ejecución crea una carpeta ejecuciones/<simulacion|real_quantum>/AAAA-MM-DD_HH-MM-SS_.../
con resultados.png, salida.txt, variables_utilizadas.txt y, si se usa un equipo, equipo_cuantico.txt.

Ejemplos (desde la raíz del repositorio):
    .venv\\Scripts\\python.exe practicas\\ibm\\beneficio_qaoa\\beneficio_qaoa.py                          # ideal
    .venv\\Scripts\\python.exe practicas\\ibm\\beneficio_qaoa\\beneficio_qaoa.py --modo simulador_ruido   # ruido
    .venv\\Scripts\\python.exe practicas\\ibm\\beneficio_qaoa\\beneficio_qaoa.py --ibm                    # REAL

Credenciales en .env (ver practicas/ibm/docs/guia_rapida_ibm_quantum.md, apartado 3).
"""

import argparse
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
from qiskit.quantum_info import Statevector

CARPETA = Path(__file__).resolve().parent
sys.path.insert(0, str(CARPETA.parent))  # para importar el módulo común del proyecto
from comun.ejecucion import (  # noqa: E402
    Configuracion, Parametro, carpeta_tipo, crear_carpeta_ejecucion, ejecutar_en_backend,
    ejecutar_registrando, obtener_backend, relativa, seccion)
from comun.qubo import cadena, circuito_qaoa, muestra, qubo_a_pauli  # noqa: E402

SCRIPT = "practicas/ibm/beneficio_qaoa/beneficio_qaoa.py"

PARAMETROS = [
    Parametro("BENEFICIO_A", 3, 1, 20, ayuda="beneficio del proyecto A", seccion="PROBLEMA"),
    Parametro("BENEFICIO_B", 2, 1, 20, ayuda="beneficio del proyecto B"),
    Parametro("P", 4, 0, 50, ayuda="peso de la penalización «solo uno». Debe ser mayor que el beneficio "
              "máximo; prueba P = 1 para ver qué pasa si es pequeño"),
    Parametro("CAPAS_QAOA", 1, 1, 4, ayuda="repeticiones p del bloque coste + mezclador",
              seccion="ALGORITMO QAOA"),
    Parametro("MODO", "simulador", opciones=("simulador", "simulador_ruido", "ibm"),
              ayuda="simulador = ideal local; simulador_ruido = ruido de un Heron; "
              "ibm = ordenador cuántico real, consume cuota (equivale a --ibm)", seccion="EJECUCIÓN"),
    Parametro("NOMBRE_BACKEND", None, ayuda="None = el equipo menos ocupado de tu instancia"),
    Parametro("BACKEND_FALSO", "FakeFez", opciones=("FakeFez", "FakeMarrakesh", "FakeKingston",
                                                   "FakeAachen", "FakeTorino"),
              ayuda="equipo simulado para simulador_ruido (FakeFez = Heron r2 de 156 qubits)"),
    Parametro("SHOTS", 1000, 100, 100000, ayuda="mediciones del circuito. En la QPU real, 1000 ≈ 2-3 s"),
    Parametro("NIVEL_TRANSPILACION", 2, 0, 3, ayuda="optimización del transpilador; 3 = menos puertas"),
    Parametro("SEMILLA", 7, 0, 9999, ayuda="semilla del transpilador y del muestreo simulado"),
    Parametro("CONFIRMAR_ENVIO", True, ayuda="pedir confirmación antes de enviar el trabajo a IBM"),
    Parametro("CARPETA_EJECUCIONES", "ejecuciones", ayuda="subcarpeta (dentro de practicas/ibm/beneficio_qaoa/) "
              "para los resultados", seccion="RESULTADOS"),
]

CABECERA_PARAMETROS = [
    "PARÁMETROS DEL EJERCICIO: PROYECTO A O B CON QAOA (el QUBO del ejercicio 1 de D-Wave)",
    "",
    "Formato: VARIABLE = valor   # mín | máx | normal (valor por defecto) | explicación",
    "Cambia solo el valor; lo que va detrás de # es un comentario.",
    "Los argumentos de la línea de comandos (--ibm, --modo, --capas, --set ...) tienen prioridad.",
    "",
    "Ejercicios recomendados:",
    "  1. Ejecútalo tal cual (simulador ideal) y comprueba la tabla de traducción QUBO = Pauli.",
    "  2. MODO = simulador_ruido        el mismo circuito con el ruido de un procesador real.",
    "  3. P = 1                          ¿sigue saliendo A? ¿Por qué? (unidad 4: P pequeño).",
    "  4. MODO = ibm                     ordenador cuántico real (consume unos segundos de cuota).",
]

CONFIG = Configuracion(PARAMETROS, CARPETA / "parametros.txt", CABECERA_PARAMETROS)
CFG = CONFIG.valores
VARIABLES = ["A", "B"]  # qubit 0 = A, qubit 1 = B


# -----------------------------------------------------------------------------
# 1-2. El problema y su traducción
# -----------------------------------------------------------------------------
def crear_qubo():
    """El mismo QUBO que practicas/dwave/ejercicio1_beneficio.py."""
    import dimod

    x_A, x_B = dimod.Binary("A"), dimod.Binary("B")
    objetivo = -CFG.BENEFICIO_A * x_A - CFG.BENEFICIO_B * x_B
    restriccion = CFG.P * (x_A + x_B - 1) ** 2
    return objetivo + restriccion


def energias(qubo) -> dict[str, float]:
    """Energía QUBO de cada cadena que puede medir IBM ('00', '01', '10', '11')."""
    return {format(k, "02b"): qubo.energy(muestra(format(k, "02b"), VARIABLES)) for k in range(4)}


# -----------------------------------------------------------------------------
# 3. Ángulos
# -----------------------------------------------------------------------------
def energia_media(operador, constante, gammas, betas) -> float:
    """⟨H⟩ exacto del estado QAOA: lo que el optimizador clásico intenta bajar."""
    return Statevector(circuito_qaoa(operador, gammas, betas)).expectation_value(operador).real + constante


def optimizar(operador, constante, capas: int):
    """Rejilla de 1 capa para el punto de partida y COBYLA para afinar todas las capas."""
    from scipy.optimize import minimize

    rejilla = [(g, b) for g in np.linspace(0, 2 * np.pi, 41) for b in np.linspace(-np.pi / 2, np.pi / 2, 41)]
    g0, b0 = min(rejilla, key=lambda gb: energia_media(operador, constante, [gb[0]], [gb[1]]))
    k = (np.arange(capas) + 0.5) / capas
    inicios = [np.concatenate([np.full(capas, g0), np.full(capas, b0)]),
               np.concatenate([k * g0, (1 - k) * b0])]
    mejor = min((minimize(lambda t: energia_media(operador, constante, t[:capas], t[capas:]), x0,
                          method="COBYLA", options={"maxiter": 500, "rhobeg": 0.2}) for x0 in inicios),
                key=lambda r: r.fun)
    return mejor.x[:capas], mejor.x[capas:]


# -----------------------------------------------------------------------------
# 5. Gráfico
# -----------------------------------------------------------------------------
def figura_resultados(conteos: dict, ideal: dict, e: dict, titulo: str, archivo: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    total = sum(conteos.values())
    orden = sorted(e, key=e.get)
    mejor = orden[0]
    fig, ax = plt.subplots(figsize=(8, 4.8))
    x = np.arange(4)
    ax.bar(x - 0.2, [ideal[c] for c in orden], 0.4, color="#c9cfe0", label="QAOA ideal (cálculo exacto)")
    ax.bar(x + 0.2, [conteos.get(c, 0) / total for c in orden], 0.4,
           color=["#0b8763" if c == mejor else "#9aa5b1" for c in orden], label=f"Medido ({total} shots)")
    ax.axhline(0.25, color="#cc3434", ls="--", lw=1.5, label="Al azar (25 %)")
    nombres = {"00": "ninguno", "01": "solo A", "10": "solo B", "11": "A y B"}
    ax.set_xticks(x, [f"'{c}'\n{nombres[c]}\nH = {e[c]:g}" for c in orden])
    ax.set_ylabel("Probabilidad")
    ax.set_ylim(0, 1)
    ax.set_title(titulo, fontweight="bold")
    ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(archivo, dpi=110)


# -----------------------------------------------------------------------------
# Programa
# -----------------------------------------------------------------------------
def ejecutar(carpeta: Path, fecha: datetime, backend) -> None:
    t_inicio = time.perf_counter()
    info: dict = {}
    donde = {"simulador": "simulador ideal", "simulador_ruido": f"simulación con ruido {CFG.BACKEND_FALSO}",
             "ibm": f"ordenador cuántico real {backend.name if backend else '?'}"}[CFG.MODO]
    CONFIG.guardar_utilizadas(carpeta, fecha, SCRIPT, {"tipo_ejecucion": donde})
    print("PROYECTO A O B CON QAOA (el QUBO del ejercicio 1 de D-Wave)")
    print(f"Fecha y hora: {fecha:%Y-%m-%d %H:%M:%S}")
    print(f"Carpeta de resultados: {relativa(carpeta)}")
    print(f"Parámetros leídos de: {relativa(CONFIG.archivo_leido)}")
    print(f"Tipo de ejecución: {donde}")

    seccion("1. EL QUBO (dimod, igual que en D-Wave)")
    qubo = crear_qubo()
    print(f"H = -{CFG.BENEFICIO_A}·xA - {CFG.BENEFICIO_B}·xB + {CFG.P}·(xA + xB - 1)²")
    print(f"  lineal    : { {v: float(a) for v, a in qubo.linear.items()} }")
    print(f"  cuadrático: { {uv: float(b) for uv, b in qubo.quadratic.items()} }")
    print(f"  constante : {qubo.offset}")
    e = energias(qubo)
    mejor = min(e, key=e.get)
    print(f"Fuerza bruta: la mejor combinación es {muestra(mejor, VARIABLES)} con energía {e[mejor]:g}")

    seccion("2. TRADUCCIÓN: QUBO → ISING → PAULI (x = (1 - z)/2)")
    operador, constante = qubo_a_pauli(qubo, VARIABLES)
    print("H = " + " + ".join(f"{c.real:g}·{p}" for p, c in operador.to_list()) + f" {constante:+g}")
    print("   (etiquetas de Qiskit: la letra de la DERECHA es el qubit 0 = A)")
    print(f"\n{'xA xB':<8}{'zA zB':<10}{'H QUBO':>8}{'H Pauli':>9}   Medida en IBM")
    for bits in sorted(e, key=lambda c: muestra(c, VARIABLES)["A"] * 2 + muestra(c, VARIABLES)["B"]):
        x = muestra(bits, VARIABLES)
        z = {v: 1 - 2 * x[v] for v in VARIABLES}
        e_pauli = Statevector.from_label(bits).expectation_value(operador).real + constante
        marca = "  <- la buena" if bits == mejor else ""
        print(f"{x['A']}  {x['B']}    {z['A']:+d} {z['B']:+d}   {e[bits]:>8g}{e_pauli:>9g}   '{bits}'{marca}")

    seccion(f"3. ÁNGULOS γ Y β ({CFG.CAPAS_QAOA} capa(s), optimizados en el ordenador clásico)")
    g, b = optimizar(operador, constante, CFG.CAPAS_QAOA)
    ideal = Statevector(circuito_qaoa(operador, g, b)).probabilities_dict()
    print(f"γ = {np.round(g, 3)}, β = {np.round(b, 3)}")
    print(f"Energía media ideal: {energia_media(operador, constante, g, b):.3f} (mínimo posible {e[mejor]:g})")
    print(f"Probabilidad ideal de medir '{mejor}': {ideal[mejor]:.1%}")
    qc = circuito_qaoa(operador, g, b, medir=True)
    print(qc.draw(output="text", fold=120))

    seccion("4. EJECUCIÓN DEL CIRCUITO")
    if CFG.MODO == "simulador":
        from qiskit.primitives import StatevectorSampler

        conteos = StatevectorSampler(seed=CFG.SEMILLA).run([qc], shots=CFG.SHOTS).result()[0].data.meas.get_counts()
        print(f"Motor: StatevectorSampler de Qiskit (sin ruido), {CFG.SHOTS} shots")
        titulo = "Simulador ideal"
    else:
        conteos = ejecutar_en_backend(backend, carpeta, qc, CFG, info, {"Capas QAOA": CFG.CAPAS_QAOA, "P": CFG.P})
        titulo = backend.name if CFG.MODO == "ibm" else f"Ruido {backend.name}"

    seccion("5. RESULTADOS (IBM lee de derecha a izquierda: '01' = A elegido, B no)")
    total = sum(conteos.values())
    print(f"{'Cadena':<8}{'A':>3}{'B':>3}{'Energía':>9}{'Veces':>8}{'Medido':>9}{'Ideal':>8}")
    for bits in sorted(e, key=e.get):
        x = muestra(bits, VARIABLES)
        veces = conteos.get(bits, 0)
        print(f"'{bits}'   {x['A']:>3}{x['B']:>3}{e[bits]:>9g}{veces:>8}{veces / total:>9.1%}{ideal[bits]:>8.1%}")
    p_medida = conteos.get(mejor, 0) / total
    elegido = " y ".join(v for v, val in muestra(mejor, VARIABLES).items() if val) or "ninguno"
    conclusion = (f"La respuesta buena ('{mejor}' = proyecto {elegido}) sale el {p_medida:.1%} de las veces "
                  f"(al azar: 25 %; ideal con estos ángulos: {ideal[mejor]:.1%}).")
    if p_medida <= 0.3:
        conclusion += " Apenas mejora el azar: revisa P o el ruido."
    seccion("6. CONCLUSIÓN")
    print(conclusion)
    figura_resultados(conteos, ideal, e, f"Proyecto A o B con QAOA · {titulo}", carpeta / "resultados.png")
    info.update(p_medida=p_medida, p_ideal=ideal[mejor], gammas=np.round(g, 3).tolist(),
                betas=np.round(b, 3).tolist(), tiempo_total_s=round(time.perf_counter() - t_inicio, 1))
    CONFIG.guardar_utilizadas(carpeta, fecha, SCRIPT, {"donde": donde, **info})
    print(f"Tiempo total: {info['tiempo_total_s']} s")
    print("\nArchivos generados en la carpeta de resultados:")
    for archivo in sorted(carpeta.iterdir()):
        print(f"  {archivo.name}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Proyecto A o B con QAOA. Configuración en "
                                     "practicas/ibm/beneficio_qaoa/parametros.txt.")
    parser.add_argument("--config", help="archivo de parámetros alternativo (p. ej. variables_utilizadas.txt)")
    parser.add_argument("--ibm", action="store_true", help="ejecutar en un ordenador cuántico real de IBM")
    parser.add_argument("--modo", choices=["simulador", "simulador_ruido", "ibm"])
    parser.add_argument("--capas", type=int, help="CAPAS_QAOA")
    parser.add_argument("--shots", type=int, help="SHOTS")
    parser.add_argument("--backend", help="NOMBRE_BACKEND")
    parser.add_argument("--set", action="append", metavar="VARIABLE=valor",
                        help="cambiar cualquier variable; se puede repetir")
    args = parser.parse_args()
    CONFIG.cargar(args.config, {"MODO": "ibm" if args.ibm else args.modo, "CAPAS_QAOA": args.capas,
                                "SHOTS": args.shots, "NOMBRE_BACKEND": args.backend}, args.set)
    backend = obtener_backend(CFG, 2) if CFG.MODO != "simulador" else None
    sufijo = {"simulador": "simulador", "simulador_ruido": f"ruido_{backend.name if backend else ''}",
              "ibm": backend.name if backend else ""}[CFG.MODO]
    fecha = datetime.now()
    carpeta = crear_carpeta_ejecucion(carpeta_tipo(CARPETA / CFG.CARPETA_EJECUCIONES, CFG.MODO), sufijo, fecha)
    ejecutar_registrando(lambda: ejecutar(carpeta, fecha, backend), carpeta)


if __name__ == "__main__":
    main()
