"""Primer circuito cuántico: estado de Bell (o GHZ de n qubits) en simulador o en IBM.

La configuración se lee de `parametros.txt` (misma carpeta), con líneas del tipo

    CIRCUITO = bell           # opciones: bell, ghz | normal: bell | explicación...

Cada ejecución crea una carpeta con su fecha y hora:
    ejecuciones/simulacion/AAAA-MM-DD_HH-MM-SS_simulador_bell/
    ejecuciones/real_quantum/AAAA-MM-DD_HH-MM-SS_<equipo>_bell/
con variables_utilizadas.txt, circuito.png, salida.txt, resultados.png y, si se
usa un equipo, equipo_cuantico.txt.

Ejemplos (ver instrucciones.txt):
    python practicas/ibm/hello_world/hello_world.py                 # Bell en el simulador
    python practicas/ibm/hello_world/hello_world.py --ibm           # Bell en un ordenador cuántico real
    python practicas/ibm/hello_world/hello_world.py --circuito ghz --qubits 5

El envío a IBM consume cuota y puede esperar en cola. Credenciales en .env
(copia .env.example). Tutorial: docs/tutorial_circuito_bell.md
"""

import argparse
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp, Statevector

CARPETA = Path(__file__).resolve().parent
sys.path.insert(0, str(CARPETA.parent))  # para importar el módulo común del proyecto
from comun.ejecucion import (  # noqa: E402
    Configuracion, Parametro, carpeta_tipo, confirmar, conectar_ibm, crear_carpeta_ejecucion,
    describir_equipo, ejecutar_registrando, elegir_backend, guardar_equipo, imprimir_equipo, relativa,
    seccion, tiempos_trabajo, esperar_resultado, seccion_equipo_md, trabajos_pendientes, fidelidad_estimada)

SCRIPT = "practicas/ibm/hello_world/hello_world.py"

# Cada etiqueta describe un observable: I es identidad, X y Z son operadores
# de Pauli. En Qiskit, el qubit 1 está a la izquierda y el qubit 0 a la derecha.
LABELS = ("IZ", "IX", "ZI", "XI", "ZZ", "XX")

PARAMETROS = [
    Parametro("CIRCUITO", "bell", opciones=("bell", "ghz"),
              ayuda="bell = 2 qubits (|00>+|11>)/√2; ghz = NUM_QUBITS qubits (|0...0>+|1...1>)/√2",
              seccion="CIRCUITO"),
    Parametro("NUM_QUBITS", 5, 2, 156, ayuda="solo para ghz. Simulador: hasta LIMITE_QUBITS_SIMULADOR; "
              "QPU real: 5-20 normal, 100 o más es un reto (ruido)"),
    Parametro("MODO", "simulador", opciones=("simulador", "simulador_ruido", "ibm"),
              ayuda="simulador = ideal local; simulador_ruido = ruido de un Heron (pip install qiskit-aer); "
              "ibm = ordenador cuántico real, consume cuota (equivale a --ibm)", seccion="EJECUCIÓN"),
    Parametro("NOMBRE_BACKEND", None, ayuda="None = el equipo menos ocupado de tu instancia. Donostia: "
              "comprueba el nombre en quantum.cloud.ibm.com/computers (p. ej. ibm_basquecountry)"),
    Parametro("BACKEND_FALSO", "FakeFez", opciones=("FakeFez", "FakeMarrakesh", "FakeKingston",
                                                   "FakeAachen", "FakeTorino"),
              ayuda="equipo simulado para simulador_ruido (FakeFez = Heron r2 de 156 qubits)"),
    Parametro("SHOTS", 5000, 100, 100000, ayuda="mediciones por circuito. En QPU real cada shot cuesta ~0,3 ms "
              "de tiempo cuántico + unos segundos fijos por trabajo (aquí 2 trabajos): 5000 ≈ 5-10 s en total. "
              "Para ahorrar cuota: --shots 2000 o MEDIR_CUENTAS = False (1 solo trabajo)"),
    Parametro("NIVEL_RESILIENCIA", 1, 0, 2, ayuda="mitigación de errores del Estimator en IBM: "
              "0 = ninguna, 1 = lectura (TREX), 2 = además extrapolación a ruido cero (más tiempo)"),
    Parametro("DESACOPLAMIENTO_DINAMICO", True, ayuda="secuencia XY4 en los qubits en espera (solo IBM)"),
    Parametro("NIVEL_TRANSPILACION", 1, 0, 3, ayuda="optimización del transpilador; 3 = menos puertas"),
    Parametro("MEDIR_CUENTAS", True, ayuda="además de los valores esperados, medir cadenas de bits "
              "(histograma). En IBM es un segundo trabajo"),
    Parametro("CONFIRMAR_ENVIO", True, ayuda="pedir confirmación antes de enviar trabajos a IBM"),
    Parametro("LIMITE_QUBITS_SIMULADOR", 20, 2, 24, ayuda="máximo de qubits en simulación (memoria 2^n)",
              seccion="SIMULACIÓN Y RESULTADOS"),
    Parametro("MOSTRAR_GRAFICOS", False, ayuda="True: además de guardar los PNG, abre ventanas"),
    Parametro("CARPETA_EJECUCIONES", "ejecuciones", ayuda="subcarpeta (dentro de practicas/ibm/hello_world/) para los resultados"),
]

CABECERA_PARAMETROS = [
    "PARÁMETROS DEL EJERCICIO: PRIMER CIRCUITO CUÁNTICO (BELL / GHZ)",
    "",
    "Formato: VARIABLE = valor   # mín | máx | normal (valor por defecto) | explicación",
    "Cambia solo el valor; lo que va detrás de # es un comentario.",
    "Los argumentos de la línea de comandos (--ibm, --circuito, --qubits, --set ...) tienen prioridad.",
    "ATENCIÓN: --config ARCHIVO lee ese archivo EN LUGAR de este (este se ignora por completo).",
    "",
    "Ejercicios recomendados:",
    "  1. CIRCUITO = bell                      2 qubits: el «hola mundo» cuántico.",
    "  2. CIRCUITO = ghz, NUM_QUBITS = 5       entrelazamiento de 5 qubits.",
    "  3. CIRCUITO = ghz, NUM_QUBITS = 20-100  solo en QPU real: cómo decae la correlación con el ruido.",
]

CONFIG = Configuracion(PARAMETROS, CARPETA / "parametros.txt", CABECERA_PARAMETROS)
CFG = CONFIG.valores


# -----------------------------------------------------------------------------
# Circuitos y observables
# -----------------------------------------------------------------------------
def create_circuit() -> QuantumCircuit:
    """Preparar el estado de Bell (|00> + |11>) / sqrt(2)."""
    circuit = QuantumCircuit(2)
    # H crea una superposición en el qubit 0; CX entrelaza los dos qubits.
    circuit.h(0)
    circuit.cx(0, 1)
    return circuit


def crear_ghz(n: int) -> QuantumCircuit:
    """Estado GHZ (|0...0> + |1...1>) / sqrt(2): H y una cadena de CX."""
    circuito = QuantumCircuit(n)
    circuito.h(0)
    for i in range(n - 1):
        circuito.cx(i, i + 1)
    return circuito


def observables(circuito: str, n: int) -> tuple[list[str], list[SparsePauliOp]]:
    """Bell: IZ, IX, ZI, XI, ZZ, XX. GHZ: correlaciones Z0·Zi para i = 1..n-1."""
    if circuito == "bell":
        return list(LABELS), [SparsePauliOp(etiqueta) for etiqueta in LABELS]
    etiquetas = [f"Z0Z{i}" for i in range(1, n)]
    ops = [SparsePauliOp.from_sparse_list([("ZZ", [0, i], 1.0)], num_qubits=n) for i in range(1, n)]
    return etiquetas, ops


def valores_ideales(circuito: QuantumCircuit, ops, tipo: str) -> np.ndarray:
    """Valores esperados exactos; para GHZ grandes se usa el resultado teórico (todos 1)."""
    if circuito.num_qubits <= CFG.LIMITE_QUBITS_SIMULADOR:
        estado = Statevector.from_instruction(circuito)
        return np.array([estado.expectation_value(op).real for op in ops])
    if tipo == "ghz":
        return np.ones(len(ops))
    raise SystemExit("Demasiados qubits para calcular el resultado ideal.")


def run_local(circuit: QuantumCircuit) -> None:
    """Resultados ideales exactos del circuito de Bell (usado también por el notebook)."""
    state = Statevector.from_instruction(circuit)
    print("\nEstado ideal:", state)
    print("Probabilidades ideales:", state.probabilities_dict())
    print("\nValores esperados ideales:")
    for label in LABELS:
        print(f"  {label}: {state.expectation_value(SparsePauliOp(label)).real:+.4f}")


# -----------------------------------------------------------------------------
# Gráficos
# -----------------------------------------------------------------------------
def figura_circuito(circuito: QuantumCircuit, tipo: str, archivo: Path) -> None:
    """Esquema del circuito (cables, H y CX) y lo que se espera obtener."""
    import matplotlib.pyplot as plt

    n = circuito.num_qubits
    if tipo == "bell":
        titulo = "Circuito de Bell: 2 qubits entrelazados"
        explicacion = ["Estado preparado: (|00> + |11>) / √2",
                       "H pone q0 en superposición; CX copia su valor en q1 (entrelazamiento).",
                       "Ideal: se mide 00 o 11 con un 50 % cada uno; nunca 01 ni 10.",
                       "Valores esperados ideales: IZ = IX = ZI = XI = 0;  ZZ = XX = +1."]
    else:
        ceros, unos = "0" * min(n, 12) + ("…" if n > 12 else ""), "1" * min(n, 12) + ("…" if n > 12 else "")
        titulo = f"Circuito GHZ de {n} qubits"
        explicacion = [f"Estado preparado: (|{ceros}> + |{unos}>) / √2",
                       "H en q0 y una cadena de CX: todos los qubits quedan entrelazados.",
                       "Ideal: solo se mide la cadena de todos 0 o la de todos 1 (50 % cada una).",
                       f"Correlaciones ideales Z0·Zi = +1 para i = 1..{n - 1}."]
        if n > 12:
            explicacion.append(f"(Se dibujan 6 de los {n} qubits; el resto sigue la misma cadena de CX.)")
    mostrados = n if n <= 12 else 6
    alto = 0.55 * mostrados + 0.35 * len(explicacion) + 1.4
    fig = plt.figure(figsize=(max(6.5, 1.0 * mostrados + 3), alto))
    ax = fig.add_axes((0.04, (0.35 * len(explicacion) + 0.5) / alto, 0.92,
                       (0.55 * mostrados + 0.3) / alto))
    # Cables, puerta H en q0 y una CX por cada pareja de qubits consecutivos.
    largo = mostrados + 1.2
    for q in range(mostrados):
        ax.plot([0, largo], [-q, -q], color="black", lw=1, zorder=1)
        ax.text(-0.15, -q, f"q{q}", ha="right", va="center", fontsize=11, family="DejaVu Sans Mono")
    ax.add_patch(plt.Rectangle((0.3, -0.28), 0.56, 0.56, fc="#2e86ab", ec="black", zorder=2))
    ax.text(0.58, 0, "H", color="white", ha="center", va="center", fontsize=12, fontweight="bold", zorder=3)
    for k in range(mostrados - 1):
        x = 1.4 + k
        ax.plot([x, x], [-k, -(k + 1) - 0.22], color="black", lw=1.4, zorder=2)
        ax.plot(x, -k, "o", color="black", markersize=7, zorder=3)
        ax.add_patch(plt.Circle((x, -(k + 1)), 0.22, fc="white", ec="black", lw=1.4, zorder=3))
        ax.plot([x - 0.22, x + 0.22], [-(k + 1), -(k + 1)], color="black", lw=1.4, zorder=4)
        ax.plot([x, x], [-(k + 1) - 0.22, -(k + 1) + 0.22], color="black", lw=1.4, zorder=4)
    if n > mostrados:
        ax.text(largo / 2, -mostrados + 0.35, f"⋮  (y así hasta q{n - 1})", ha="center", fontsize=10)
    ax.set_xlim(-0.8, largo + 0.1)
    ax.set_ylim(-mostrados + 0.4, 0.6)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.text(0.04, 0.03, "\n".join(explicacion), fontsize=10.5, va="bottom", linespacing=1.6)
    fig.suptitle(titulo, fontsize=13, fontweight="bold")
    fig.savefig(archivo, dpi=110)


def figura_resultados(etiquetas, ideales, medidos, cuentas, titulo_medidos: str, archivo: Path,
                      titulo_general: str = "", subtitulo: str = "") -> None:
    """Valores esperados ideales frente a obtenidos e histograma de cadenas medidas."""
    import matplotlib.pyplot as plt

    columnas = 2 if cuentas else 1
    fig, ejes = plt.subplots(1, columnas, figsize=(7 * columnas, 5.4), squeeze=False)
    ax = ejes[0][0]
    x = np.arange(len(etiquetas))
    ancho = 0.4
    ax.bar(x - ancho / 2, ideales, ancho, label="Ideal", color="#9aa5b1")
    barras = ax.bar(x + ancho / 2, medidos, ancho, label=titulo_medidos, color="#2e86ab")
    if len(etiquetas) <= 12:
        for barra, valor in zip(barras, medidos):
            ax.text(barra.get_x() + barra.get_width() / 2, valor + (0.03 if valor >= 0 else -0.08),
                    f"{valor:+.3f}", ha="center", fontsize=8)
    ax.set_xticks(x, etiquetas, rotation=90 if len(etiquetas) > 12 else 0, fontsize=8 if len(x) > 12 else 10)
    ax.axhline(0, color="black", lw=0.8)
    ax.set_ylim(-1.2, 1.3)
    ax.set_ylabel("Valor esperado")
    ax.set_title("Observables: ideal frente a obtenido")
    ax.legend()
    if cuentas:
        ax = ejes[0][1]
        total = sum(cuentas.values())
        principales = sorted(cuentas.items(), key=lambda kv: -kv[1])[:16]
        nombres = [k if len(k) <= 12 else k[:5] + "…" + k[-5:] for k, _ in principales]
        ax.bar(range(len(principales)), [v / total for _, v in principales], color="#d1495b")
        ax.set_xticks(range(len(principales)), nombres, rotation=60, fontsize=8, family="DejaVu Sans Mono")
        ax.set_ylabel("Frecuencia")
        ax.set_title(f"Cadenas medidas más frecuentes ({total} shots)")
    fig.suptitle(titulo_general, fontsize=13, fontweight="bold", y=0.985)
    fig.text(0.5, 0.925, subtitulo, ha="center", va="top", fontsize=10.5, color="#333")
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    fig.savefig(archivo, dpi=110)


# -----------------------------------------------------------------------------
# Ejecución
# -----------------------------------------------------------------------------
def obtener_backend(n_qubits: int):
    if CFG.MODO == "ibm":
        return elegir_backend(conectar_ibm(), n_qubits, CFG.NOMBRE_BACKEND)
    from qiskit_ibm_runtime import fake_provider

    return getattr(fake_provider, CFG.BACKEND_FALSO)()


def ejecutar_simulador(circuito: QuantumCircuit, ops) -> tuple[np.ndarray, dict | None]:
    """Valores esperados exactos y, si se pide, SHOTS mediciones simuladas."""
    from qiskit.primitives import StatevectorSampler

    medidos = valores_ideales(circuito, ops, CFG.CIRCUITO)
    cuentas = None
    if CFG.MEDIR_CUENTAS:
        con_medidas = circuito.measure_all(inplace=False)
        cuentas = StatevectorSampler(seed=1).run([con_medidas], shots=CFG.SHOTS).result()[0].data.meas.get_counts()
    return medidos, cuentas


def ejecutar_backend(backend, carpeta: Path, circuito: QuantumCircuit, ops, info: dict):
    """Transpilar, enviar Estimator (y Sampler) y guardar la ficha del equipo."""
    from qiskit.transpiler import generate_preset_pass_manager
    from qiskit_ibm_runtime import EstimatorV2, SamplerV2

    real = CFG.MODO == "ibm"
    info["equipo"] = backend.name
    print(f"Equipo: {backend.name} ({backend.num_qubits} qubits)"
          + ("  <- ORDENADOR CUÁNTICO REAL" if real else "  <- simulación local con su modelo de ruido"),
          flush=True)
    t0 = time.perf_counter()
    gestor = generate_preset_pass_manager(backend=backend, optimization_level=CFG.NIVEL_TRANSPILACION)
    isa = gestor.run(circuito)
    ops_isa = [op.apply_layout(isa.layout) for op in ops]
    dos_q = sum(1 for inst in isa.data if inst.operation.num_qubits == 2)
    print(f"Circuito transpilado en {time.perf_counter() - t0:.1f} s: profundidad {isa.depth()}, "
          f"puertas de 2 qubits: {dos_q}", flush=True)
    fidelidad = fidelidad_estimada(isa, backend)
    if fidelidad is not None:
        info["fidelidad_estimada"] = fidelidad
        print(f"Fidelidad estimada del circuito (sin ningún error): {100 * fidelidad:.2f} %", flush=True)
    trabajos = 2 if CFG.MEDIR_CUENTAS else 1
    if real:
        confirmar(f"Se enviarán {trabajos} trabajo(s) de {CFG.SHOTS} shots a {backend.name}.", CFG.CONFIRMAR_ENVIO)

    registro = []
    estimador = EstimatorV2(mode=backend)
    estimador.options.default_shots = CFG.SHOTS
    if real:
        estimador.options.resilience_level = CFG.NIVEL_RESILIENCIA
        estimador.options.dynamical_decoupling.enable = CFG.DESACOPLAMIENTO_DINAMICO
        if CFG.DESACOPLAMIENTO_DINAMICO:
            estimador.options.dynamical_decoupling.sequence_type = "XY4"
    pendientes = trabajos_pendientes(backend)
    inicio = time.perf_counter()
    job = estimador.run([(isa, ops_isa)])
    print(f"Trabajo Estimator enviado. ID: {job.job_id()}", flush=True)
    print("Esperando resultados (puede haber cola)...", flush=True)
    medidos = np.array(esperar_resultado(job, "el trabajo Estimator")[0].data.evs, dtype=float)
    registro.append(tiempos_trabajo(job, time.perf_counter() - inicio))
    info["id_trabajo_estimator"] = job.job_id()

    cuentas = None
    if CFG.MEDIR_CUENTAS:
        isa_medidas = gestor.run(circuito.measure_all(inplace=False))
        sampler = SamplerV2(mode=backend)
        sampler.options.default_shots = CFG.SHOTS
        if real and CFG.DESACOPLAMIENTO_DINAMICO:
            sampler.options.dynamical_decoupling.enable = True
            sampler.options.dynamical_decoupling.sequence_type = "XY4"
        inicio = time.perf_counter()
        job = sampler.run([isa_medidas])
        print(f"Trabajo Sampler enviado. ID: {job.job_id()}", flush=True)
        cuentas = esperar_resultado(job, "el trabajo Sampler")[0].data.meas.get_counts()
        registro.append(tiempos_trabajo(job, time.perf_counter() - inicio))
        info["id_trabajo_sampler"] = job.job_id()

    for i, t in enumerate(registro, start=1):
        cola = f", en cola {t['cola_s']:.1f} s" if t["cola_s"] is not None else ""
        qpu = f", tiempo cuántico facturado {t['qpu_s']} s" if real and t["qpu_s"] is not None else ""
        print(f"Trabajo {i}: espera {t['espera_s']:.1f} s{cola}{qpu}")
    if real:
        info["tiempo_cuantico_s"] = sum(t["qpu_s"] or 0 for t in registro)
    equipo = describir_equipo(backend, isa, pendientes)
    opciones = {"Shots": CFG.SHOTS, "Nivel de transpilación": CFG.NIVEL_TRANSPILACION,
                "Nivel de resiliencia (Estimator)": CFG.NIVEL_RESILIENCIA if real else "no (simulación)",
                "Desacoplamiento dinámico": ("XY4" if CFG.DESACOPLAMIENTO_DINAMICO else "no") if real
                else "no (simulación)",
                "Circuito": CFG.CIRCUITO, "Qubits del circuito": circuito.num_qubits}
    guardar_equipo(carpeta, equipo, registro, opciones)
    seccion("ORDENADOR CUÁNTICO UTILIZADO" if real else "EQUIPO SIMULADO (modelo de ruido)")
    imprimir_equipo(equipo)
    return medidos, cuentas


def escribir_resumen(carpeta: Path, fecha: datetime, n: int, etiquetas, ideales, medidos, cuentas,
                     donde: str, conclusion: str, info: dict) -> None:
    """resumen.md: informe breve de la ejecución con el circuito y los resultados."""
    nombre = "Estado de Bell" if CFG.CIRCUITO == "bell" else "Estado GHZ"
    lineas = [
        f"# {nombre} · {n} qubits" + (f" · {info.get('equipo')} (ordenador cuántico real)"
                                      if CFG.MODO == "ibm" else ""),
        "",
        f"**Ejecución:** {donde} · {fecha:%Y-%m-%d %H:%M:%S} · "
        f"**tiempo de ejecución del script: {info.get('tiempo_total_s', '?')} s**  ",
        f"**Parámetros:** `{relativa(CONFIG.archivo_leido)}` · {CFG.SHOTS} shots",
    ]
    if CFG.MODO == "ibm":
        lineas.append(f"**Ordenador cuántico:** {info.get('equipo', '?')} · trabajo "
                      f"`{info.get('id_trabajo_estimator', '-')}` · tiempo cuántico facturado: "
                      f"{info.get('tiempo_cuantico_s', 'no disponible')} s")
    lineas += ["", "## Circuito", "", "![Circuito](circuito.png)", "", "## Resultado", "",
               "![Resultados](resultados.png)", "", "| Observable | Ideal | Obtenido |", "|---|---:|---:|"]
    mostrar = list(zip(etiquetas, ideales, medidos))
    if len(mostrar) > 8:  # GHZ grandes: primeras y últimas correlaciones
        mostrar = mostrar[:4] + mostrar[-4:]
    lineas += [f"| {e} | {i:+.3f} | {m:+.3f} |" for e, i, m in mostrar]
    if cuentas:
        total = sum(cuentas.values())
        buenas = cuentas.get("0" * n, 0) + cuentas.get("1" * n, 0)
        lineas += ["", f"Cadenas esperadas (todo 0 o todo 1): **{100 * buenas / total:.2f} %** (ideal 100 %): "
                   "el resto son errores causados por el ruido."]
    if info.get("fidelidad_estimada") is not None:
        lineas += ["", f"Fidelidad estimada del circuito (probabilidad de ejecutarse sin ningún error): "
                   f"**{100 * info['fidelidad_estimada']:.2f} %**"]
    lineas += ["", f"**Conclusión:** {conclusion}", "",
               *seccion_equipo_md(carpeta, CFG.MODO == "ibm"),
               "Detalle: [salida.txt](salida.txt) · [variables_utilizadas.txt](variables_utilizadas.txt)"
               + (" · [equipo_cuantico.txt](equipo_cuantico.txt)" if (carpeta / "equipo_cuantico.txt").exists() else "")]
    (carpeta / "resumen.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def ejecutar(carpeta: Path, fecha: datetime, backend) -> None:
    t_inicio = time.perf_counter()
    info: dict = {}
    n = 2 if CFG.CIRCUITO == "bell" else CFG.NUM_QUBITS
    circuito = create_circuit() if CFG.CIRCUITO == "bell" else crear_ghz(n)
    etiquetas, ops = observables(CFG.CIRCUITO, n)
    tipo = {"simulador": "SIMULACIÓN ideal (ordenador clásico)",
            "simulador_ruido": "SIMULACIÓN con ruido (ordenador clásico)",
            "ibm": f"ORDENADOR CUÁNTICO REAL: {backend.name if backend else '?'}"}[CFG.MODO]
    info["tipo_ejecucion"] = tipo
    CONFIG.guardar_utilizadas(carpeta, fecha, SCRIPT, info)

    print(f"PRIMER CIRCUITO CUÁNTICO: {'ESTADO DE BELL' if CFG.CIRCUITO == 'bell' else f'ESTADO GHZ DE {n} QUBITS'}")
    print(f"Fecha y hora: {fecha:%Y-%m-%d %H:%M:%S}")
    print(f"Carpeta de resultados: {relativa(carpeta)}")
    print(f"Parámetros leídos de: {relativa(CONFIG.archivo_leido)}"
          + ("  (--config: sustituye a practicas/ibm/hello_world/parametros.txt)" if CONFIG.archivo_leido != CONFIG.archivo else ""))
    print(f"Tipo de ejecución: {tipo}")

    seccion("1. CIRCUITO")
    print(f"Qubits: {n}")
    if n <= 12:
        print(circuito.draw(output="text"))
    else:
        print(f"(Circuito de {n} qubits: H en q0 y {n - 1} puertas CX en cadena; esquema en circuito.png)")
    figura_circuito(circuito, CFG.CIRCUITO, carpeta / "circuito.png")
    ideales = valores_ideales(circuito, ops, CFG.CIRCUITO)
    if CFG.CIRCUITO == "bell":
        print("Estado ideal: (|00> + |11>) / √2  ->  probabilidades ideales 00: 50 %, 11: 50 %")
    else:
        print(f"Estado ideal: (|0...0> + |1...1>) / √2 con {n} qubits")

    seccion("2. EJECUCIÓN")
    if CFG.MODO == "simulador":
        if n > CFG.LIMITE_QUBITS_SIMULADOR:
            raise SystemExit(f"{n} qubits superan LIMITE_QUBITS_SIMULADOR = {CFG.LIMITE_QUBITS_SIMULADOR}. "
                             "Usa menos qubits o MODO = ibm.")
        t0 = time.perf_counter()
        medidos, cuentas = ejecutar_simulador(circuito, ops)
        print("Motor: Statevector (valores exactos) y StatevectorSampler de Qiskit (mediciones)")
        print(f"Tiempo: {time.perf_counter() - t0:.2f} s")
        titulo = "Simulador ideal"
    else:
        if CFG.MODO == "simulador_ruido" and n > 12:
            print("Aviso: la simulación con ruido de muchos qubits puede tardar mucho.")
        medidos, cuentas = ejecutar_backend(backend, carpeta, circuito, ops, info)
        titulo = backend.name if CFG.MODO == "ibm" else f"Ruido {backend.name}"

    seccion("3. RESULTADOS")
    print(f"{'Observable':<12}{'Ideal':>10}{'Obtenido':>12}{'Diferencia':>12}")
    for etiqueta, ideal, medido in zip(etiquetas, ideales, medidos):
        print(f"{etiqueta:<12}{ideal:>+10.4f}{medido:>+12.4f}{medido - ideal:>+12.4f}")
    if cuentas:
        total = sum(cuentas.values())
        print()
        print(f"Cadenas medidas más frecuentes ({total} shots; qubit 0 a la derecha):")
        for cadena, veces in sorted(cuentas.items(), key=lambda kv: -kv[1])[:8]:
            print(f"  {cadena}  {veces:6d}  {100 * veces / total:6.2f} %")
        buenas = cuentas.get("0" * n, 0) + cuentas.get("1" * n, 0)
        print(f"Cadenas esperadas (todo 0 o todo 1): {100 * buenas / total:.2f} % (ideal: 100 %)")
        info["fidelidad_cadenas"] = f"{100 * buenas / total:.2f} %"

    seccion("4. CONCLUSIÓN")
    if CFG.CIRCUITO == "bell":
        zz, xx = medidos[LABELS.index("ZZ")], medidos[LABELS.index("XX")]
        locales = np.abs(medidos[:4]).max()
        print(f"ZZ = {zz:+.3f} y XX = {xx:+.3f} (ideal +1); |IZ|, |IX|, |ZI|, |XI| <= {locales:.3f} (ideal 0)")
        entrelazado = zz + xx > 1.0
        conclusion = (f"ZZ = {zz:+.3f}, XX = {xx:+.3f}: " +
                      ("comportamiento de estado entrelazado observado (ZZ + XX > 1)." if entrelazado
                       else "las correlaciones son demasiado bajas para mostrar entrelazamiento."))
        print("Resultado: " + conclusion.split(": ", 1)[1])
        info["ZZ"], info["XX"] = round(float(zz), 4), round(float(xx), 4)
    else:
        conclusion = (f"correlación Z0·Zi media {medidos.mean():+.3f} (ideal +1); mínima {medidos.min():+.3f} "
                      f"en {etiquetas[int(np.argmin(medidos))]}.")
        print(conclusion[0].upper() + conclusion[1:])
        info["correlacion_media"] = round(float(medidos.mean()), 4)
    info["tiempo_total_s"] = round(time.perf_counter() - t_inicio, 1)
    print(f"Tiempo total: {info['tiempo_total_s']} s")

    nombre = "Estado de Bell" if CFG.CIRCUITO == "bell" else f"Estado GHZ de {n} qubits"
    donde = {"simulador": "simulador ideal", "simulador_ruido": f"simulación con ruido {titulo.split()[-1]}",
             "ibm": f"ordenador cuántico real {titulo}"}[CFG.MODO]
    subtitulo = f"{n} qubits · {donde} · tiempo de ejecución del script: {info['tiempo_total_s']} s"
    if info.get("tiempo_cuantico_s") is not None:
        subtitulo += f" · tiempo cuántico facturado: {info['tiempo_cuantico_s']} s"
    figura_resultados(etiquetas, ideales, medidos, cuentas, titulo, carpeta / "resultados.png",
                      f"{nombre}: resultados", subtitulo)
    CONFIG.guardar_utilizadas(carpeta, fecha, SCRIPT, info)
    escribir_resumen(carpeta, fecha, n, etiquetas, ideales, medidos, cuentas, donde, conclusion, info)
    print()
    print("Archivos generados en la carpeta de resultados:")
    for archivo in sorted(carpeta.iterdir()):
        print(f"  {archivo.name}")


def leer_argumentos():
    parser = argparse.ArgumentParser(
        description="Circuito de Bell o GHZ. La configuración se lee de practicas/ibm/hello_world/parametros.txt.")
    parser.add_argument("--config", help="archivo de parámetros alternativo (p. ej. variables_utilizadas.txt)")
    parser.add_argument("--ibm", action="store_true", help="ejecutar en un ordenador cuántico real de IBM")
    parser.add_argument("--modo", choices=["simulador", "simulador_ruido", "ibm"])
    parser.add_argument("--circuito", choices=["bell", "ghz"], help="CIRCUITO")
    parser.add_argument("--qubits", type=int, help="NUM_QUBITS (solo ghz)")
    parser.add_argument("--shots", type=int, help="SHOTS")
    parser.add_argument("--backend", help="NOMBRE_BACKEND")
    parser.add_argument("--set", action="append", metavar="VARIABLE=valor",
                        help="cambiar cualquier variable; se puede repetir")
    parser.add_argument("--sin-graficos", action="store_true", help="no abrir ventanas de gráficos")
    return parser.parse_args()


def main() -> None:
    args = leer_argumentos()
    cambios = {"MODO": "ibm" if args.ibm else args.modo, "CIRCUITO": args.circuito, "NUM_QUBITS": args.qubits,
               "SHOTS": args.shots, "NOMBRE_BACKEND": args.backend,
               "MOSTRAR_GRAFICOS": False if args.sin_graficos else None}
    CONFIG.cargar(args.config, cambios, args.set)
    import matplotlib

    if not CFG.MOSTRAR_GRAFICOS:
        matplotlib.use("Agg")  # solo guardar archivos, sin ventanas
    n = 2 if CFG.CIRCUITO == "bell" else CFG.NUM_QUBITS
    nombre = "bell" if CFG.CIRCUITO == "bell" else f"ghz{n}"
    # Con MODO ibm se elige el equipo antes de crear la carpeta, para incluir su nombre.
    backend = obtener_backend(n) if CFG.MODO != "simulador" else None
    if CFG.MODO == "ibm":
        sufijo = f"{backend.name}_{nombre}"
    elif backend is not None:
        sufijo = f"ruido_{backend.name}_{nombre}"
    else:
        sufijo = f"simulador_{nombre}"
    fecha = datetime.now()
    carpeta = crear_carpeta_ejecucion(carpeta_tipo(CARPETA / CFG.CARPETA_EJECUCIONES, CFG.MODO), sufijo, fecha)
    ejecutar_registrando(lambda: ejecutar(carpeta, fecha, backend), carpeta)
    if CFG.MOSTRAR_GRAFICOS:
        import matplotlib.pyplot as plt

        plt.show()


if __name__ == "__main__":
    # Solo se inicia automáticamente cuando ejecutamos este archivo.
    main()
