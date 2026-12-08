# mejor_beneficio_cpu.py · solo lectura: DADK no es pública y no se instala en el curso
# H = -(3*xA + 2*xB) + P*(xA + xB - 1)^2

from dadk.BinPol import BinPol, Term
from dadk.QUBOSolverCPU import QUBOSolverCPU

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
number_runs = 4
solver = QUBOSolverCPU(number_runs=number_runs, number_iterations=100)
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
print(f"  Frecuencia: {int(mejor.frequency)}/{number_runs} runs")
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
