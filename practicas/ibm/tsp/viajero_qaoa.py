"""Problema del viajero (TSP) resuelto con QAOA en Qiskit e IBM Quantum.

Un viajero sale de la ciudad A, debe visitar todas las demás ciudades una sola
vez y (opcionalmente) volver a A recorriendo el mínimo número de kilómetros.

La configuración NO está en este archivo: se lee de `parametros.txt`, en la
misma carpeta, con líneas del tipo

    NUM_CIUDADES = 4          # mín 3 | máx 8 | normal 4 | explicación...

Cada ejecución crea una subcarpeta `ejecuciones/AAAA-MM-DD_HH-MM-SS_.../` con:
    variables_utilizadas.txt   valores usados (reutilizable con --config)
    problema.png               esquema del problema con todas las distancias
    salida.txt                 salida completa en texto plano
    mejores_rutas.png          mejor ruta medida y las siguientes, con sus km
    probabilidades.png         probabilidad medida de cada ruta

Ejemplos (ver instrucciones.txt):
    python practicas/ibm/tsp/viajero_qaoa.py                       # simulador con parametros.txt
    python practicas/ibm/tsp/viajero_qaoa.py --ciudades 5          # cambia una variable
    python practicas/ibm/tsp/viajero_qaoa.py --ibm                 # ordenador cuántico real de IBM
    python practicas/ibm/tsp/viajero_qaoa.py --set SHOTS=20000 --set CAPAS_QAOA=1

La ejecución en IBM consume tiempo de QPU de tu plan y puede esperar en cola.
Las credenciales se leen de .env (IBM_QUANTUM_API_KEY e IBM_QUANTUM_CRN).
Manual completo: docs/manual_viajero_qaoa.md
"""

import argparse
import itertools
import math
import sys
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit import ParameterVector
from qiskit.circuit.library import XXPlusYYGate
from qiskit.quantum_info import SparsePauliOp

CARPETA = Path(__file__).resolve().parent
sys.path.insert(0, str(CARPETA.parent))  # para importar el módulo común del proyecto
from comun.ejecucion import (  # noqa: E402
    Configuracion, Parametro, confirmar, conectar_ibm, crear_carpeta_ejecucion, ejecutar_registrando,
    carpeta_tipo, describir_equipo, elegir_backend, guardar_equipo, imprimir_equipo, relativa, seccion,
    tiempos_trabajo, Progreso, duracion, esperar_resultado, seccion_equipo_md, trabajos_pendientes,
    fidelidad_estimada)

SCRIPT = "practicas/ibm/tsp/viajero_qaoa.py"


# =============================================================================
# 0. Parámetros: definición, lectura de parametros.txt y validación
# =============================================================================
PARAMETROS = [
    # --- Problema -------------------------------------------------------------
    Parametro("NUM_CIUDADES", 4, 3, 8, ayuda="ciudades incluida la salida A. Fórmula: qubits = (N-1)^2 "
              "(una por pareja ciudad-posición; A queda fija). 3 -> 4 qubits, 4 -> 9, 5 -> 16, 6 -> 25, "
              "7 -> 36, 8 -> 49. Simulación: 4-6 en segundos, 7 ~20 s, 8 ~8 min. Nivel 1 = 4, nivel 2 = 5, "
              "nivel 3 = 6 (reto QPU)", seccion="PROBLEMA",
              equivalencia=lambda n: f"{(int(n) - 1) ** 2} qubits"),
    Parametro("SEMILLA", 7, 0, 99999, ayuda="cambia el mapa aleatorio de forma reproducible"),
    Parametro("VOLVER_AL_ORIGEN", True, ayuda="True: ciclo que termina en A; False: camino abierto"),
    Parametro("CIUDADES_REALES", False, ayuda="True: Donostia (A), Bilbao, Vitoria-Gasteiz, Pamplona, "
              "Baiona, Eibar, Tolosa, Zarautz en línea recta"),
    # --- Ejecución -----------------------------------------------------------
    Parametro("MODO", "simulador", opciones=("simulador", "simulador_ruido", "ibm"),
              ayuda="simulador = ideal local; simulador_ruido = ruido de un Heron (pip install qiskit-aer, "
              "solo 4 ciudades); ibm = QPU real, consume cuota (equivale a --ibm)", seccion="EJECUCIÓN"),
    Parametro("NOMBRE_BACKEND", None, ayuda="None = el equipo menos ocupado de tu instancia. Donostia: "
              "comprueba el nombre en quantum.cloud.ibm.com/computers (p. ej. ibm_basquecountry)"),
    Parametro("BACKEND_FALSO", "FakeFez", opciones=("FakeFez", "FakeMarrakesh", "FakeKingston",
                                                   "FakeAachen", "FakeTorino"),
              ayuda="equipo simulado para simulador_ruido (FakeFez = Heron r2 de 156 qubits)"),
    Parametro("SHOTS", 4000, 100, 100000, ayuda="mediciones del circuito final. En QPU real cada shot cuesta "
              "~0,3 ms de tiempo cuántico + unos segundos fijos por trabajo: 4000 ≈ 5 s, 10000 ≈ 5-10 s, "
              "20000 ≈ 10-20 s. Para ahorrar cuota usa --shots 10000 o menos"),
    Parametro("NIVEL_TRANSPILACION", 3, 0, 3, ayuda="optimización del transpilador; 3 = menos puertas"),
    Parametro("CONFIRMAR_ENVIO", True, ayuda="pedir confirmación antes de enviar trabajos a IBM"),
    Parametro("USAR_SESION", False, ayuda="Session de Runtime para optimizar_qpu (no disponible en el plan Open)"),
    # --- Algoritmo -------------------------------------------------------------
    Parametro("MEZCLADOR", "xy", opciones=("xy", "x"),
              ayuda="xy = estado W + mezclador XY (recomendado); x = QAOA de libro (solo hasta 5 ciudades)",
              seccion="ALGORITMO QAOA"),
    Parametro("CAPAS_QAOA", 2, 1, 5, ayuda="capas p; más capas = mejor ideal pero más ruido. "
              "En QPU real usa 1 con 5 o más ciudades"),
    Parametro("ESTRATEGIA_PARAMETROS", "auto",
              opciones=("auto", "optimizar_simulador", "rampa", "optimizar_qpu"),
              ayuda="auto = optimizar en simulador si cabe; rampa = sin optimizar; "
              "optimizar_qpu = bucle en la QPU real (muchos trabajos, muy costoso)"),
    Parametro("CVAR_ALPHA", 0.5, 0.05, 1.0, ayuda="fracción de mejores mediciones que se optimiza; "
              "1.0 = valor esperado clásico; menor de 0.3 tiende a estancarse"),
    Parametro("FACTOR_PENALIZACION", 2.0, 1.1, 5.0, ayuda="castigo por romper las reglas, relativo a la "
              "distancia máxima; debe ser > 1"),
    Parametro("DELTA_GAMMA", 1.5, 0.5, 3.0, ayuda="amplitud de gamma en la rampa lineal"),
    Parametro("DELTA_BETA", 0.6, 0.1, 1.2, ayuda="amplitud de beta en la rampa lineal"),
    # --- Optimizador -------------------------------------------------------------
    Parametro("MAX_ITERACIONES", 300, 50, 2000, ayuda="iteraciones de COBYLA por arranque (simulador)",
              seccion="OPTIMIZADOR CLÁSICO"),
    Parametro("REINICIOS_OPTIMIZADOR", 4, 0, 20, ayuda="arranques aleatorios extra además de la rampa"),
    Parametro("MAX_ITERACIONES_QPU", 20, 5, 100, ayuda="trabajos en la QPU con optimizar_qpu"),
    # --- Simulación y resultados ---------------------------------------------------
    Parametro("LIMITE_QUBITS_SIMULADOR", 20, 9, 24, ayuda="máximo de qubits del simulador exacto con "
              "mezclador x (memoria 2^n)", seccion="SIMULACIÓN Y RESULTADOS"),
    Parametro("LIMITE_QUBITS_QISKIT", 16, 9, 20, ayuda="por encima se muestrea con el simulador NumPy "
              "en lugar del StatevectorSampler de Qiskit"),
    Parametro("NUM_RUTAS_GRAFICO", 6, 1, 9, ayuda="rutas distintas en mejores_rutas.png (la mejor + siguientes)"),
    Parametro("MOSTRAR_GRAFICOS", False, ayuda="True: además de guardar los PNG, abre ventanas"),
    Parametro("CARPETA_EJECUCIONES", "ejecuciones", ayuda="subcarpeta (dentro de practicas/ibm/tsp/) para los resultados"),
]
CABECERA_PARAMETROS = [
    "PARÁMETROS DEL EJERCICIO: PROBLEMA DEL VIAJERO CON QAOA",
    "",
    "Formato: VARIABLE = valor   # mín | máx | normal (valor por defecto) | explicación",
    "Cambia solo el valor; lo que va detrás de # es un comentario.",
    "Los argumentos de la línea de comandos (--ciudades, --ibm, --set ...) tienen prioridad.",
    "ATENCIÓN: --config ARCHIVO lee ese archivo EN LUGAR de este (este se ignora por completo).",
    "",
    "Niveles recomendados (A es la salida; qubits = (N-1)^2):",
    "  Nivel 1  NUM_CIUDADES = 4 ->  9 qubits,   6 órdenes. Funciona bien incluso en QPU real.",
    "  Nivel 2  NUM_CIUDADES = 5 -> 16 qubits,  24 órdenes. En QPU usa CAPAS_QAOA = 1.",
    "  Nivel 3  NUM_CIUDADES = 6 -> 25 qubits, 120 órdenes. Reto para un QPU real como el",
    "           IBM Quantum System Two de Donostia: CAPAS_QAOA = 1, SHOTS = 20000.",
]


CONFIG = Configuracion(PARAMETROS, CARPETA / "parametros.txt", CABECERA_PARAMETROS)
CFG = CONFIG.valores  # valores activos: por defecto hasta que main() lea parametros.txt


# =============================================================================
# 1. Datos del problema
# =============================================================================
CIUDADES_EUSKADI = [
    ("Donostia", 43.3183, -1.9812),
    ("Bilbao", 43.2630, -2.9350),
    ("Vitoria-Gasteiz", 42.8467, -2.6716),
    ("Pamplona", 42.8125, -1.6458),
    ("Baiona", 43.4929, -1.4748),
    ("Eibar", 43.1843, -2.4713),
    ("Tolosa", 43.1350, -2.0786),
    ("Zarautz", 43.2844, -2.1700),
]


@dataclass
class Problema:
    """Ciudades, distancias y tamaño de la codificación cuántica."""

    nombres: list[str]
    coordenadas: np.ndarray  # (N, 2) en km, para dibujar
    distancias: np.ndarray  # (N, N) en km
    volver: bool

    @property
    def n_ciudades(self) -> int:
        return len(self.nombres)

    @property
    def m(self) -> int:
        """Ciudades libres (todas menos A) = posiciones del recorrido."""
        return self.n_ciudades - 1

    @property
    def n_qubits(self) -> int:
        return self.m * self.m

    def letra(self, ciudad: int) -> str:
        return self.nombres[ciudad].split("·")[0]


def crear_problema(n: int, semilla: int = 7, reales: bool = False, volver: bool = True) -> Problema:
    """Generar ciudades (aleatorias o reales) y su matriz de distancias en km."""
    if n < 3:
        raise ValueError("Se necesitan al menos 3 ciudades.")
    if reales:
        if n > len(CIUDADES_EUSKADI):
            raise ValueError(f"Solo hay {len(CIUDADES_EUSKADI)} ciudades reales definidas.")
        datos = CIUDADES_EUSKADI[:n]
        lat0 = math.radians(datos[0][1])
        # Proyección equirectangular: suficiente para distancias regionales.
        coords = np.array([[111.32 * lon * math.cos(lat0), 110.57 * lat] for _, lat, lon in datos])
        coords -= coords.min(axis=0)
        nombres = [f"{chr(ord('A') + i)}·{d[0]}" for i, d in enumerate(datos)]
    else:
        rng = np.random.default_rng(semilla)
        puntos: list[np.ndarray] = []
        while len(puntos) < n:  # separación mínima para que no se solapen
            p = rng.uniform(0, 100, size=2)
            if all(np.linalg.norm(p - q) > 18 for q in puntos):
                puntos.append(p)
        coords = np.array(puntos)
        nombres = [chr(ord("A") + i) for i in range(n)]
    diferencia = coords[:, None, :] - coords[None, :, :]
    distancias = np.rint(np.linalg.norm(diferencia, axis=-1))
    return Problema(nombres, coords, distancias, volver)


def longitud_ruta(problema: Problema, ruta: list[int]) -> float:
    """Kilómetros de una ruta que empieza en A (índice 0)."""
    km = sum(problema.distancias[a, b] for a, b in zip(ruta, ruta[1:]))
    if problema.volver:
        km += problema.distancias[ruta[-1], ruta[0]]
    return float(km)


def tramos_ruta(problema: Problema, ruta: list[int]) -> list[tuple[int, int]]:
    return list(zip(ruta, ruta[1:])) + ([(ruta[-1], ruta[0])] if problema.volver else [])


def texto_ruta(problema: Problema, ruta: list[int], sep: str = " -> ") -> str:
    etiquetas = [problema.letra(c) for c in ruta]
    if problema.volver:
        etiquetas.append(etiquetas[0])
    return sep.join(etiquetas)


def texto_tramos(problema: Problema, ruta: list[int]) -> str:
    """Desglose de km por tramo: 33 + 30 + 97 + 69."""
    return " + ".join(f"{problema.distancias[a, b]:.0f}" for a, b in tramos_ruta(problema, ruta))


def fuerza_bruta(problema: Problema) -> list[tuple[float, list[int]]]:
    """Todas las rutas desde A ordenadas por km: (N-1)! permutaciones."""
    rutas = []
    for orden in itertools.permutations(range(1, problema.n_ciudades)):
        ruta = [0, *orden]
        rutas.append((longitud_ruta(problema, ruta), ruta))
    rutas.sort(key=lambda r: r[0])
    return rutas


# =============================================================================
# 2. Formulación QUBO -> Ising
# =============================================================================
def indice_qubit(problema: Problema, ciudad: int, posicion: int) -> int:
    """Variable x[ciudad, posición], ciudad 1..N-1 y posición 0..m-1."""
    return (ciudad - 1) * problema.m + posicion


@dataclass
class Qubo:
    """E(x) = constante + Σ lineal_k·x_k + Σ_{k<l} cuadratico_kl·x_k·x_l."""

    constante: float
    lineal: np.ndarray
    cuadratico: dict[tuple[int, int], float]

    def energias(self, X: np.ndarray) -> np.ndarray:
        """Energía de muchas asignaciones a la vez (una por fila de X)."""
        e = self.constante + X @ self.lineal
        for (k, l), v in self.cuadratico.items():
            e = e + v * X[:, k] * X[:, l]
        return e


def construir_qubo(problema: Problema, factor_penalizacion: float, penalizar_posiciones: bool = True) -> Qubo:
    """Distancias normalizadas (máx. = 1) + penalizaciones por romper las reglas.

    Con el mezclador XY la regla «una ciudad por posición» se cumple por
    construcción, así que su penalización puede omitirse.
    """
    m, n = problema.m, problema.n_qubits
    d = problema.distancias / problema.distancias.max()
    P = factor_penalizacion
    constante = 0.0
    lineal = np.zeros(n)
    cuad: dict[tuple[int, int], float] = {}

    def sumar(k: int, l: int, v: float) -> None:
        clave = (min(k, l), max(k, l))
        cuad[clave] = cuad.get(clave, 0.0) + v

    # Tramo A -> primera ciudad y (si se vuelve) última ciudad -> A.
    for c in range(1, m + 1):
        lineal[indice_qubit(problema, c, 0)] += d[0, c]
        if problema.volver:
            lineal[indice_qubit(problema, c, m - 1)] += d[c, 0]
    # Tramos entre ciudades consecutivas: d(i,j)·x[i,t]·x[j,t+1].
    for t in range(m - 1):
        for i in range(1, m + 1):
            for j in range(1, m + 1):
                if i != j:
                    sumar(indice_qubit(problema, i, t), indice_qubit(problema, j, t + 1), d[i, j])

    # P·(1 - Σ x)² = P·(1 - Σ x_k + 2·Σ_{k<l} x_k·x_l), usando x² = x.
    def restriccion(indices: list[int]) -> None:
        nonlocal constante
        constante += P
        for k in indices:
            lineal[k] -= P
        for k, l in itertools.combinations(indices, 2):
            sumar(k, l, 2 * P)

    for c in range(1, m + 1):  # cada ciudad se visita exactamente una vez
        restriccion([indice_qubit(problema, c, t) for t in range(m)])
    if penalizar_posiciones:
        for t in range(m):  # en cada posición hay exactamente una ciudad
            restriccion([indice_qubit(problema, c, t) for c in range(1, m + 1)])
    return Qubo(constante, lineal, cuad)


@dataclass
class Ising:
    """H = constante + Σ h_k·Z_k + Σ J_kl·Z_k·Z_l, dividido por `escala`."""

    constante: float
    h: np.ndarray
    J: dict[tuple[int, int], float]
    escala: float


def qubo_a_ising(qubo: Qubo) -> Ising:
    """Sustituir x = (1 - z)/2, donde z = ±1 es el valor propio de Z."""
    h = -qubo.lineal / 2
    constante = qubo.constante + qubo.lineal.sum() / 2
    J = {}
    for (k, l), v in qubo.cuadratico.items():
        constante += v / 4
        h[k] -= v / 4
        h[l] -= v / 4
        J[(k, l)] = v / 4
    escala = max(np.abs(h).max(), max(abs(v) for v in J.values()))
    return Ising(constante / escala, h / escala, {k: v / escala for k, v in J.items()}, escala)


def hamiltoniano(ising: Ising, n: int) -> SparsePauliOp:
    """Hamiltoniano de coste como suma de operadores de Pauli (sin la constante)."""
    terminos = [("Z", [k], c) for k, c in enumerate(ising.h) if abs(c) > 1e-12]
    terminos += [("ZZ", [k, l], c) for (k, l), c in ising.J.items()]
    return SparsePauliOp.from_sparse_list(terminos, num_qubits=n)


# =============================================================================
# 3. Circuito QAOA
# =============================================================================
def pares_anillo(m: int) -> list[tuple[int, int]]:
    """Pares vecinos de un anillo de m elementos, primero pares y luego impares."""
    if m == 2:
        return [(0, 1)]
    anillo = [(i, (i + 1) % m) for i in range(m)]
    return anillo[0::2] + anillo[1::2]


def preparar_estado_w(qc: QuantumCircuit, qubits: list[int]) -> None:
    """Estado W: (|10..0> + |01..0> + ... + |00..1>)/√m, un único 1 repartido."""
    m = len(qubits)
    qc.x(qubits[0])
    for i in range(m - 1):
        # Deja 1/(m-i) de la probabilidad en el qubit i y pasa el resto al siguiente.
        theta = 2 * math.acos(math.sqrt(1 / (m - i)))
        qc.cry(theta, qubits[i], qubits[i + 1])
        qc.cx(qubits[i + 1], qubits[i])


def circuito_qaoa(problema: Problema, ising: Ising, capas: int, mezclador: str = "xy",
                  medir: bool = True) -> QuantumCircuit:
    """Estado inicial + p capas de [exp(-iγH) · mezclador(β)]."""
    n, m = problema.n_qubits, problema.m
    gammas = ParameterVector("γ", capas)
    betas = ParameterVector("β", capas)
    columnas = [[indice_qubit(problema, c, t) for c in range(1, m + 1)] for t in range(m)]
    qc = QuantumCircuit(n, name=f"QAOA-TSP-{mezclador}")
    if mezclador == "x":
        qc.h(range(n))  # |+>^n: todas las cadenas de bits con igual probabilidad
    else:
        for col in columnas:  # cada posición: superposición de las m ciudades
            preparar_estado_w(qc, col)
    for capa in range(capas):
        qc.barrier()
        # Coste: RZZ(θ)=exp(-iθ·ZZ/2) y RZ(θ)=exp(-iθ·Z/2), con θ = 2γ·coeficiente.
        for (k, l), c in ising.J.items():
            qc.rzz(2 * gammas[capa] * c, k, l)
        for k, c in enumerate(ising.h):
            if abs(c) > 1e-12:
                qc.rz(2 * gammas[capa] * c, k)
        # Mezcla.
        if mezclador == "x":
            qc.rx(2 * betas[capa], range(n))
        else:  # XY: intercambia ciudades dentro de cada posición
            for col in columnas:
                for i, j in pares_anillo(m):
                    qc.append(XXPlusYYGate(2 * betas[capa]), [col[i], col[j]])
    if medir:
        qc.measure_all()
    return qc


def valores_parametros(qc: QuantumCircuit, gammas, betas) -> list[float]:
    """Valores en el mismo orden que `qc.parameters` (Qiskit los ordena por nombre)."""
    por_nombre = {f"γ[{i}]": g for i, g in enumerate(gammas)}
    por_nombre |= {f"β[{i}]": b for i, b in enumerate(betas)}
    return [float(por_nombre[p.name]) for p in qc.parameters]


# =============================================================================
# 4. Simulador exacto rápido (NumPy), equivalente al circuito ideal
# =============================================================================
class SimuladorExacto:
    """Vector de estado de QAOA sin ruido, mucho más rápido que un simulador genérico.

    * Mezclador X: trabaja con los 2^n estados de la base.
    * Mezclador XY: el circuito nunca sale del subespacio «una ciudad por
      posición», así que basta con m^m estados (3125 con 6 ciudades frente a
      33 millones).
    """

    def __init__(self, problema: Problema, ising: Ising, mezclador: str):
        self.problema, self.mezclador = problema, mezclador
        m, n = problema.m, problema.n_qubits
        if mezclador == "x":
            indices = np.arange(2**n, dtype=np.int64)
            self.indices = indices
            energia = np.full(2**n, ising.constante)
            for k, c in enumerate(ising.h):
                energia += c * (1.0 - 2.0 * ((indices >> k) & 1))
            for (k, l), c in ising.J.items():
                energia += c * (1.0 - 2.0 * ((indices >> k) & 1)) * (1.0 - 2.0 * ((indices >> l) & 1))
            self.forma = (2**n,)
        else:
            # Asignaciones a[t] = ciudad en la posición t (con posibles repeticiones).
            asignaciones = np.array(list(itertools.product(range(1, m + 1), repeat=m)))
            bits = np.zeros((len(asignaciones), n), dtype=np.int8)
            for t in range(m):
                bits[np.arange(len(asignaciones)), (asignaciones[:, t] - 1) * m + t] = 1
            z = 1.0 - 2.0 * bits
            energia = np.full(len(bits), ising.constante)
            energia += z @ ising.h
            for (k, l), c in ising.J.items():
                energia += c * z[:, k] * z[:, l]
            self.indices = bits.astype(np.int64) @ (1 << np.arange(n, dtype=np.int64))
            self.forma = (m,) * m
        self.energias = energia
        self.orden = np.argsort(energia)

    def probabilidades(self, gammas, betas) -> np.ndarray:
        psi = np.full(self.forma, 1 / math.sqrt(len(self.energias)), dtype=complex)
        fase = self.energias.reshape(self.forma)
        n, m = self.problema.n_qubits, self.problema.m
        for g, b in zip(gammas, betas):
            psi *= np.exp(-1j * g * fase)  # operador de coste: diagonal
            c, s = math.cos(b), -1j * math.sin(b)
            if self.mezclador == "x":
                for k in range(n):  # RX(2β) en el qubit k
                    v = psi.reshape(-1, 2, 2**k)
                    a0, a1 = v[:, 0, :].copy(), v[:, 1, :].copy()
                    v[:, 0, :] = c * a0 + s * a1
                    v[:, 1, :] = s * a0 + c * a1
            else:
                for t in range(m):  # XY entre las ciudades i y j de la posición t
                    eje = np.moveaxis(psi, t, 0)
                    for i, j in pares_anillo(m):
                        a0, a1 = eje[i].copy(), eje[j].copy()
                        eje[i] = c * a0 + s * a1
                        eje[j] = s * a0 + c * a1
        return (np.abs(psi) ** 2).reshape(-1)

    def cvar(self, gammas, betas, alpha: float) -> float:
        probs = self.probabilidades(gammas, betas)
        return cvar(self.energias[self.orden], probs[self.orden], alpha)

    def muestrear(self, gammas, betas, shots: int, semilla: int) -> dict[str, int]:
        """Simular `shots` mediciones: cadenas de bits como las de Qiskit."""
        probs = self.probabilidades(gammas, betas)
        rng = np.random.default_rng(semilla)
        elegidos, veces = np.unique(rng.choice(len(probs), size=shots, p=probs / probs.sum()),
                                    return_counts=True)
        n = self.problema.n_qubits
        return {format(int(self.indices[e]), f"0{n}b"): int(v) for e, v in zip(elegidos, veces)}

    def distribucion(self, gammas, betas) -> dict[str, float]:
        """Probabilidades exactas como diccionario {cadena de bits: probabilidad}."""
        probs = self.probabilidades(gammas, betas)
        n = self.problema.n_qubits
        return {format(int(i), f"0{n}b"): float(p) for i, p in zip(self.indices, probs) if p > 1e-12}


def cvar(energias_ordenadas: np.ndarray, pesos_ordenados: np.ndarray, alpha: float) -> float:
    """Media de la fracción alpha de menor energía (CVaR). alpha = 1 -> media."""
    acumulado = np.cumsum(pesos_ordenados)
    corte = alpha * acumulado[-1]
    pesos = np.clip(corte - (acumulado - pesos_ordenados), 0, pesos_ordenados)
    return float(pesos @ energias_ordenadas / corte)


def parametros_rampa(capas: int, delta_gamma: float | None = None, delta_beta: float | None = None):
    """γ crece y β decrece linealmente, como un recocido cuántico discretizado.

    β es negativo porque el estado inicial es el de MÁXIMA energía de ΣX.
    """
    delta_gamma = CFG.DELTA_GAMMA if delta_gamma is None else delta_gamma
    delta_beta = CFG.DELTA_BETA if delta_beta is None else delta_beta
    f = (np.arange(capas) + 0.5) / capas
    return delta_gamma * f, -delta_beta * (1 - f)


def optimizar_en_simulador(sim: SimuladorExacto, capas: int, alpha=None, max_iter=None,
                           reinicios=None, semilla: int = 0):
    """Buscar (γ, β) que minimizan el CVaR de la energía con el simulador exacto."""
    from scipy.optimize import minimize

    alpha = CFG.CVAR_ALPHA if alpha is None else alpha
    max_iter = CFG.MAX_ITERACIONES if max_iter is None else max_iter
    reinicios = CFG.REINICIOS_OPTIMIZADOR if reinicios is None else reinicios
    historial: list[float] = []
    rng = np.random.default_rng(semilla)
    inicios = [np.concatenate(parametros_rampa(capas))]
    inicios += [rng.uniform(-1, 1, 2 * capas) for _ in range(reinicios)]

    # Estimación previa: tiempo de unas evaluaciones x evaluaciones máximas.
    t0 = time.perf_counter()
    for _ in range(3):
        sim.cvar(inicios[0][:capas], inicios[0][capas:], alpha)
    t_eval = (time.perf_counter() - t0) / 3
    maximo = len(inicios) * max_iter
    print(f"Estimación: {t_eval * 1000:.1f} ms por evaluación × hasta {maximo} evaluaciones "
          f"({len(inicios)} arranques × {max_iter}) -> como máximo ≈ {duracion(t_eval * maximo)}", flush=True)

    progreso = Progreso()
    inicio = time.perf_counter()
    estado = {"arranque": 0, "evals_arranques_previos": []}

    def objetivo(theta):
        valor = sim.cvar(theta[:capas], theta[capas:], alpha)
        historial.append(valor)
        transcurrido = time.perf_counter() - inicio
        k = estado["arranque"]
        previos = estado["evals_arranques_previos"]
        # Evaluaciones esperadas por arranque: media de los ya terminados (o el máximo al principio).
        por_arranque = sum(previos) / len(previos) if previos else max_iter
        hechas_en_este = len(historial) - sum(previos)
        restantes = max(por_arranque - hechas_en_este, 0) + por_arranque * (len(inicios) - k - 1)
        quedan = transcurrido / len(historial) * restantes
        progreso.mostrar(f"  Optimizando: arranque {k + 1}/{len(inicios)} · evaluación {len(historial)} · "
                         f"{duracion(transcurrido)} transcurridos · quedan ≈ {duracion(quedan)}")
        return valor

    mejor = None
    try:
        for k, theta0 in enumerate(inicios):
            estado["arranque"] = k
            antes = len(historial)
            res = minimize(objetivo, theta0, method="COBYLA", options={"maxiter": max_iter, "rhobeg": 0.3})
            estado["evals_arranques_previos"].append(len(historial) - antes)
            if mejor is None or res.fun < mejor.fun:
                mejor = res
    finally:
        progreso.terminar()
    return mejor.x[:capas], mejor.x[capas:], float(mejor.fun), historial


# =============================================================================
# 5. Interpretación de las mediciones
# =============================================================================
def decodificar(problema: Problema, bits: str) -> list[int] | None:
    """Cadena medida (qubit 0 a la derecha) -> ruta, o None si rompe las reglas."""
    m = problema.m
    x = np.array([int(b) for b in reversed(bits)]).reshape(m, m)  # x[ciudad-1, posición]
    if not (x.sum(axis=0) == 1).all() or not (x.sum(axis=1) == 1).all():
        return None
    return [0, *(int(np.argmax(x[:, t])) + 1 for t in range(m))]


def agrupar_recorridos(problema: Problema, resumen) -> list[tuple[float, list[int], float]]:
    """Unir cada ciclo con su sentido contrario (mismo recorrido) y ordenar por km."""
    grupos: dict[tuple, list] = {}
    for km, ruta, p in resumen:
        orden = tuple(ruta[1:])
        clave = min(orden, orden[::-1]) if problema.volver else orden
        if clave not in grupos:
            grupos[clave] = [km, ruta, 0.0, 0.0]
        g = grupos[clave]
        g[2] += p
        if p > g[3]:  # se muestra el sentido medido más a menudo
            g[1], g[3] = ruta, p
    return sorted(((km, ruta, p) for km, ruta, p, _ in grupos.values()), key=lambda t: (t[0], -t[2]))


def analizar_conteos(problema: Problema, conteos: dict, rutas_exactas) -> dict:
    """Agrupar mediciones (o probabilidades) por ruta y calcular métricas."""
    total = sum(conteos.values())
    km_optimo = rutas_exactas[0][0]
    por_ruta: dict[tuple, float] = {}
    validas = 0.0
    for bits, veces in conteos.items():
        ruta = decodificar(problema, bits)
        if ruta is not None:
            validas += veces
            por_ruta[tuple(ruta)] = por_ruta.get(tuple(ruta), 0) + veces
    resumen = sorted(((longitud_ruta(problema, list(r)), list(r), v / total) for r, v in por_ruta.items()),
                     key=lambda t: (-t[2], t[0]))
    n_optimos = sum(1 for km, _ in rutas_exactas if km == km_optimo)
    recorridos = agrupar_recorridos(problema, resumen)
    return {
        "total": total,
        "p_validas": validas / total,
        "p_optimo": sum(p for km, _, p in resumen if km == km_optimo),
        "p_validas_azar": len(rutas_exactas) / 2**problema.n_qubits,
        "p_optimo_azar": n_optimos / 2**problema.n_qubits,
        "p_optimo_entre_validas_azar": n_optimos / len(rutas_exactas),
        "rutas": resumen,
        "recorridos": recorridos,
        "mejor": recorridos[0] if recorridos else None,
        "acierto": bool(recorridos) and recorridos[0][0] == km_optimo,
    }


def porcentaje(x: float) -> str:
    if 0 < x < 1e-6:
        return f"{100 * x:.1e} %"  # muy pequeño: notación científica
    return f"{100 * x:.4f} %" if x < 0.001 else f"{100 * x:.2f} %"


def imprimir_analisis(problema: Problema, a: dict, km_optimo: float, max_rutas: int = 10) -> None:
    print(f"Mediciones totales: {a['total']:.0f}")
    print()
    print(f"{'':34}{'QAOA':>12}{'al azar':>14}")
    print(f"{'Rutas válidas':34}{porcentaje(a['p_validas']):>12}{porcentaje(a['p_validas_azar']):>14}")
    print(f"{'Ruta óptima':34}{porcentaje(a['p_optimo']):>12}{porcentaje(a['p_optimo_azar']):>14}")
    if a["p_validas"] > 0:
        print(f"{'Ruta óptima entre las válidas':34}{porcentaje(a['p_optimo'] / a['p_validas']):>12}"
              f"{porcentaje(a['p_optimo_entre_validas_azar']):>14}")
    if a["p_optimo_azar"] > 0 and a["p_optimo"] > 0:
        print(f"Amplificación de la ruta óptima frente al azar: x{a['p_optimo'] / a['p_optimo_azar']:,.0f}")
    print()
    if not a["recorridos"]:
        print("No se ha medido ninguna ruta válida.")
        return
    sentido = " (cada recorrido incluye su sentido contrario)" if problema.volver else ""
    print(f"Mejores recorridos medidos, de menor a mayor distancia{sentido}:")
    print(f"  {'Nº':<4}{'Ruta':<{4 * problema.n_ciudades + 6}}{'km':>6}  {'diferencia':>10}  {'medida':>10}")
    for i, (km, ruta, p) in enumerate(a["recorridos"][:max_rutas], start=1):
        dif = "óptima" if km == km_optimo else f"+{km - km_optimo:.0f} km"
        print(f"  {i:<4}{texto_ruta(problema, ruta):<{4 * problema.n_ciudades + 6}}{km:6.0f}  {dif:>10}  "
              f"{porcentaje(p):>10}")
    if len(a["recorridos"]) > max_rutas:
        print(f"  ... y {len(a['recorridos']) - max_rutas} recorridos más.")


# =============================================================================
# 6. Gráficos
# =============================================================================
def posicion_etiqueta(xy: np.ndarray, a: int, b: int, radio: float, ocupadas: list) -> np.ndarray:
    """Punto del tramo a-b donde la etiqueta no tapa una ciudad ni otra etiqueta."""
    candidatos = [0.5, 0.4, 0.6, 0.3, 0.7, 0.25, 0.75, 0.2, 0.8]
    mejor, holgura_mejor = None, -1.0
    for t in candidatos:
        punto = xy[a] + t * (xy[b] - xy[a])
        holgura = min([np.linalg.norm(punto - c) / (2.0 * radio) for c in xy]
                      + [np.linalg.norm(punto - o) / (1.6 * radio) for o in ocupadas] + [9.0])
        if holgura >= 1:
            mejor = punto
            break
        if holgura > holgura_mejor:
            mejor, holgura_mejor = punto, holgura
    ocupadas.append(mejor)
    return mejor


def dibujar_mapa(problema: Problema, ruta=None, titulo: str = "", ax=None, etiquetas: str = "todas",
                 color_ruta: str = "#d1495b"):
    """Ciudades como círculos; etiquetas = 'todas' (todas las distancias) o 'ruta' (solo sus tramos)."""
    import matplotlib.pyplot as plt

    if ax is None:
        _, ax = plt.subplots(figsize=(6.5, 6.5))
    xy = problema.coordenadas
    radio = 0.045 * float(np.ptp(xy, axis=0).max())
    letra_km = {3: 10, 4: 10, 5: 9, 6: 8}.get(problema.n_ciudades, 7)
    caja = dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.9)
    ocupadas: list = []
    for i, j in itertools.combinations(range(problema.n_ciudades), 2):
        ax.plot(*xy[[i, j]].T, color="#c8c8c8", lw=0.8, zorder=1)
        if etiquetas == "todas":
            mx, my = posicion_etiqueta(xy, i, j, radio, ocupadas)
            ax.text(mx, my, f"{problema.distancias[i, j]:.0f}", fontsize=letra_km, color="#333",
                    ha="center", va="center", zorder=2, bbox=caja)
    if ruta is not None:
        for a, b in tramos_ruta(problema, ruta):
            ax.annotate("", xy=xy[b], xytext=xy[a], zorder=3,
                        arrowprops=dict(arrowstyle="-|>", color=color_ruta, lw=2.4, mutation_scale=16,
                                        shrinkA=13, shrinkB=13))
            if etiquetas == "ruta":
                mx, my = posicion_etiqueta(xy, a, b, radio, ocupadas)
                ax.text(mx, my, f"{problema.distancias[a, b]:.0f}", fontsize=letra_km + 1, color=color_ruta,
                        fontweight="bold", ha="center", va="center", zorder=4, bbox=caja)
    for i, (x, y) in enumerate(xy):
        ax.add_patch(plt.Circle((x, y), radio, color="#f18f01" if i == 0 else "#2e86ab", zorder=5))
        ax.text(x, y, problema.letra(i), color="white", fontsize=12, fontweight="bold",
                ha="center", va="center", zorder=6)
        if "·" in problema.nombres[i]:
            ax.text(x, y - 1.6 * radio, problema.nombres[i].split("·")[1], fontsize=7, ha="center", va="top")
    ax.set_aspect("equal")
    margen = 2.5 * radio
    ax.set_xlim(xy[:, 0].min() - margen, xy[:, 0].max() + margen)
    ax.set_ylim(xy[:, 1].min() - margen, xy[:, 1].max() + margen)
    ax.set_xlabel("km")
    ax.set_ylabel("km")
    ax.set_title(titulo, fontsize=10)
    return ax


def figura_problema(problema: Problema, rutas_exactas, archivo: Path) -> None:
    """Esquema del problema: mapa con todas las distancias y matriz de distancias."""
    import matplotlib.pyplot as plt

    fig, (ax_mapa, ax_tabla) = plt.subplots(1, 2, figsize=(14, 6.6), gridspec_kw={"width_ratios": [1.1, 1]})
    tipo = "ciclo: vuelve a A" if problema.volver else "camino abierto: no vuelve a A"
    dibujar_mapa(problema, None, f"{problema.n_ciudades} ciudades · salida en A (naranja) · distancias en km",
                 ax_mapa, etiquetas="todas")
    ax_tabla.axis("off")
    letras = [problema.letra(i) for i in range(problema.n_ciudades)]
    celdas = [[f"{v:.0f}" if i != j else "-" for j, v in enumerate(fila)]
              for i, fila in enumerate(problema.distancias)]
    tabla = ax_tabla.table(cellText=celdas, rowLabels=letras, colLabels=letras, loc="upper center",
                           cellLoc="center", bbox=[0.08, 0.38, 0.84, 0.56])
    tabla.auto_set_font_size(False)
    tabla.set_fontsize(10)
    for (fila, col), celda in tabla.get_celld().items():
        if fila == 0 or col == -1:
            celda.set_facecolor("#e8eef3")
            celda.set_text_props(fontweight="bold")
    ax_tabla.set_title("Matriz de distancias (km)", fontsize=11)
    resumen = [
        f"Recorrido: {tipo}",
        f"Órdenes de visita posibles: ({problema.n_ciudades}-1)! = {len(rutas_exactas)}",
        f"Qubits necesarios: ({problema.n_ciudades}-1)² = {problema.n_qubits}",
        f"Estados de {problema.n_qubits} qubits: 2^{problema.n_qubits} = {2 ** problema.n_qubits:,}",
    ]
    if any("·" in n for n in problema.nombres):
        resumen.append("Ciudades: " + ", ".join(n.replace("·", " = ") for n in problema.nombres))
    ax_tabla.text(0.08, 0.30, "\n".join(resumen), fontsize=10, va="top", transform=ax_tabla.transAxes,
                  linespacing=1.6)
    fig.suptitle("Problema del viajero: recorrer todas las ciudades desde A con el mínimo de km",
                 fontsize=13, fontweight="bold")
    fig.tight_layout(rect=(0, 0.03, 1, 0.97))
    fig.savefig(archivo, dpi=110)


def subtitulo_ejecucion(problema: Problema, etiqueta: str, info: dict) -> str:
    """Ciudades, qubits equivalentes, dónde se ejecutó y tiempo de ejecución del script."""
    n = problema.n_ciudades
    texto = (f"{n} ciudades · {problema.n_qubits} qubits = ({n}-1)² · {etiqueta} · "
             f"tiempo de ejecución del script: {info.get('tiempo_total_s', '?')} s")
    if info.get("tiempo_cuantico_s") is not None:
        texto += f" · tiempo cuántico facturado: {info['tiempo_cuantico_s']} s"
    return texto


def figura_mejores_rutas(problema: Problema, analisis: dict, rutas_exactas, etiqueta: str,
                         archivo: Path, cuantas: int, subtitulo: str = "") -> None:
    """La mejor ruta medida y las siguientes, cada una con el km de cada tramo y el total."""
    import matplotlib.pyplot as plt

    km_opt = rutas_exactas[0][0]
    recorridos = analisis["recorridos"][:cuantas]
    if not recorridos:
        fig, ax = plt.subplots(figsize=(7, 7.4))
        dibujar_mapa(problema, None, "No se ha medido ninguna ruta válida", ax)
        fig.suptitle(subtitulo, fontsize=9)
        fig.savefig(archivo, dpi=110)
        return
    columnas = min(3, len(recorridos))
    filas = math.ceil(len(recorridos) / columnas)
    fig, ejes = plt.subplots(filas, columnas, figsize=(5.3 * columnas, 5.6 * filas + 0.6), squeeze=False)
    for k, ax in enumerate(ejes.flat):
        if k >= len(recorridos):
            ax.axis("off")
            continue
        km, ruta, p = recorridos[k]
        es_optima = km == km_opt
        color = "#2a9d4b" if es_optima else ("#d1495b" if k == 0 else "#7a5195")
        cabecera = "MEJOR RUTA" if k == 0 else f"{k + 1}ª ruta"
        estado = "ÓPTIMA" if es_optima else f"+{km - km_opt:.0f} km sobre el óptimo"
        titulo = (f"{cabecera}: {km:.0f} km ({estado})\n{texto_ruta(problema, ruta, ' → ')}\n"
                  f"{texto_tramos(problema, ruta)} = {km:.0f} km · medida {porcentaje(p)}")
        dibujar_mapa(problema, ruta, titulo, ax, etiquetas="ruta", color_ruta=color)
        for lado in ax.spines.values():
            lado.set_edgecolor(color)
            lado.set_linewidth(2.5 if k == 0 else 1)
    resultado = "ÓPTIMO ENCONTRADO" if analisis["acierto"] else "óptimo NO encontrado"
    alto = fig.get_size_inches()[1]
    fig.suptitle(f"Mejores rutas medidas con QAOA · óptimo exacto {km_opt:.0f} km · {resultado}",
                 fontsize=13, fontweight="bold", y=1 - 0.12 / alto)
    fig.text(0.5, 1 - 0.42 / alto, subtitulo, ha="center", va="top", fontsize=11, color="#333")
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.6 / alto))
    fig.savefig(archivo, dpi=110)


def figura_probabilidades(problema: Problema, analisis: dict, rutas_exactas, etiqueta: str, archivo: Path,
                          subtitulo: str = ""):
    """Probabilidad medida de cada orden de visita, del más corto al más largo."""
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(10, 4.2))
    medidas = {tuple(r): p for _, r, p in analisis["rutas"]}
    km = [k for k, _ in rutas_exactas]
    probs = [medidas.get(tuple(r), 0.0) for _, r in rutas_exactas]
    ax.bar(range(len(km)), probs, color=["#2a9d4b" if k == km[0] else "#2e86ab" for k in km])
    ax.axhline(analisis["p_validas"] / len(km), color="#666", ls="--", lw=1,
               label="Reparto uniforme de las rutas válidas medidas")
    if len(km) <= 24:
        ax.set_xticks(range(len(km)), [f"{k:.0f}" for k in km], rotation=90, fontsize=8)
    ax.set_xlabel("Órdenes de visita ordenados por km (en verde, los óptimos)")
    ax.set_ylabel("Probabilidad medida")
    ax.set_title(f"Distribución de rutas medidas\n{subtitulo}", fontsize=10)
    ax.legend()
    fig.tight_layout()
    fig.savefig(archivo, dpi=110)


# =============================================================================
# 7. Ejecución: simulador, simulador con ruido o IBM
# =============================================================================
def estadisticas_circuito(qc: QuantumCircuit) -> str:
    dos_q = sum(1 for inst in qc.data if inst.operation.num_qubits == 2)
    prof_2q = qc.depth(lambda inst: inst.operation.num_qubits == 2)
    return (f"{qc.num_qubits} qubits, profundidad {qc.depth()}, {dos_q} puertas de 2 qubits "
            f"(profundidad de 2 qubits {prof_2q})")


def muestrear_qiskit(qc: QuantumCircuit, valores, shots: int, semilla: int) -> dict:
    """Muestrear el circuito real de Qiskit con el simulador ideal de referencia."""
    from qiskit.primitives import StatevectorSampler

    resultado = StatevectorSampler(seed=semilla).run([(qc, valores)], shots=shots).result()[0]
    return resultado.data.meas.get_counts()


def configurar_sampler(sampler, shots: int, hardware_real: bool) -> None:
    sampler.options.default_shots = shots
    if hardware_real:
        # Mitigación ligera: desacoplamiento dinámico y twirling de puertas.
        sampler.options.dynamical_decoupling.enable = True
        sampler.options.dynamical_decoupling.sequence_type = "XY4"
        sampler.options.twirling.enable_gates = True


def energia_mediciones(qubo_completo: Qubo, conteos: dict, alpha: float) -> float:
    """CVaR de la energía QUBO (km normalizados + penalizaciones) de las mediciones."""
    cadenas = list(conteos)
    X = np.array([[int(b) for b in reversed(s)] for s in cadenas], dtype=float)
    energias = qubo_completo.energias(X)
    pesos = np.array([conteos[s] for s in cadenas], dtype=float)
    orden = np.argsort(energias)
    return cvar(energias[orden], pesos[orden], alpha)


def obtener_backend(n_qubits: int):
    """Equipo real de IBM (MODO ibm) o copia local con ruido (simulador_ruido)."""
    if CFG.MODO == "ibm":
        return elegir_backend(conectar_ibm(), n_qubits, CFG.NOMBRE_BACKEND)
    from qiskit_ibm_runtime import fake_provider

    return getattr(fake_provider, CFG.BACKEND_FALSO)()


def ejecutar_en_backend(backend, carpeta, qubo_completo, qc, gammas, betas, estrategia, info: dict):
    """Transpilar y muestrear en un equipo IBM real o en uno falso con ruido."""
    from qiskit.transpiler import generate_preset_pass_manager
    from qiskit_ibm_runtime import SamplerV2, Session

    real = CFG.MODO == "ibm"
    info["equipo"] = backend.name
    print(f"Equipo: {backend.name} ({backend.num_qubits} qubits)"
          + ("  <- ORDENADOR CUÁNTICO REAL" if real else "  <- simulación local con su modelo de ruido"),
          flush=True)

    t0 = time.perf_counter()
    gestor = generate_preset_pass_manager(backend=backend, optimization_level=CFG.NIVEL_TRANSPILACION,
                                          seed_transpiler=CFG.SEMILLA)
    isa = gestor.run(qc)
    info["circuito_transpilado"] = estadisticas_circuito(isa)
    fidelidad = fidelidad_estimada(isa, backend)
    if fidelidad is not None:
        info["fidelidad_estimada"] = fidelidad
        print(f"Fidelidad estimada del circuito (sin ningún error): {porcentaje(fidelidad)}", flush=True)
    print(f"Circuito transpilado en {time.perf_counter() - t0:.1f} s: {info['circuito_transpilado']}", flush=True)

    registro: list[dict] = []
    sesion = None
    if CFG.MODO == "ibm" and estrategia == "optimizar_qpu":
        confirmar(f"Se enviarán hasta {CFG.MAX_ITERACIONES_QPU + 1} trabajos de {CFG.SHOTS} shots "
                  f"a {backend.name}.", CFG.CONFIRMAR_ENVIO)
        sesion = Session(backend=backend) if CFG.USAR_SESION else None
        sampler = SamplerV2(mode=sesion or backend)
        configurar_sampler(sampler, CFG.SHOTS, real)
        gammas, betas = optimizar_en_qpu(qubo_completo, isa, sampler, gammas, betas, registro)
        info["angulos_finales"] = f"gamma = {np.round(gammas, 4)}, beta = {np.round(betas, 4)}"
    else:
        if real:
            confirmar(f"Se enviará 1 trabajo de {CFG.SHOTS} shots a {backend.name}.", CFG.CONFIRMAR_ENVIO)
        sampler = SamplerV2(mode=backend)
        configurar_sampler(sampler, CFG.SHOTS, real)

    pendientes = trabajos_pendientes(backend)
    inicio = time.perf_counter()
    job = sampler.run([(isa, valores_parametros(isa, gammas, betas))])
    info["id_trabajo"] = job.job_id()
    print(f"Trabajo enviado. ID: {job.job_id()}", flush=True)
    print("Esperando resultados (puede haber cola)...", flush=True)
    conteos = esperar_resultado(job, "el trabajo final")[0].data.meas.get_counts()
    if sesion is not None:
        sesion.close()
    registro.append(tiempos_trabajo(job, time.perf_counter() - inicio))
    final = registro[-1]
    print(f"Tiempo de espera del trabajo final: {final['espera_s']:.1f} s")
    if final["cola_s"] is not None:
        print(f"  de ellos en cola: {final['cola_s']:.1f} s")
        info["tiempo_en_cola_s"] = round(final["cola_s"], 1)
    if real:
        if final["qpu_s"] is None:
            print("Tiempo cuántico facturado: no disponible todavía (consúltalo en la plataforma).")
        else:
            total = sum(t["qpu_s"] or 0 for t in registro)
            print(f"Tiempo cuántico facturado: {final['qpu_s']} s en el trabajo final; "
                  f"{total:.0f} s en {len(registro)} trabajo(s)")
            info["tiempo_cuantico_s"] = total
    equipo = describir_equipo(backend, isa, pendientes)
    opciones = {"Shots": CFG.SHOTS, "Nivel de transpilación": CFG.NIVEL_TRANSPILACION,
                "Desacoplamiento dinámico": "XY4" if real else "no (simulación)",
                "Twirling de puertas": "sí" if real else "no (simulación)",
                "Estrategia de ángulos": estrategia, "Capas QAOA": CFG.CAPAS_QAOA, "Mezclador": CFG.MEZCLADOR}
    guardar_equipo(carpeta, equipo, registro, opciones)
    seccion("ORDENADOR CUÁNTICO UTILIZADO" if real else "EQUIPO SIMULADO (modelo de ruido)")
    imprimir_equipo(equipo)
    return conteos, backend.name


def optimizar_en_qpu(qubo_completo, isa, sampler, gammas, betas, registro):
    """Bucle híbrido: COBYLA en el ordenador clásico + CVaR medido en la QPU."""
    from scipy.optimize import minimize

    capas = len(gammas)
    mejor = {"valor": math.inf, "theta": np.concatenate([gammas, betas])}

    def objetivo(theta):
        inicio = time.perf_counter()
        job = sampler.run([(isa, valores_parametros(isa, theta[:capas], theta[capas:]))])
        conteos = esperar_resultado(job, f"la iteración {len(registro) + 1}")[0].data.meas.get_counts()
        registro.append(tiempos_trabajo(job, time.perf_counter() - inicio))
        valor = energia_mediciones(qubo_completo, conteos, CFG.CVAR_ALPHA)
        if valor < mejor["valor"]:  # con ruido, nos quedamos con la mejor evaluación medida
            mejor.update(valor=valor, theta=np.array(theta))
        print(f"  Iteración {len(registro):3d}: CVaR = {valor:.4f} ({registro[-1]['espera_s']:.1f} s)", flush=True)
        return valor

    # Se parte de los ángulos del simulador y se exploran pasos pequeños (rhobeg).
    minimize(objetivo, mejor["theta"].copy(), method="COBYLA",
             options={"maxiter": max(CFG.MAX_ITERACIONES_QPU, 2 * capas + 2), "rhobeg": 0.1})
    return mejor["theta"][:capas], mejor["theta"][capas:]


# =============================================================================
# 8. Programa principal
# =============================================================================
def leer_argumentos():
    parser = argparse.ArgumentParser(
        description="Problema del viajero con QAOA. La configuración se lee de practicas/ibm/tsp/parametros.txt.")
    parser.add_argument("--config", help="archivo de parámetros alternativo (p. ej. variables_utilizadas.txt)")
    parser.add_argument("--ibm", action="store_true", help="ejecutar en un ordenador cuántico real de IBM")
    parser.add_argument("--modo", choices=["simulador", "simulador_ruido", "ibm"])
    parser.add_argument("--ciudades", type=int, help="NUM_CIUDADES")
    parser.add_argument("--capas", type=int, help="CAPAS_QAOA")
    parser.add_argument("--shots", type=int, help="SHOTS")
    parser.add_argument("--backend", help="NOMBRE_BACKEND")
    parser.add_argument("--semilla", type=int, help="SEMILLA")
    parser.add_argument("--mezclador", choices=["xy", "x"], help="MEZCLADOR")
    parser.add_argument("--estrategia", choices=["auto", "optimizar_simulador", "rampa", "optimizar_qpu"])
    parser.add_argument("--set", action="append", metavar="VARIABLE=valor",
                        help="cambiar cualquier variable; se puede repetir")
    parser.add_argument("--sin-graficos", action="store_true", help="no abrir ventanas de gráficos")
    parser.add_argument("--resumen", nargs="+", metavar="CARPETA",
                        help="solo crear resumen.md de ejecuciones anteriores a partir de su salida.txt")
    return parser.parse_args()


def simulacion_viable(problema: Problema) -> bool:
    if CFG.MEZCLADOR == "x":
        return problema.n_qubits <= CFG.LIMITE_QUBITS_SIMULADOR
    return problema.m**problema.m <= 1_000_000  # hasta 8 ciudades


def calcular_indicadores(problema: Problema, conteos: dict, analisis: dict, ideal: dict | None,
                         info: dict) -> dict:
    """Métricas que muestran cuánto ruido hubo comparando lo medido con lo ideal y con el azar."""
    m, n = problema.m, problema.n_qubits
    total = sum(conteos.values())
    # El circuito XY ideal SIEMPRE deja una ciudad por posición: salir de ahí es efecto del ruido.
    en_subespacio = 0
    for bits, veces in conteos.items():
        x = np.array([int(b) for b in reversed(bits)]).reshape(m, m)
        if (x.sum(axis=0) == 1).all():
            en_subespacio += veces
    ind = {
        "validas": (analisis["p_validas"], ideal["p_validas"] if ideal else None, analisis["p_validas_azar"]),
        "optima": (analisis["p_optimo"], ideal["p_optimo"] if ideal else None, analisis["p_optimo_azar"]),
        "fidelidad": info.get("fidelidad_estimada"),
        "mezclador": CFG.MEZCLADOR,
    }
    if CFG.MEZCLADOR == "xy":
        ind["subespacio"] = (en_subespacio / total, 1.0, m**m / 2**n)
    v_med, v_ideal, v_azar = ind["validas"]
    if v_ideal:
        # Parte de la "señal" ideal (por encima del azar) que sobrevive al ruido.
        ind["senal"] = max(0.0, (v_med - v_azar) / (v_ideal - v_azar))
        ind["ventaja_azar"] = v_med / v_azar if v_azar else None
        if ind["senal"] > 0.9:
            texto = "funcionamiento prácticamente ideal (sin ruido apreciable)"
        elif ind["senal"] > 0.3:
            texto = "ruido moderado: se conserva buena parte del resultado ideal"
        elif ind["senal"] > 0.02:
            texto = "ruido alto: el resultado se degrada mucho, pero sigue claramente por encima del azar"
        elif v_med > 3 * v_azar:
            texto = "ruido muy alto: apenas queda señal, aunque algo por encima del azar"
        else:
            texto = "el ruido domina: el resultado es indistinguible del azar"
        ind["interpretacion"] = (f"**Funcionamiento:** se conserva el {porcentaje(ind['senal'])} de la señal ideal "
                                 f"de rutas válidas ({texto}).")
    return ind


def imprimir_indicadores(ind: dict) -> None:
    print(f"{'Indicador':<44}{'Medido':>12}{'Ideal':>12}{'Al azar':>12}")
    nombres = [("validas", "Rutas válidas"), ("optima", "Ruta óptima"),
               ("subespacio", "Respetan «una ciudad por posición»")]
    for clave, nombre in nombres:
        if clave in ind:
            med, ide, aza = ind[clave]
            print(f"{nombre:<44}{porcentaje(med):>12}{porcentaje(ide) if ide is not None else '-':>12}"
                  f"{porcentaje(aza):>12}")
    if ind.get("fidelidad") is not None:
        print(f"Fidelidad estimada del circuito (probabilidad de ejecutarse sin ningún error): "
              f"{porcentaje(ind['fidelidad'])}")
    if "senal" in ind:
        print(f"Señal ideal conservada: {porcentaje(ind['senal'])} "
              f"(medido - azar) / (ideal - azar) de las rutas válidas")
        if ind.get("ventaja_azar"):
            print(f"Rutas válidas frente al azar: x{ind['ventaja_azar']:,.0f}")
        print(ind["interpretacion"].replace("**", ""))
    if "subespacio" in ind:
        print("(El circuito XY ideal siempre deja una ciudad por posición: el porcentaje que no lo cumple "
              "mide directamente el ruido.)")


def filas_indicadores_md(ind: dict) -> list[str]:
    filas = []
    nombres = [("validas", "Rutas válidas"), ("optima", "Ruta óptima"),
               ("subespacio", "Respetan «una ciudad por posición» (el ruido lo rompe)")]
    for clave, nombre in nombres:
        if clave in ind:
            med, ide, aza = ind[clave]
            filas.append(f"| {nombre} | {porcentaje(med)} | {porcentaje(ide) if ide is not None else '-'} | "
                         f"{porcentaje(aza)} |")
    if ind.get("fidelidad") is not None:
        filas.append(f"| Fidelidad estimada del circuito | {porcentaje(ind['fidelidad'])} | 100 % | - |")
    if "senal" in ind:
        filas.append(f"| Señal ideal conservada | {porcentaje(ind['senal'])} | 100 % | 0 % |")
    return filas


def escribir_resumen_md(carpeta: Path, d: dict) -> None:
    """resumen.md: informe breve de la ejecución con el esquema del problema y el resultado.

    `d` contiene textos ya formateados: n, qubits, etiqueta, fecha, tiempo, parametros,
    modelo, equipo (opcional), ordenes, optimo, filas (tabla QAOA/azar) y conclusion.
    """
    real = bool(d.get("equipo"))
    nombre_equipo = d["equipo"].split(" · ")[0] if real else ""
    lineas = [
        f"# Problema del viajero · {d['n']} ciudades · {d['qubits']} qubits"
        + (f" · {nombre_equipo} (ordenador cuántico real)" if real else ""),
        "",
        f"**Ejecución:** {d['etiqueta']} · {d['fecha']} · **tiempo de ejecución del script: {d['tiempo']}**  ",
        f"**Parámetros:** `{d['parametros']}` · {d['modelo']} · qubits = ({d['n']}-1)² = {d['qubits']}",
    ]
    if d.get("equipo"):
        lineas.append(f"**Ordenador cuántico:** {d['equipo']}")
    lineas += ["", "## Problema", "", "![Problema](problema.png)", "",
               f"Salir de A y recorrer las {d['n']} ciudades con el mínimo de km: {d['ordenes']} órdenes posibles. "
               f"Óptimo exacto (fuerza bruta): **{d['optimo']}**.", "",
               "## Resultado", "", "![Mejores rutas](mejores_rutas.png)", "",
               d.get("cabecera", "| | QAOA | Al azar |"),
               "|---|" + "---:|" * (d.get("cabecera", "| | QAOA | Al azar |").count("|") - 2),
               *d["filas"], "", *([d["interpretacion"], ""] if d.get("interpretacion") else []),
               d["conclusion"], "",
               *seccion_equipo_md(carpeta, real)]
    enlaces = ["salida.txt", "variables_utilizadas.txt", "probabilidades.png", "equipo_cuantico.txt"]
    lineas.append("Detalle: " + " · ".join(f"[{e}]({e})" for e in enlaces if (carpeta / e).exists()))
    (carpeta / "resumen.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def escribir_resumen(carpeta: Path, fecha: datetime, problema: Problema, analisis: dict, km_opt: float,
                     ruta_opt: list[int], etiqueta: str, info: dict, indicadores: dict | None = None) -> None:
    """Resumen de la ejecución en curso."""
    equipo = None
    if CFG.MODO == "ibm":
        dato = lambda clave: f"{info[clave]} s" if info.get(clave) is not None else "no disponible"  # noqa: E731
        equipo = (f"{info.get('equipo', '?')} · trabajo `{info.get('id_trabajo', '-')}` · "
                  f"en cola: {dato('tiempo_en_cola_s')} · tiempo cuántico facturado: {dato('tiempo_cuantico_s')}")
    if analisis["mejor"]:
        km, ruta, _ = analisis["mejor"]
        veredicto = ("**ÓPTIMO ENCONTRADO**" if analisis["acierto"]
                     else f"óptimo **no** encontrado (+{km - km_opt:.0f} km)")
        conclusion = f"**Mejor ruta medida:** {texto_ruta(problema, ruta, ' → ')} = {km:.0f} km → {veredicto}"
    else:
        conclusion = "**No se midió ninguna ruta válida** (demasiado ruido o pocos shots)."
    escribir_resumen_md(carpeta, {
        "n": problema.n_ciudades, "qubits": problema.n_qubits, "etiqueta": etiqueta,
        "fecha": f"{fecha:%Y-%m-%d %H:%M:%S}", "tiempo": formatear_duracion(info.get("tiempo_total_s", 0)),
        "parametros": relativa(CONFIG.archivo_leido),
        "modelo": f"mezclador {CFG.MEZCLADOR.upper()} · p = {CFG.CAPAS_QAOA} · {CFG.SHOTS} shots",
        "equipo": equipo, "ordenes": math.factorial(problema.m),
        "optimo": f"{texto_ruta(problema, ruta_opt, ' → ')} = {km_opt:.0f} km",
        "cabecera": "| Indicador | Medido | Ideal sin ruido | Al azar |",
        "filas": filas_indicadores_md(indicadores) if indicadores else
                 [f"| Rutas válidas | {porcentaje(analisis['p_validas'])} | {porcentaje(analisis['p_validas_azar'])} |",
                  f"| Ruta óptima | {porcentaje(analisis['p_optimo'])} | {porcentaje(analisis['p_optimo_azar'])} |"],
        "interpretacion": indicadores.get("interpretacion") if indicadores else None,
        "conclusion": conclusion,
    })


def resumen_desde_salida(carpeta: Path) -> None:
    """Crear resumen.md de una ejecución anterior a partir de su salida.txt."""
    import re

    texto = (carpeta / "salida.txt").read_text(encoding="utf-8")
    variables = (carpeta / "variables_utilizadas.txt").read_text(encoding="utf-8")
    buscar = lambda patron, fuente=texto: (re.search(patron, fuente, re.M) or [None, "?"])[1]  # noqa: E731
    n = int(buscar(r"^Ciudades: (\d+) \("))
    flecha = lambda ruta: ruta.replace(" -> ", " → ")  # noqa: E731
    tipo = buscar(r"^Tipo de ejecución: (.+)$")
    etiqueta = {"SIMULACIÓN ideal (ordenador clásico)": "simulador ideal",
                "SIMULACIÓN con ruido (ordenador clásico)":
                    "simulación con ruido " + buscar(r"^Equipo: (\S+)")}.get(tipo, tipo)
    if tipo.startswith("ORDENADOR CUÁNTICO REAL:"):
        etiqueta = "ordenador cuántico real " + tipo.split(": ", 1)[1]
    # El azar se recalcula con la fórmula exacta (las salidas antiguas lo redondeaban a 0).
    estados = 2 ** ((n - 1) ** 2)
    n_optimos = 2 if "VOLVER_AL_ORIGEN = True" in variables else 1
    azar = {"Rutas válidas": math.factorial(n - 1) / estados, "Ruta óptima": n_optimos / estados}
    filas = []
    pred = re.search(r"^Predicción ideal sin ruido: ([\d.e+-]+) % rutas válidas, ([\d.e+-]+) % ruta óptima",
                     texto, re.M)
    ideal = {"Rutas válidas": float(pred[1]) / 100, "Ruta óptima": float(pred[2]) / 100} if pred else {}
    medido = {}
    for nombre in ("Rutas válidas", "Ruta óptima"):
        m = re.search(rf"^{nombre}\s+([\d.e+-]+) %\s+([\d.e+-]+) %\s*$", texto, re.M)
        if m:
            medido[nombre] = float(m[1]) / 100
            ide = porcentaje(ideal[nombre]) if nombre in ideal else "-"
            filas.append(f"| {nombre} | {porcentaje(medido[nombre])} | {ide} | {porcentaje(azar[nombre])} |")
    interpretacion = None
    if "Rutas válidas" in medido and "Rutas válidas" in ideal:
        aza = azar["Rutas válidas"]
        senal = max(0.0, (medido["Rutas válidas"] - aza) / (ideal["Rutas válidas"] - aza))
        filas.append(f"| Señal ideal conservada | {porcentaje(senal)} | 100 % | 0 % |")
        interpretacion = (f"**Funcionamiento:** se conserva el {porcentaje(senal)} de la señal ideal de rutas "
                          f"válidas; las rutas válidas medidas son x{medido['Rutas válidas'] / aza:,.0f} "
                          "las del azar.")
    resultado = buscar(r"^Resultado: (.+)$")
    mejor = buscar(r"^Mejor ruta encontrada por QAOA: (.+)$")
    km_mejor = re.findall(r"^Distancia: .*= (\d+) km \(medida", texto, re.M)
    veredicto = "**ÓPTIMO ENCONTRADO**" if "ENCONTRADO" in resultado and "NO" not in resultado else resultado
    escribir_resumen_md(carpeta, {
        "n": n, "qubits": (n - 1) ** 2, "etiqueta": etiqueta,
        "fecha": buscar(r"^Fecha y hora: (.+)$"),
        "tiempo": formatear_duracion(float(buscar(r"^Tiempo total: ([\d.]+) s"))),
        "parametros": buscar(r"^# Archivo de parámetros leído: (.+)$", variables),
        "modelo": (f"mezclador {buscar(r'^Mezclador: (\w+)')} · p = {buscar(r'Capas p: (\d+)')} · "
                   f"{buscar(r'^SHOTS = (\d+)', variables)} shots"),
        "equipo": None if "REAL" not in tipo else tipo.split(": ", 1)[-1],
        "ordenes": buscar(r"^Órdenes de visita posibles: (\d+)"),
        "optimo": f"{flecha(buscar(r'^Ruta óptima: (.+)$'))} = {buscar(r'^Distancia: .*= (\d+) km$')} km",
        "filas": filas,
        "conclusion": f"**Mejor ruta medida:** {flecha(mejor)} = {km_mejor[0] if km_mejor else '?'} km → {veredicto}",
        "cabecera": "| Indicador | Medido | Ideal sin ruido | Al azar |",
        "interpretacion": interpretacion,
    })
    print(f"Creado {relativa(carpeta / 'resumen.md')}")


def formatear_duracion(segundos: float) -> str:
    segundos = float(segundos)
    if segundos < 60:
        return f"{segundos:.1f} s"
    minutos, resto = divmod(int(round(segundos)), 60)
    return f"{minutos} min {resto:02d} s ({segundos:.0f} s)"


def ejecutar(carpeta: Path, fecha: datetime, backend=None) -> None:
    t_inicio = time.perf_counter()
    info: dict = {}
    problema = crear_problema(CFG.NUM_CIUDADES, CFG.SEMILLA, CFG.CIUDADES_REALES, CFG.VOLVER_AL_ORIGEN)
    n = problema.n_qubits
    CONFIG.guardar_utilizadas(carpeta, fecha, SCRIPT, info)

    print("PROBLEMA DEL VIAJERO CON QAOA")
    print(f"Fecha y hora: {fecha:%Y-%m-%d %H:%M:%S}")
    print(f"Carpeta de resultados: {relativa(carpeta)}")
    print(f"Parámetros leídos de: {relativa(CONFIG.archivo_leido)}"
          + ("  (--config: sustituye a practicas/ibm/tsp/parametros.txt)" if CONFIG.archivo_leido != CONFIG.archivo else ""))
    print(f"Ciudades: {CFG.NUM_CIUDADES} -> qubits = ({CFG.NUM_CIUDADES}-1)^2 = {(CFG.NUM_CIUDADES - 1) ** 2}")
    tipo = {"simulador": "SIMULACIÓN ideal (ordenador clásico)",
            "simulador_ruido": "SIMULACIÓN con ruido (ordenador clásico)",
            "ibm": f"ORDENADOR CUÁNTICO REAL: {backend.name if backend else '?'}"}[CFG.MODO]
    print(f"Tipo de ejecución: {tipo}")
    info["tipo_ejecucion"] = tipo

    seccion("1. PROBLEMA")
    print(f"Ciudades: {problema.n_ciudades} ({', '.join(problema.nombres)}). Salida: A.")
    print("Recorrido: " + ("ciclo, vuelve a A al final." if problema.volver else "camino abierto, no vuelve a A."))
    print(f"Órdenes de visita posibles: {math.factorial(problema.m)}")
    print(f"Qubits necesarios: {n}")
    print()
    print("Distancias en km:")
    print("      " + "".join(f"{problema.letra(i):>6}" for i in range(problema.n_ciudades)))
    for i, fila in enumerate(problema.distancias):
        print(f"{problema.letra(i):>6}" + "".join(f"{v:6.0f}" for v in fila))

    # Solución clásica exacta y esquema del problema.
    t0 = time.perf_counter()
    rutas = fuerza_bruta(problema)
    t_clasico = time.perf_counter() - t0
    km_opt, ruta_opt = rutas[0]
    figura_problema(problema, rutas, carpeta / "problema.png")

    seccion("2. SOLUCIÓN CLÁSICA EXACTA (fuerza bruta)")
    print(f"Órdenes evaluados: {len(rutas)} en {t_clasico * 1000:.2f} ms")
    print(f"Ruta óptima: {texto_ruta(problema, ruta_opt)}")
    print(f"Distancia:   {texto_tramos(problema, ruta_opt)} = {km_opt:.0f} km")
    info["optimo_exacto"] = f"{texto_ruta(problema, ruta_opt)} = {km_opt:.0f} km"

    # Formulación cuántica.
    qubo_completo = construir_qubo(problema, CFG.FACTOR_PENALIZACION)  # para evaluar mediciones
    qubo = construir_qubo(problema, CFG.FACTOR_PENALIZACION, penalizar_posiciones=CFG.MEZCLADOR == "x")
    ising = qubo_a_ising(qubo)
    qc = circuito_qaoa(problema, ising, CFG.CAPAS_QAOA, CFG.MEZCLADOR)
    info["qubits"] = n
    info["circuito_logico"] = estadisticas_circuito(qc.remove_final_measurements(inplace=False))

    seccion("3. MODELO CUÁNTICO (QAOA)")
    print(f"Mezclador: {CFG.MEZCLADOR.upper()}   Capas p: {CFG.CAPAS_QAOA}   "
          f"Penalización: {CFG.FACTOR_PENALIZACION}   CVaR alfa: {CFG.CVAR_ALPHA}")
    print(f"Hamiltoniano: {len(hamiltoniano(ising, n))} términos de Pauli ({len(ising.J)} de tipo ZZ)")
    print(f"Circuito lógico: {info['circuito_logico']}")

    viable = simulacion_viable(problema)
    estrategia = CFG.ESTRATEGIA_PARAMETROS
    if estrategia == "auto":
        estrategia = "optimizar_simulador" if viable else "rampa"
    if estrategia == "optimizar_qpu" and CFG.MODO != "ibm":
        raise SystemExit("ESTRATEGIA_PARAMETROS = optimizar_qpu solo tiene sentido con MODO = ibm.")
    if (estrategia == "optimizar_simulador" or CFG.MODO == "simulador") and not viable:
        raise SystemExit("Demasiado grande para el simulador exacto. Usa MEZCLADOR = xy, menos ciudades, "
                         "ESTRATEGIA_PARAMETROS = rampa o MODO = ibm.")
    if CFG.MODO == "simulador_ruido" and n > 9:
        print("Aviso: la simulación con ruido de más de 9 qubits puede tardar muchísimo.")
    info["estrategia_efectiva"] = estrategia

    # Ángulos (γ, β). "optimizar_qpu" arranca desde los del simulador cuando es posible.
    if viable:
        t0 = time.perf_counter()
        print("Preparando el simulador exacto...", flush=True)
        sim = SimuladorExacto(problema, ising, CFG.MEZCLADOR)
        print(f"Simulador exacto listo: {len(sim.energias):,} estados en {duracion(time.perf_counter() - t0)}",
              flush=True)
    else:
        sim = None
    t0 = time.perf_counter()
    print(f"Estrategia para los ángulos: {estrategia}")
    if estrategia in ("optimizar_simulador", "optimizar_qpu") and viable:
        gammas, betas, valor, historial = optimizar_en_simulador(sim, CFG.CAPAS_QAOA, semilla=CFG.SEMILLA)
        print(f"Optimización en el simulador exacto: {len(historial)} evaluaciones en "
              f"{time.perf_counter() - t0:.1f} s (CVaR final {valor:.4f})")
    else:
        gammas, betas = parametros_rampa(CFG.CAPAS_QAOA)
        print(f"Ángulos en rampa lineal (DELTA_GAMMA = {CFG.DELTA_GAMMA}, DELTA_BETA = {CFG.DELTA_BETA})")
    print(f"Ángulos: gamma = {np.round(gammas, 4)}  beta = {np.round(betas, 4)}")
    info["angulos"] = f"gamma = {np.round(gammas, 4)}, beta = {np.round(betas, 4)}"
    ideal = None
    if sim is not None:
        ideal = analizar_conteos(problema, sim.distribucion(gammas, betas), rutas)
        print(f"Predicción ideal sin ruido: {porcentaje(ideal['p_validas'])} rutas válidas, "
              f"{porcentaje(ideal['p_optimo'])} ruta óptima")
        info["prediccion_ideal"] = (f"{porcentaje(ideal['p_validas'])} rutas válidas, "
                                    f"{porcentaje(ideal['p_optimo'])} ruta óptima")

    # Ejecución.
    seccion("4. EJECUCIÓN")
    t0 = time.perf_counter()
    if CFG.MODO == "simulador":
        if n <= CFG.LIMITE_QUBITS_QISKIT:
            conteos = muestrear_qiskit(qc, valores_parametros(qc, gammas, betas), CFG.SHOTS, CFG.SEMILLA)
            motor = "StatevectorSampler de Qiskit (simulador ideal)"
        else:
            conteos = sim.muestrear(gammas, betas, CFG.SHOTS, CFG.SEMILLA)
            motor = "simulador exacto NumPy en el subespacio XY (ideal)"
        etiqueta = "simulador ideal"
        print(f"Motor: {motor}")
        print(f"{CFG.SHOTS} mediciones en {time.perf_counter() - t0:.2f} s")
    else:
        conteos, nombre = ejecutar_en_backend(backend, carpeta, qubo_completo, qc, gammas, betas, estrategia, info)
        etiqueta = f"ordenador cuántico real {nombre}" if CFG.MODO == "ibm" else f"simulación con ruido {nombre}"

    seccion("5. RESULTADOS")
    analisis = analizar_conteos(problema, conteos, rutas)
    imprimir_analisis(problema, analisis, km_opt)
    indicadores = calcular_indicadores(problema, conteos, analisis, ideal, info)
    seccion("6. INDICADORES DE FUNCIONAMIENTO (ruido y errores)")
    imprimir_indicadores(indicadores)
    seccion("7. CONCLUSIÓN")
    if analisis["mejor"]:
        km, ruta, p = analisis["mejor"]
        print(f"Mejor ruta encontrada por QAOA: {texto_ruta(problema, ruta)}")
        print(f"Distancia: {texto_tramos(problema, ruta)} = {km:.0f} km (medida {porcentaje(p)})")
        print(f"Óptimo exacto: {km_opt:.0f} km")
        if analisis["acierto"]:
            print("Resultado: ÓPTIMO ENCONTRADO")
        else:
            print(f"Resultado: óptimo NO encontrado (la mejor ruta medida está a +{km - km_opt:.0f} km)")
        info["mejor_ruta_qaoa"] = f"{texto_ruta(problema, ruta)} = {km:.0f} km"
    else:
        print("Resultado: no se ha medido ninguna ruta válida.")
    info["optimo_encontrado"] = analisis["acierto"]
    info["tiempo_total_s"] = round(time.perf_counter() - t_inicio, 1)
    print(f"Tiempo total: {info['tiempo_total_s']} s")

    subtitulo = subtitulo_ejecucion(problema, etiqueta, info)
    figura_mejores_rutas(problema, analisis, rutas, etiqueta, carpeta / "mejores_rutas.png", CFG.NUM_RUTAS_GRAFICO,
                         subtitulo)
    figura_probabilidades(problema, analisis, rutas, etiqueta, carpeta / "probabilidades.png", subtitulo)
    CONFIG.guardar_utilizadas(carpeta, fecha, SCRIPT, info)
    escribir_resumen(carpeta, fecha, problema, analisis, km_opt, ruta_opt, etiqueta, info, indicadores)
    print()
    print("Archivos generados en la carpeta de resultados:")
    for archivo in sorted(carpeta.iterdir()):
        print(f"  {archivo.name}")


def main() -> None:
    args = leer_argumentos()
    if args.resumen:
        for carpeta in args.resumen:
            resumen_desde_salida(Path(carpeta))
        return
    cambios = {"NUM_CIUDADES": args.ciudades, "MODO": "ibm" if args.ibm else args.modo,
               "CAPAS_QAOA": args.capas, "SHOTS": args.shots, "NOMBRE_BACKEND": args.backend,
               "SEMILLA": args.semilla, "MEZCLADOR": args.mezclador, "ESTRATEGIA_PARAMETROS": args.estrategia,
               "MOSTRAR_GRAFICOS": False if args.sin_graficos else None}
    CONFIG.cargar(args.config, cambios, args.set)
    import matplotlib

    if not CFG.MOSTRAR_GRAFICOS:
        matplotlib.use("Agg")  # solo guardar archivos, sin ventanas
    # Con MODO ibm se elige el equipo antes de crear la carpeta, para incluir su nombre.
    backend = obtener_backend((CFG.NUM_CIUDADES - 1) ** 2) if CFG.MODO != "simulador" else None
    if CFG.MODO == "ibm":
        sufijo = f"{backend.name}_{CFG.NUM_CIUDADES}ciudades"
    elif backend is not None:
        sufijo = f"ruido_{backend.name}_{CFG.NUM_CIUDADES}ciudades"
    else:
        sufijo = f"simulador_{CFG.NUM_CIUDADES}ciudades"
    fecha = datetime.now()
    base = carpeta_tipo(CARPETA / CFG.CARPETA_EJECUCIONES, CFG.MODO)
    carpeta = crear_carpeta_ejecucion(base, sufijo, fecha)
    ejecutar_registrando(lambda: ejecutar(carpeta, fecha, backend), carpeta)
    if CFG.MOSTRAR_GRAFICOS:
        import matplotlib.pyplot as plt

        plt.show()


if __name__ == "__main__":
    main()
