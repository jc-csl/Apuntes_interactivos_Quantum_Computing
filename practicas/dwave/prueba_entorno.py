"""Práctica 0 — comprobación del entorno (D-Wave Ocean + IBM Qiskit)."""
import sys, dimod
from dwave.samplers import SimulatedAnnealingSampler
print("Python", sys.version.split()[0], "| dimod", dimod.__version__)
a, b = dimod.Binary("A"), dimod.Binary("B")
H = -3*a - 2*b + 4*(a + b - 1)**2
print("H lineal:", {k: float(v) for k, v in H.linear.items()},
      "| cuadrático:", {k: float(v) for k, v in H.quadratic.items()}, "| offset:", H.offset)
sol = SimulatedAnnealingSampler().sample(H, num_reads=4).first
print("Mejor:", {k: int(v) for k, v in sol.sample.items()}, "Energía:", sol.energy)

import qiskit
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
qc = QuantumCircuit(1)
qc.h(0)
qc.measure_all()
cuentas = StatevectorSampler(seed=1).run([qc], shots=1000).result()[0].data.meas.get_counts()
print("qiskit", qiskit.__version__, "| moneda cuántica (H) en 1000 shots:", dict(sorted(cuentas.items())))
