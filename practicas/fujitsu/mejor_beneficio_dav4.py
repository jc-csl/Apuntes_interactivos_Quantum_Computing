# mejor_beneficio_dav4.py · solo lectura: se ejecuta en el clúster con submit.sh
# H = -(3*xA + 2*xB) + P*(xA + xB - 1)^2

from dadk.BinPol import BinPol, Term
# CAMBIO DE SOLVER:
# Antes se usaba QUBOSolverCPU, que resuelve el QUBO en CPU local.
# from dadk.QUBOSolverCPU import QUBOSolverCPU
#
# Ahora se activa QUBOSolverDAv4, que envía el QUBO al Digital Annealer v4.
# DADK buscará automáticamente el perfil de conexión 'annealer.prf'
# en la carpeta actual o en ~/.dadk/annealer.prf.
from dadk.QUBOSolverDAv4 import QUBOSolverDAv4

# ── Datos ──────────────────────────────────────────────────────────────────────
beneficio_A = 3
beneficio_B = 2
P = 4

# ── Variables y hamiltoniano ───────────────────────────────────────────────────
x_A = Term(1, 0)
x_B = Term(1, 1)
objetivo   = -beneficio_A * x_A - beneficio_B * x_B
restriccion = P * (x_A + x_B - 1) ** 2
H = objetivo + restriccion

# ── Solver ─────────────────────────────────────────────────────────────────────
# ANTES, con CPU local:
#   number_runs = 4
#   solver = QUBOSolverCPU(number_runs=number_runs, number_iterations=100)
#
# AHORA, con Digital Annealer v4:
#   - time_limit_sec sustituye a number_iterations.
#   - num_solution / num_output_solution controlan cuántas soluciones se conservan/devuelven.
TIME_LIMIT_SEC = 1
NUM_GROUP = 1
NUM_SOLUTION = 16
NUM_OUTPUT_SOLUTION = 5

solver = QUBOSolverDAv4(
    time_limit_sec=TIME_LIMIT_SEC,
    num_group=NUM_GROUP,
    num_solution=NUM_SOLUTION,
    num_output_solution=NUM_OUTPUT_SOLUTION
)
solution_list = solver.minimize(H)
print(f"Tiempo: {solution_list.solver_times.duration_execution.total_seconds():.6f} s")

# ── Resultado ──────────────────────────────────────────────────────────────────
mejor = solution_list.min_solution
val_xA = mejor.configuration[0]
val_xB = mejor.configuration[1]
beneficio_obtenido = beneficio_A * val_xA + beneficio_B * val_xB

print("=" * 40)
print(f"  Entidad A : {'ELEGIDA ✓' if val_xA else 'no'}")
print(f"  Entidad B : {'ELEGIDA ✓' if val_xB else 'no'}")
print(f"  Beneficio : {beneficio_obtenido}")
print(f"  Energía H : {int(mejor.energy)}")
print(f"  Frecuencia: {int(mejor.frequency)} apariciones en soluciones devueltas")
print("=" * 40)

# ── Verificar restricción ──────────────────────────────────────────────────────
if val_xA + val_xB == 1:
    print("Restricción cumplida.")
else:
    print("ADVERTENCIA: restricción violada. Aumentar P.")

# ── Todas las soluciones ───────────────────────────────────────────────────────
print(f"{'xA':>4} {'xB':>4} {'Beneficio':>10} {'Restricción':>12} {'Energía H':>10} {'Frecuencia':>11}")
print("-" * 57)
for sol in solution_list.solutions:
    xa = sol.configuration[0]
    xb = sol.configuration[1]
    ben = beneficio_A * xa + beneficio_B * xb
    cumple = "✓" if (xa + xb == 1) else "✗"
    print(f"{xa:>4} {xb:>4} {ben:>10} {cumple:>12} {int(sol.energy):>10} {int(sol.frequency):>11}")
