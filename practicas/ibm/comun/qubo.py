"""Del QUBO de dimod al idioma de IBM: QUBO → Ising → Pauli → circuito QAOA.

El problema se escribe UNA vez con dimod, igual que en las prácticas de D-Wave:

    H = -3*xA - 2*xB + 4*(xA + xB - 1)**2
    op, cte = qubo_a_pauli(H)              # QUBO → Ising → Pauli
    qc = circuito_qaoa(op, [gamma], [beta]) # Pauli → circuito (H, RZ, RZZ, RX)

Regla de traducción única: x = (1 - z)/2. El qubit en 0 es z = +1 y el qubit en 1 es z = -1.
No se usa `bqm.to_ising()` de dimod porque usa el convenio contrario, x = (1 + s)/2, y los
términos lineales saldrían con el signo cambiado.

Autocomprobación (desde la raíz del repositorio):
    .venv\\Scripts\\python.exe practicas\\ibm\\comun\\qubo.py
"""

from __future__ import annotations


def qubo_a_pauli(bqm, variables=None):
    """(operador de Pauli, constante) con H(x) = ⟨z|operador|z⟩ + constante.

    El qubit k es la variable `variables[k]`; por defecto, el orden de `bqm.variables`.
      a·x     = a/2 - (a/2)·Z
      b·x·y   = b/4 · (1 - Z_x - Z_y + Z_x·Z_y)
    """
    from qiskit.quantum_info import SparsePauliOp

    variables = list(bqm.variables if variables is None else variables)
    qubit = {v: k for k, v in enumerate(variables)}
    constante = float(bqm.offset)
    h = [0.0] * len(variables)
    terminos = []
    for v, a in bqm.linear.items():
        constante += a / 2
        h[qubit[v]] -= a / 2
    for (u, v), b in bqm.quadratic.items():
        constante += b / 4
        h[qubit[u]] -= b / 4
        h[qubit[v]] -= b / 4
        terminos.append(("ZZ", [qubit[u], qubit[v]], b / 4))
    terminos += [("Z", [k], c) for k, c in enumerate(h) if c]
    return SparsePauliOp.from_sparse_list(terminos, num_qubits=len(variables)).simplify(), constante


def circuito_qaoa(operador, gammas, betas, medir: bool = False):
    """Circuito QAOA de Qiskit (`qaoa_ansatz`) con los ángulos ya puestos.

    H en todos los qubits y, en cada capa, exp(-i·γ·operador) (puertas RZ y RZZ) y el
    mezclador exp(-i·β·ΣX) (puertas RX). Una capa por cada pareja (γ, β).
    """
    from qiskit.circuit.library import qaoa_ansatz

    qc = qaoa_ansatz(operador, reps=len(gammas))
    angulos = {"γ": list(gammas), "β": list(betas)}
    qc = qc.assign_parameters({p: angulos[p.vector.name][p.index] for p in qc.parameters})
    if medir:
        qc.measure_all()
    return qc


def muestra(bits: str, variables) -> dict:
    """Cadena medida por IBM -> {variable: 0/1}. IBM escribe el qubit 0 a la DERECHA."""
    return {v: int(bits[-1 - k]) for k, v in enumerate(variables)}


def cadena(valores: dict, variables) -> str:
    """{variable: 0/1} -> cadena como la escribe IBM (qubit 0 a la derecha)."""
    return "".join(str(int(valores[v])) for v in reversed(list(variables)))


# -----------------------------------------------------------------------------
# Autocomprobación
# -----------------------------------------------------------------------------
def _comprobar() -> None:
    import itertools

    import dimod
    import numpy as np
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector

    # 1. Ejemplo A/B: las cuatro energías coinciden en QUBO y en Pauli (PLANIFICACION.md, §3).
    xA, xB = dimod.Binary("A"), dimod.Binary("B")
    H = -3 * xA - 2 * xB + 4 * (xA + xB - 1) ** 2
    op, cte = qubo_a_pauli(H)
    esperado = {"ZZ": 2.0, "IZ": 1.5, "ZI": 1.0}  # etiqueta de Qiskit: qubit 0 (A) a la derecha
    assert dict(zip(op.paulis.to_labels(), op.coeffs.real)) == esperado, op
    assert cte == -0.5, cte
    for a, b in itertools.product((0, 1), repeat=2):
        bits = cadena({"A": a, "B": b}, ["A", "B"])
        e_pauli = Statevector.from_label(bits).expectation_value(op).real + cte
        assert abs(e_pauli - H.energy({"A": a, "B": b})) < 1e-9, bits
        assert muestra(bits, ["A", "B"]) == {"A": a, "B": b}
    print("A/B: QUBO y Pauli dan las mismas 4 energías (4, -3, -2, -1). La buena se mide como '01'.")

    # 2. Max-Cut red5: el circuito que parte del QUBO es el mismo que el hecho a mano
    #    (H, RZZ(2·g) por enlace, RX(2·b) por nodo) con γ = 2·g, porque H = Σ (Z_i·Z_j - 1)/2.
    n, enlaces = 5, [(0, 1), (0, 2), (0, 4), (1, 2), (2, 3), (3, 4)]
    x = [dimod.Binary(i) for i in range(n)]
    H = -sum(x[i] + x[j] - 2 * x[i] * x[j] for i, j in enlaces)
    op, cte = qubo_a_pauli(H, range(n))
    assert cte == -len(enlaces) / 2
    rng = np.random.default_rng(1)
    for capas in (1, 2):
        g, b = rng.uniform(-1, 1, capas), rng.uniform(-1, 1, capas)
        a_mano = QuantumCircuit(n)
        a_mano.h(range(n))
        for gi, bi in zip(g, b):
            for i, j in enlaces:
                a_mano.rzz(2 * gi, i, j)
            a_mano.rx(2 * bi, range(n))
        assert Statevector(a_mano).equiv(Statevector(circuito_qaoa(op, 2 * g, b))), capas
    print("Max-Cut red5: qaoa_ansatz da el mismo estado que el circuito hecho a mano (1 y 2 capas).")


if __name__ == "__main__":
    _comprobar()
