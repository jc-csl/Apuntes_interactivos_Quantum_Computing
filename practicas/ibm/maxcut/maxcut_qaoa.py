"""Max-Cut con QAOA: dividir una red en dos grupos cortando el máximo de enlaces.

Ejercicio de iniciación (FP / ASIR). El grafo es una red de nodos (switches,
servidores...) unidos por enlaces. Cada nodo es un qubit: 0 = grupo A, 1 = grupo B.
Un enlace está «cortado» si une nodos de grupos distintos. QAOA busca la
división que corta más enlaces.

Pasos del script:
  1. Grafo y solución exacta por fuerza bruta (para comparar).
  2. Paisaje: el corte medio para cada pareja de ángulos (gamma, beta) con 1 capa.
  3. Optimización de los ángulos en el ordenador clásico (simulación exacta, COBYLA).
  4. Ejecución del circuito final: simulador ideal, simulador con ruido u
     ordenador cuántico real de IBM (un único trabajo).
  5. Resultados: probabilidad de medir el corte óptimo frente al azar.

Cada ejecución crea una carpeta con su fecha y hora:
    ejecuciones/simulacion/AAAA-MM-DD_HH-MM-SS_simulador_red5/
    ejecuciones/real_quantum/AAAA-MM-DD_HH-MM-SS_<equipo>_red5/
con grafo.png, paisaje.png, resultados.png, resumen.md, salida.txt,
variables_utilizadas.txt y, si se usa un equipo, equipo_cuantico.txt.

Ejemplos (ver instrucciones.txt):
    python practicas/ibm/maxcut/maxcut_qaoa.py                         # simulador ideal
    python practicas/ibm/maxcut/maxcut_qaoa.py --modo simulador_ruido  # ruido de un Heron
    python practicas/ibm/maxcut/maxcut_qaoa.py --ibm                   # ordenador cuántico real

Credenciales en .env (ver docs/guia_rapida_ibm_quantum.md, apartado 3).
"""

import argparse
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

CARPETA = Path(__file__).resolve().parent
sys.path.insert(0, str(CARPETA.parent))  # para importar el módulo común del proyecto
from comun.ejecucion import (  # noqa: E402
    Configuracion, Parametro, carpeta_tipo, confirmar, conectar_ibm, crear_carpeta_ejecucion,
    describir_equipo, ejecutar_registrando, elegir_backend, esperar_resultado, fidelidad_estimada,
    guardar_equipo, imprimir_equipo, relativa, seccion, seccion_equipo_md, tiempos_trabajo,
    trabajos_pendientes)

SCRIPT = "practicas/ibm/maxcut/maxcut_qaoa.py"

# Grafos predefinidos: lista de enlaces (nodo, nodo). Los nodos se numeran desde 0.
GRAFOS = {
    "red5": (5, [(0, 1), (0, 2), (0, 4), (1, 2), (2, 3), (3, 4)]),
    "anillo6": (6, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]),
    "red8": (8, [(0, 1), (0, 4), (0, 7), (1, 2), (1, 5), (2, 3), (2, 6), (3, 4), (3, 7), (4, 5),
                 (5, 6), (6, 7)]),
}

PARAMETROS = [
    Parametro("GRAFO", "red5", opciones=("red5", "anillo6", "red8", "aleatorio"),
              ayuda="red5 = 5 nodos y 6 enlaces; anillo6 = 6 nodos en anillo (fácil de resolver a mano); "
              "red8 = 8 nodos y 12 enlaces (reto); aleatorio = NUM_NODOS nodos con enlaces al azar",
              seccion="PROBLEMA"),
    Parametro("NUM_NODOS", 6, 3, 12, ayuda="solo para GRAFO = aleatorio. Cada nodo es un qubit"),
    Parametro("SEMILLA", 7, 0, 9999, ayuda="semilla del grafo aleatorio y del muestreo simulado"),
    Parametro("CAPAS_QAOA", 1, 1, 4, ayuda="repeticiones p del bloque coste + mezclador. Más capas = mejor "
              "en simulación pero circuito más largo (más ruido en el real)", seccion="ALGORITMO QAOA"),
    Parametro("RESOLUCION_PAISAJE", 31, 5, 61, ayuda="puntos por eje del mapa de calor (gamma, beta) de 1 capa"),
    Parametro("MODO", "simulador", opciones=("simulador", "simulador_ruido", "ibm"),
              ayuda="simulador = ideal local; simulador_ruido = ruido de un Heron (pip install qiskit-aer); "
              "ibm = ordenador cuántico real, consume cuota (equivale a --ibm)", seccion="EJECUCIÓN"),
    Parametro("NOMBRE_BACKEND", None, ayuda="None = el equipo menos ocupado de tu instancia. Donostia: "
              "comprueba el nombre en quantum.cloud.ibm.com/computers (p. ej. ibm_basquecountry)"),
    Parametro("BACKEND_FALSO", "FakeFez", opciones=("FakeFez", "FakeMarrakesh", "FakeKingston",
                                                   "FakeAachen", "FakeTorino"),
              ayuda="equipo simulado para simulador_ruido (FakeFez = Heron r2 de 156 qubits)"),
    Parametro("SHOTS", 4000, 100, 100000, ayuda="mediciones del circuito final. En QPU real cada shot cuesta "
              "~0,3 ms de tiempo cuántico + unos segundos fijos: 4000 ≈ 3-5 s"),
    Parametro("NIVEL_TRANSPILACION", 2, 0, 3, ayuda="optimización del transpilador; 3 = menos puertas"),
    Parametro("CONFIRMAR_ENVIO", True, ayuda="pedir confirmación antes de enviar el trabajo a IBM"),
    Parametro("MOSTRAR_GRAFICOS", False, ayuda="True: además de guardar los PNG, abre ventanas",
              seccion="RESULTADOS"),
    Parametro("CARPETA_EJECUCIONES", "ejecuciones", ayuda="subcarpeta (dentro de practicas/ibm/maxcut/) para los resultados"),
]

CABECERA_PARAMETROS = [
    "PARÁMETROS DEL EJERCICIO: MAX-CUT CON QAOA",
    "",
    "Formato: VARIABLE = valor   # mín | máx | normal (valor por defecto) | explicación",
    "Cambia solo el valor; lo que va detrás de # es un comentario.",
    "Los argumentos de la línea de comandos (--ibm, --grafo, --capas, --set ...) tienen prioridad.",
    "ATENCIÓN: --config ARCHIVO lee ese archivo EN LUGAR de este (este se ignora por completo).",
    "",
    "Ejercicios recomendados:",
    "  1. GRAFO = anillo6                  compruébalo a mano: la solución alterna A, B, A, B...",
    "  2. GRAFO = red5, CAPAS_QAOA = 1     el ejercicio base; después prueba CAPAS_QAOA = 2.",
    "  3. MODO = simulador_ruido           el mismo circuito con el ruido de un procesador real.",
    "  4. MODO = ibm                       ordenador cuántico real (consume unos segundos de cuota).",
]

CONFIG = Configuracion(PARAMETROS, CARPETA / "parametros.txt", CABECERA_PARAMETROS)
CFG = CONFIG.valores

COLOR_A, COLOR_B, COLOR_CORTE = "#2e86ab", "#f6ae2d", "#d1495b"


# -----------------------------------------------------------------------------
# 1. El problema
# -----------------------------------------------------------------------------
def crear_grafo(nombre: str, n: int = 6, semilla: int = 7) -> tuple[int, list[tuple[int, int]]]:
    """(número de nodos, enlaces). 'aleatorio': cada pareja se enlaza con probabilidad 1/2."""
    if nombre != "aleatorio":
        return GRAFOS[nombre]
    rng = np.random.default_rng(semilla)
    enlaces = [(i, j) for i in range(n) for j in range(i + 1, n) if rng.random() < 0.5]
    if not enlaces:
        raise SystemExit("El grafo aleatorio no tiene enlaces: cambia SEMILLA o NUM_NODOS.")
    return n, enlaces


def todos_los_cortes(n: int, enlaces) -> np.ndarray:
    """Enlaces cortados por cada una de las 2^n divisiones posibles.

    El índice k es la división: el bit i de k es el grupo del nodo i (igual que
    Qiskit, donde el qubit 0 es el bit de la derecha de la cadena medida).
    """
    k = np.arange(2 ** n)
    return sum(((k >> i) & 1) != ((k >> j) & 1) for i, j in enlaces).astype(int)


def cadena(k: int, n: int) -> str:
    """Índice -> cadena de bits como la escribe Qiskit (nodo 0 a la derecha)."""
    return format(k, f"0{n}b")


def grupos(texto: str) -> str:
    """'01101' -> 'A={0,3} B={1,2,4}' (el nodo 0 es el último carácter)."""
    bits = texto[::-1]
    a = [str(i) for i, b in enumerate(bits) if b == "0"]
    b = [str(i) for i, b in enumerate(bits) if b == "1"]
    return f"A={{{','.join(a)}}} B={{{','.join(b)}}}"


# -----------------------------------------------------------------------------
# 2. El circuito QAOA
# -----------------------------------------------------------------------------
def circuito_qaoa(n: int, enlaces, gammas, betas, medir: bool = False) -> QuantumCircuit:
    """H en todos los qubits y, en cada capa, RZZ(2·gamma) por enlace y RX(2·beta) por nodo.

    RZZ «premia» que los dos extremos de un enlace sean distintos (enlace cortado).
    RX mezcla las soluciones para que la interferencia refuerce las buenas.
    """
    qc = QuantumCircuit(n)
    qc.h(range(n))
    for gamma, beta in zip(gammas, betas):
        qc.barrier()
        for i, j in enlaces:
            qc.rzz(2 * gamma, i, j)
        qc.rx(2 * beta, range(n))
    if medir:
        qc.measure_all()
    return qc


def probabilidades(n, enlaces, gammas, betas) -> np.ndarray:
    """Probabilidad exacta de cada división (simulación del vector de estado)."""
    return Statevector(circuito_qaoa(n, enlaces, gammas, betas)).probabilities()


def paisaje(n, enlaces, cortes, puntos: int):
    """Corte medio con 1 capa en una rejilla gamma ∈ [0, π/2], beta ∈ [-π/4, π/4].

    Fuera de esa zona el paisaje se repite por simetría, así que no hace falta mirar más.
    """
    gammas = np.linspace(0, np.pi / 2, puntos)
    betas = np.linspace(-np.pi / 4, np.pi / 4, puntos)
    valores = np.array([[probabilidades(n, enlaces, [g], [b]) @ cortes for g in gammas] for b in betas])
    return gammas, betas, valores


def optimizar(n, enlaces, cortes, gamma0: float, beta0: float, capas: int):
    """COBYLA maximiza el corte medio y se queda con el mejor de varios puntos de partida.

    Puntos de partida: el mejor de la rejilla (solo con 1 capa) y tres «rampas» que imitan
    un proceso adiabático: gamma crece y |beta| decrece capa a capa.
    """
    from scipy.optimize import minimize

    k = (np.arange(capas) + 0.5) / capas
    inicios = [np.concatenate([k * paso, -(1 - k) * paso]) for paso in (0.5, 0.75, 1.0)]
    if capas == 1:
        inicios.insert(0, np.array([gamma0, beta0]))
    evaluaciones = []

    def menos_corte_medio(theta):
        valor = probabilidades(n, enlaces, theta[:capas], theta[capas:]) @ cortes
        evaluaciones.append(valor)
        return -valor

    mejor = min((minimize(menos_corte_medio, x0, method="COBYLA", options={"maxiter": 400, "rhobeg": 0.2})
                 for x0 in inicios), key=lambda r: r.fun)
    return mejor.x[:capas], mejor.x[capas:], len(evaluaciones)


# -----------------------------------------------------------------------------
# 3. Gráficos
# -----------------------------------------------------------------------------
def dibujar_grafo(ax, n, enlaces, texto: str | None = None, titulo: str = "") -> None:
    """Nodos en círculo. Con una división (cadena de bits) colorea los grupos y marca los enlaces cortados."""
    import matplotlib.pyplot as plt

    angulos = np.pi / 2 - 2 * np.pi * np.arange(n) / n
    xy = np.column_stack([np.cos(angulos), np.sin(angulos)])
    bits = texto[::-1] if texto else "0" * n
    for i, j in enlaces:
        cortado = texto is not None and bits[i] != bits[j]
        ax.plot(*xy[[i, j]].T, color=COLOR_CORTE if cortado else "#9aa5b1", lw=3 if cortado else 1.5,
                ls="--" if cortado else "-", zorder=1)
    for i in range(n):
        color = (COLOR_B if bits[i] == "1" else COLOR_A) if texto else "#dddddd"
        ax.add_patch(plt.Circle(xy[i], 0.13, fc=color, ec="black", zorder=2))
        ax.text(*xy[i], str(i), ha="center", va="center", fontsize=12, fontweight="bold", zorder=3)
    ax.set_xlim(-1.3, 1.3)
    ax.set_ylim(-1.3, 1.3)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=11)


def figura_grafo(n, enlaces, optimas: list[str], corte_max: int, archivo: Path) -> None:
    import matplotlib.pyplot as plt

    fig, ejes = plt.subplots(1, 2, figsize=(10, 5.2))
    dibujar_grafo(ejes[0], n, enlaces, titulo=f"Red: {n} nodos y {len(enlaces)} enlaces")
    dibujar_grafo(ejes[1], n, enlaces, optimas[0],
                  f"Corte máximo: {corte_max} enlaces cortados\n{grupos(optimas[0])}  (cadena {optimas[0]})")
    fig.suptitle("Max-Cut: dividir la red en dos grupos (azul = A, naranja = B)", fontsize=13, fontweight="bold")
    fig.text(0.5, 0.03, "Rojo discontinuo = enlace cortado (une nodos de grupos distintos). "
             f"Hay {len(optimas)} división(es) óptima(s).", ha="center", fontsize=10)
    fig.savefig(archivo, dpi=110)


def figura_paisaje(gammas, betas, valores, corte_max, azar: float, punto, archivo: Path) -> None:
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7.5, 5.5))
    imagen = ax.imshow(valores, origin="lower", aspect="auto", cmap="viridis",
                       extent=(gammas[0], gammas[-1], betas[0], betas[-1]))
    barra = fig.colorbar(imagen, ax=ax, label="Corte medio (enlaces cortados)")
    barra.ax.axhline(azar, color="white", lw=2)
    barra.ax.text(-0.1, azar, f"azar {azar:.1f} ", ha="right", va="center", fontsize=9,
                  transform=barra.ax.get_yaxis_transform())
    ax.plot(*punto, "r*", markersize=16, label=f"Mejor punto: corte medio {valores.max():.2f}")
    ax.set_xlabel("γ (gamma): fuerza del bloque de coste")
    ax.set_ylabel("β (beta): fuerza del mezclador")
    ax.set_title(f"Paisaje de QAOA con 1 capa (máximo posible: {corte_max})\n"
                 "amarillo = ángulos buenos · morado = ángulos malos")
    ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(archivo, dpi=110)


def figura_resultados(n, enlaces, conteos: dict, cortes, corte_max, optimas, titulo, subtitulo,
                      archivo: Path) -> None:
    import matplotlib.pyplot as plt

    total = sum(conteos.values())
    principales = sorted(conteos.items(), key=lambda kv: -kv[1])[:16]
    fig, ejes = plt.subplots(1, 2, figsize=(13, 5.6), gridspec_kw={"width_ratios": [1.6, 1]})
    ax = ejes[0]
    colores = [COLOR_CORTE if c in optimas else "#9aa5b1" for c, _ in principales]
    ax.bar(range(len(principales)), [v / total for _, v in principales], color=colores)
    ax.set_xticks(range(len(principales)), [f"{c}\n({cortes[int(c, 2)]})" for c, _ in principales],
                  rotation=60, fontsize=8, family="DejaVu Sans Mono")
    ax.set_ylabel("Frecuencia")
    ax.set_title(f"Divisiones más medidas ({total} shots). Rojo = óptima · (n) = enlaces cortados")
    mejor = max(conteos, key=lambda c: (cortes[int(c, 2)], conteos[c]))
    dibujar_grafo(ejes[1], n, enlaces, mejor,
                  f"Mejor división medida: {cortes[int(mejor, 2)]} de {corte_max} cortados\n{grupos(mejor)}")
    fig.suptitle(titulo, fontsize=13, fontweight="bold", y=0.985)
    fig.text(0.5, 0.925, subtitulo, ha="center", va="top", fontsize=10.5, color="#333")
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    fig.savefig(archivo, dpi=110)


# -----------------------------------------------------------------------------
# 4. Ejecución
# -----------------------------------------------------------------------------
def obtener_backend(n_qubits: int):
    if CFG.MODO == "ibm":
        return elegir_backend(conectar_ibm(), n_qubits, CFG.NOMBRE_BACKEND)
    from qiskit_ibm_runtime import fake_provider

    return getattr(fake_provider, CFG.BACKEND_FALSO)()


def ejecutar_en_backend(backend, carpeta: Path, qc: QuantumCircuit, info: dict) -> dict:
    """Transpilar para el equipo, enviar un trabajo Sampler y guardar la ficha del equipo."""
    from qiskit.transpiler import generate_preset_pass_manager
    from qiskit_ibm_runtime import SamplerV2

    real = CFG.MODO == "ibm"
    info["equipo"] = backend.name
    print(f"Equipo: {backend.name} ({backend.num_qubits} qubits)"
          + ("  <- ORDENADOR CUÁNTICO REAL" if real else "  <- simulación local con su modelo de ruido"),
          flush=True)
    isa = generate_preset_pass_manager(backend=backend, optimization_level=CFG.NIVEL_TRANSPILACION,
                                       seed_transpiler=CFG.SEMILLA).run(qc)
    dos_q = sum(1 for inst in isa.data if inst.operation.num_qubits == 2)
    print(f"Circuito transpilado (traducido a las puertas del equipo): profundidad {isa.depth()}, "
          f"puertas de 2 qubits: {dos_q}", flush=True)
    fidelidad = fidelidad_estimada(isa, backend)
    if fidelidad is not None:
        info["fidelidad_estimada"] = fidelidad
        print(f"Fidelidad estimada del circuito (sin ningún error): {100 * fidelidad:.1f} %", flush=True)
    if real:
        confirmar(f"Se enviará 1 trabajo de {CFG.SHOTS} shots a {backend.name}.", CFG.CONFIRMAR_ENVIO)

    sampler = SamplerV2(mode=backend)
    sampler.options.default_shots = CFG.SHOTS
    if real:  # mitigación ligera de errores
        sampler.options.dynamical_decoupling.enable = True
        sampler.options.dynamical_decoupling.sequence_type = "XY4"
        sampler.options.twirling.enable_gates = True
    pendientes = trabajos_pendientes(backend)
    inicio = time.perf_counter()
    job = sampler.run([isa])
    info["id_trabajo"] = job.job_id()
    print(f"Trabajo enviado. ID: {job.job_id()}", flush=True)
    conteos = esperar_resultado(job, "el trabajo")[0].data.meas.get_counts()
    registro = [tiempos_trabajo(job, time.perf_counter() - inicio)]
    t = registro[0]
    print(f"Espera: {t['espera_s']:.1f} s" + (f", en cola {t['cola_s']:.1f} s" if t["cola_s"] is not None else "")
          + (f", tiempo cuántico facturado {t['qpu_s']} s" if real and t["qpu_s"] is not None else ""))
    if real:
        info["tiempo_cuantico_s"] = t["qpu_s"]
    equipo = describir_equipo(backend, isa, pendientes)
    guardar_equipo(carpeta, equipo, registro, {
        "Shots": CFG.SHOTS, "Nivel de transpilación": CFG.NIVEL_TRANSPILACION,
        "Desacoplamiento dinámico": "XY4" if real else "no (simulación)",
        "Twirling de puertas": "sí" if real else "no (simulación)",
        "Grafo": CFG.GRAFO, "Capas QAOA": CFG.CAPAS_QAOA})
    seccion("ORDENADOR CUÁNTICO UTILIZADO" if real else "EQUIPO SIMULADO (modelo de ruido)")
    imprimir_equipo(equipo)
    return conteos


def escribir_resumen(carpeta: Path, fecha: datetime, d: dict) -> None:
    """resumen.md: informe breve con las imágenes y la tabla de indicadores."""
    lineas = [
        f"# Max-Cut con QAOA · {CFG.GRAFO} · {d['n']} qubits · {d['donde']}", "",
        f"**Ejecución:** {fecha:%Y-%m-%d %H:%M:%S} · {CFG.CAPAS_QAOA} capa(s) · {CFG.SHOTS} shots · "
        f"tiempo del script: {d['tiempo_total_s']} s  ",
        f"**Parámetros:** `{relativa(CONFIG.archivo_leido)}`",
    ]
    if CFG.MODO == "ibm":
        lineas.append(f"**Ordenador cuántico:** {d.get('equipo', '?')} · trabajo `{d.get('id_trabajo', '-')}` · "
                      f"tiempo cuántico facturado: {d.get('tiempo_cuantico_s', 'no disponible')} s")
    n, m, max_ = d["n"], d["enlaces"], d["corte_max"]
    impar = ("" if max_ == m else
             f" No se pueden cortar los {m}: la red tiene ciclos de longitud impar (por ejemplo un "
             "triángulo), y en un ciclo impar siempre quedan dos vecinos en el mismo grupo.")
    real = CFG.MODO != "simulador"
    lineas += [
        "", "## 1. El problema: la red y su mejor división", "", "![Grafo](grafo.png)", "",
        f"**Cómo leer la imagen.** A la izquierda está la red: cada círculo es un **nodo** (un switch, un "
        f"servidor...) y cada línea un **enlace**. Cada nodo será un **qubit**, así que se usan {n} qubits. "
        f"A la derecha, la mejor división posible, calculada por **fuerza bruta**: el ordenador clásico prueba "
        f"las 2^{n} = {2 ** n} divisiones y cuenta los enlaces cortados de cada una.",
        "",
        "- **Azul = grupo A** (el qubit vale 0) · **naranja = grupo B** (el qubit vale 1).",
        "- **Línea roja discontinua** = enlace **cortado** (une nodos de grupos distintos). "
        "**Línea gris** = enlace no cortado.",
        f"- El máximo es **{max_} de {m} enlaces**.{impar}",
        f"- Hay {d['n_optimas']} divisiones óptimas, pero van por parejas: intercambiar los colores "
        "(A↔B) da la misma solución.",
        "",
        "Con pocos nodos la fuerza bruta es instantánea, pero cada nodo más duplica las posibilidades "
        "(50 nodos ≈ 10^15). Por eso interesa un algoritmo como QAOA. Aquí la usamos para saber la respuesta "
        "correcta y comprobar si QAOA acierta.",
        "",
        "## 2. El paisaje: dónde están los mejores ángulos", "", "![Paisaje](paisaje.png)", "",
        "**Qué representa.** El circuito QAOA tiene dos «ruedas» que hay que ajustar, dos ángulos:",
        "",
        "- **γ (gamma), eje horizontal:** cuánto se **premia cortar enlaces** (bloque de coste, puertas RZZ).",
        "- **β (beta), eje vertical:** cuánto se **mezclan** las divisiones entre sí (mezclador, puertas RX).",
        "",
        f"El mapa prueba {d['puntos']} combinaciones de (γ, β) con 1 capa y pinta cada una con el **corte medio** "
        "que se obtendría al medir muchas veces:",
        "",
        f"- **Amarillo** = ángulos buenos: de media se cortan muchos enlaces (hasta {d['corte_rejilla']:.2f}).",
        f"- **Verde azulado** = igual que elegir al azar (de media {m / 2:.1f} enlaces, la mitad de {m}).",
        f"- **Morado oscuro** = ángulos malos: el circuito «busca» lo contrario y corta menos que el azar "
        f"(hasta {d['corte_min_rejilla']:.2f}).",
        f"- **Estrella roja** = el mejor punto de la rejilla: γ = {d['gamma0']:.2f}, β = {d['beta0']:.2f}.",
        "",
        "Elegir los ángulos es la parte **clásica** de QAOA: un optimizador (COBYLA) parte de los mejores "
        f"puntos y los afina hasta γ = {d['gammas']}, β = {d['betas']}. Fuera de esta zona el dibujo se repite, "
        "así que no hace falta mirar más ángulos. Con p capas hay 2·p ruedas y ya no se puede dibujar, "
        "pero la idea es la misma: buscar la combinación que da más corte medio.",
        "",
        "## 3. El resultado: qué se ha medido", "", "![Resultados](resultados.png)", "",
        f"**Barras (izquierda):** las divisiones medidas con más frecuencia en {d['total_shots']} shots "
        "(repeticiones). Las **rojas** son óptimas; el número entre paréntesis es cuántos enlaces corta cada "
        "una. Para leer una cadena, el **nodo 0 es el bit de la derecha**: "
        f"`{d['mejor_medida']}` → {grupos(d['mejor_medida'])}.",
        "",
        "**Red (derecha):** la mejor división que ha aparecido entre las medidas, con los mismos colores que "
        "en la imagen 1.",
        "",
        "Un ordenador cuántico no da «la respuesta» de una vez: da **probabilidades**. QAOA consigue que las "
        "buenas divisiones salgan **mucho más a menudo** que al azar. Se mide muchas veces y se elige la mejor.",
        "",
        "| Indicador | Al azar | QAOA ideal | Medido |", "|---|---:|---:|---:|",
        f"| Probabilidad de medir un corte óptimo | {d['p_azar']:.1%} | {d['p_ideal']:.1%} | **{d['p_medida']:.1%}** |",
        f"| Corte medio (de {d['corte_max']}) | {d['medio_azar']:.2f} | {d['medio_ideal']:.2f} | "
        f"**{d['medio_medido']:.2f}** |",
        f"| Ratio de aproximación (corte medio / máximo) | {d['medio_azar'] / d['corte_max']:.2f} | "
        f"{d['medio_ideal'] / d['corte_max']:.2f} | **{d['medio_medido'] / d['corte_max']:.2f}** |",
    ]
    lineas += [
        "",
        "- **Al azar:** lo que saldría lanzando una moneda por cada nodo, sin ordenador cuántico.",
        "- **QAOA ideal:** lo que daría un ordenador cuántico perfecto con estos ángulos (cálculo exacto).",
        "- **Medido:** lo obtenido en esta ejecución"
        + (", con ruido. La diferencia con la columna «QAOA ideal» es el efecto del **ruido** (errores de "
           "puertas, de lectura y decoherencia)." if real else ". Solo difiere del ideal por el azar de los "
           "shots (como lanzar una moneda 100 veces y no sacar exactamente 50 caras)."),
        "- **Ratio de aproximación:** 1,00 sería acertar siempre el corte máximo.",
    ]
    if d.get("fidelidad_estimada") is not None:
        lineas += ["", f"Fidelidad estimada del circuito (probabilidad de ejecutarse sin ningún error): "
                   f"**{100 * d['fidelidad_estimada']:.1f} %**"]
    lineas += ["", f"**Conclusión:** {d['conclusion']}", "",
               *seccion_equipo_md(carpeta, CFG.MODO == "ibm"),
               "Detalle: [salida.txt](salida.txt) · [variables_utilizadas.txt](variables_utilizadas.txt)"
               + (" · [equipo_cuantico.txt](equipo_cuantico.txt)" if (carpeta / "equipo_cuantico.txt").exists()
                  else "")]
    (carpeta / "resumen.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def ejecutar(carpeta: Path, fecha: datetime, backend) -> None:
    t_inicio = time.perf_counter()
    info: dict = {}
    n, enlaces = crear_grafo(CFG.GRAFO, CFG.NUM_NODOS, CFG.SEMILLA)
    donde = {"simulador": "simulador ideal", "simulador_ruido": f"simulación con ruido {CFG.BACKEND_FALSO}",
             "ibm": f"ordenador cuántico real {backend.name if backend else '?'}"}[CFG.MODO]
    CONFIG.guardar_utilizadas(carpeta, fecha, SCRIPT, {"tipo_ejecucion": donde})
    print("MAX-CUT CON QAOA")
    print(f"Fecha y hora: {fecha:%Y-%m-%d %H:%M:%S}")
    print(f"Carpeta de resultados: {relativa(carpeta)}")
    print(f"Parámetros leídos de: {relativa(CONFIG.archivo_leido)}")
    print(f"Tipo de ejecución: {donde}")

    seccion("1. EL PROBLEMA")
    cortes = todos_los_cortes(n, enlaces)
    corte_max = int(cortes.max())
    optimas = [cadena(k, n) for k in np.flatnonzero(cortes == corte_max)]
    print(f"Nodos (= qubits): {n}   Enlaces: {len(enlaces)}")
    print("Enlaces: " + ", ".join(f"{i}-{j}" for i, j in enlaces))
    print(f"Divisiones posibles: 2^{n} = {2 ** n}. Fuerza bruta: corte máximo = {corte_max} enlaces")
    print(f"Divisiones óptimas ({len(optimas)}; cada una y su contraria son la misma solución):")
    for texto in optimas:
        print(f"  {texto}  {grupos(texto)}")
    figura_grafo(n, enlaces, optimas, corte_max, carpeta / "grafo.png")

    seccion("2. PAISAJE CON 1 CAPA (simulación exacta en este ordenador)")
    t0 = time.perf_counter()
    gammas, betas, valores = paisaje(n, enlaces, cortes, CFG.RESOLUCION_PAISAJE)
    fila, columna = np.unravel_index(np.argmax(valores), valores.shape)
    gamma0, beta0 = gammas[columna], betas[fila]
    print(f"{valores.size} parejas (gamma, beta) evaluadas en {time.perf_counter() - t0:.1f} s")
    print(f"Mejor punto de la rejilla: gamma = {gamma0:.3f}, beta = {beta0:.3f} -> corte medio {valores.max():.3f}")
    figura_paisaje(gammas, betas, valores, corte_max, len(enlaces) / 2, (gamma0, beta0), carpeta / "paisaje.png")

    seccion(f"3. OPTIMIZACIÓN DE LOS ÁNGULOS ({CFG.CAPAS_QAOA} capa(s), COBYLA en el ordenador clásico)")
    g, b, evaluaciones = optimizar(n, enlaces, cortes, gamma0, beta0, CFG.CAPAS_QAOA)
    p_ideal = probabilidades(n, enlaces, g, b)
    medio_ideal = float(p_ideal @ cortes)
    p_opt_ideal = float(p_ideal[cortes == corte_max].sum())
    print(f"{evaluaciones} evaluaciones. gamma = {np.round(g, 4)}, beta = {np.round(b, 4)}")
    print(f"Ideal con estos ángulos: corte medio {medio_ideal:.3f} de {corte_max}; "
          f"probabilidad de un corte óptimo {p_opt_ideal:.1%}")
    qc = circuito_qaoa(n, enlaces, g, b, medir=True)
    print(f"Circuito lógico: {n} qubits, {len(enlaces) * CFG.CAPAS_QAOA} puertas RZZ, profundidad {qc.depth()}")
    if n <= 6 and CFG.CAPAS_QAOA == 1:
        print(qc.draw(output="text", fold=120))

    seccion("4. EJECUCIÓN DEL CIRCUITO FINAL")
    if CFG.MODO == "simulador":
        from qiskit.primitives import StatevectorSampler

        conteos = StatevectorSampler(seed=CFG.SEMILLA).run([qc], shots=CFG.SHOTS).result()[0].data.meas.get_counts()
        print(f"Motor: StatevectorSampler de Qiskit (sin ruido), {CFG.SHOTS} shots")
        titulo = "Simulador ideal"
    else:
        conteos = ejecutar_en_backend(backend, carpeta, qc, info)
        titulo = backend.name if CFG.MODO == "ibm" else f"Ruido {backend.name}"

    seccion("5. RESULTADOS")
    total = sum(conteos.values())
    p_medida = sum(v for c, v in conteos.items() if c in optimas) / total
    medio_medido = sum(cortes[int(c, 2)] * v for c, v in conteos.items()) / total
    p_azar = len(optimas) / 2 ** n
    medio_azar = len(enlaces) / 2  # al azar, cada enlace se corta con probabilidad 1/2
    print(f"Divisiones más medidas ({total} shots; nodo 0 a la derecha):")
    for texto, veces in sorted(conteos.items(), key=lambda kv: -kv[1])[:8]:
        marca = "  <- ÓPTIMA" if texto in optimas else ""
        print(f"  {texto}  {veces:6d}  {veces / total:6.1%}  cortes = {cortes[int(texto, 2)]}{marca}")
    print()
    print(f"{'Indicador':<40}{'Al azar':>10}{'Ideal':>10}{'Medido':>10}")
    print(f"{'Probabilidad de un corte óptimo':<40}{p_azar:>10.1%}{p_opt_ideal:>10.1%}{p_medida:>10.1%}")
    print(f"{'Corte medio':<40}{medio_azar:>10.2f}{medio_ideal:>10.2f}{medio_medido:>10.2f}")
    veces = p_medida / p_azar
    conclusion = (f"QAOA mide un corte óptimo el {p_medida:.1%} de las veces, {veces:.1f} veces más que "
                  f"eligiendo al azar ({p_azar:.1%}); corte medio {medio_medido:.2f} de {corte_max}.")
    if p_medida <= 1.2 * p_azar:
        conclusion += " El resultado apenas mejora el azar: el ruido ha borrado la señal."
    elif p_medida < 0.8 * p_opt_ideal:
        conclusion += f" El ruido reduce el resultado respecto al ideal ({p_opt_ideal:.1%})."

    seccion("6. CONCLUSIÓN")
    print(conclusion)
    info.update(enlaces=len(enlaces), n_optimas=len(optimas), puntos=valores.size, gamma0=gamma0, beta0=beta0,
                corte_rejilla=float(valores.max()), corte_min_rejilla=float(valores.min()),
                gammas=np.round(g, 3).tolist(), betas=np.round(b, 3).tolist(), total_shots=total,
                mejor_medida=max(conteos, key=lambda c: (cortes[int(c, 2)], conteos[c])))
    info.update(n=n, donde=donde, corte_max=corte_max, p_azar=p_azar, p_ideal=p_opt_ideal, p_medida=p_medida,
                medio_azar=medio_azar, medio_ideal=medio_ideal, medio_medido=medio_medido, conclusion=conclusion,
                tiempo_total_s=round(time.perf_counter() - t_inicio, 1))
    print(f"Tiempo total: {info['tiempo_total_s']} s")
    subtitulo = f"{n} qubits · {CFG.CAPAS_QAOA} capa(s) · {donde}"
    if info.get("tiempo_cuantico_s") is not None:
        subtitulo += f" · tiempo cuántico facturado: {info['tiempo_cuantico_s']} s"
    figura_resultados(n, enlaces, conteos, cortes, corte_max, optimas,
                      f"Max-Cut ({CFG.GRAFO}): {titulo}", subtitulo, carpeta / "resultados.png")
    CONFIG.guardar_utilizadas(carpeta, fecha, SCRIPT, {k: info[k] for k in (
        "donde", "corte_max", "p_azar", "p_ideal", "p_medida", "medio_ideal", "medio_medido", "gammas", "betas",
        "equipo", "id_trabajo", "tiempo_cuantico_s", "fidelidad_estimada", "tiempo_total_s") if k in info})
    escribir_resumen(carpeta, fecha, info)
    print()
    print("Archivos generados en la carpeta de resultados:")
    for archivo in sorted(carpeta.iterdir()):
        print(f"  {archivo.name}")


def leer_argumentos():
    parser = argparse.ArgumentParser(
        description="Max-Cut con QAOA. La configuración se lee de practicas/ibm/maxcut/parametros.txt.")
    parser.add_argument("--config", help="archivo de parámetros alternativo (p. ej. variables_utilizadas.txt)")
    parser.add_argument("--ibm", action="store_true", help="ejecutar en un ordenador cuántico real de IBM")
    parser.add_argument("--modo", choices=["simulador", "simulador_ruido", "ibm"])
    parser.add_argument("--grafo", choices=["red5", "anillo6", "red8", "aleatorio"], help="GRAFO")
    parser.add_argument("--capas", type=int, help="CAPAS_QAOA")
    parser.add_argument("--shots", type=int, help="SHOTS")
    parser.add_argument("--backend", help="NOMBRE_BACKEND")
    parser.add_argument("--set", action="append", metavar="VARIABLE=valor",
                        help="cambiar cualquier variable; se puede repetir")
    return parser.parse_args()


def main() -> None:
    args = leer_argumentos()
    CONFIG.cargar(args.config, {"MODO": "ibm" if args.ibm else args.modo, "GRAFO": args.grafo,
                                "CAPAS_QAOA": args.capas, "SHOTS": args.shots, "NOMBRE_BACKEND": args.backend},
                  args.set)
    import matplotlib

    if not CFG.MOSTRAR_GRAFICOS:
        matplotlib.use("Agg")  # solo guardar archivos, sin ventanas
    n, _ = crear_grafo(CFG.GRAFO, CFG.NUM_NODOS, CFG.SEMILLA)
    # Con MODO ibm se elige el equipo antes de crear la carpeta, para incluir su nombre.
    backend = obtener_backend(n) if CFG.MODO != "simulador" else None
    nombre = CFG.GRAFO if CFG.GRAFO != "aleatorio" else f"aleatorio{n}"
    sufijo = {"simulador": f"simulador_{nombre}", "simulador_ruido": f"ruido_{backend.name if backend else ''}_{nombre}",
              "ibm": f"{backend.name if backend else ''}_{nombre}"}[CFG.MODO]
    fecha = datetime.now()
    carpeta = crear_carpeta_ejecucion(carpeta_tipo(CARPETA / CFG.CARPETA_EJECUCIONES, CFG.MODO), sufijo, fecha)
    ejecutar_registrando(lambda: ejecutar(carpeta, fecha, backend), carpeta)
    if CFG.MOSTRAR_GRAFICOS:
        import matplotlib.pyplot as plt

        plt.show()


if __name__ == "__main__":
    main()
