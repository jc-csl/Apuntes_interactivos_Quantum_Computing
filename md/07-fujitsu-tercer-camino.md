# 7 · Fujitsu.DADK · El tercer camino (solo explicación)

> **Objetivo de la unidad:** entender cómo resuelve el Digital Annealer de Fujitsu el **mismo QUBO**, leer su código al lado del de dimod y conocer cómo se ejecuta en la máquina real. No se instala nada: la librería DADK tiene licencia de Fujitsu y no es pública.

![El mismo QUBO en D-Wave y en Fujitsu](../img/dwave-vs-fujitsu-flujo.svg)

---

## 7.1 Un chip clásico que imita el annealing

El Digital Annealer **no tiene qubits ni criostato**: es un chip **digital** (CMOS) que funciona a temperatura ambiente y está diseñado solo para minimizar QUBO. Por dentro hace **recocido simulado** (unidad 3), con tres trucos de hardware.

> **¿Por qué apuesta Fujitsu por esto?** Porque la **ventaja cuántica** en problemas útiles todavía no ha llegado (unidad 1). En lugar de esperar a que los qubits tengan menos ruido, el Digital Annealer usa **bits clásicos que imitan el annealing cuántico** y ya resuelve hoy problemas de optimización grandes. Fujitsu también investiga ordenadores cuánticos de verdad, pero a la industria le ofrece ya este camino.


| Truco | Analogía | Qué hace |
|---|---|---|
| **Paralelismo** | Muchos exploradores a la vez | El recocido normal prueba **un** cambio de bit y decide. El DA calcula **a la vez** qué pasaría al cambiar cada bit y elige uno de los aceptables: casi nunca pierde un paso |
| **Offset dinámico** | Subir el suelo para salir del valle | Si ningún cambio se acepta, sube poco a poco la energía de referencia hasta que algún bit puede saltar. Así escapa de los mínimos locales **sin efecto túnel** |
| **Parallel tempering** | Réplicas a distinta temperatura | Varias copias del problema, unas «calientes» (exploran) y otras «frías» (afinan), que se **intercambian** de vez en cuando |

- ✅ **Su gran ventaja: todos con todos.** Cualquier variable se conecta con cualquier otra, así que no hace falta *embedding*: cada variable es un bit y caben problemas de decenas de miles de variables.
- ⚠️ **Su límite: la precisión.** Los coeficientes del QUBO se escalan a **números enteros** con un número fijo de bits. Si P es enorme frente al resto de coeficientes, los pequeños se pierden.

---

🧪 **Simulador en la web (7.1b):** [un explorador frente a muchos a la vez](https://jc-csl.github.io/Apuntes_interactivos_Quantum_Computing/#s7-1b). El mismo QUBO de 48 variables con 300 pasos: el recocido simulado prueba 1 bit por paso y al final rechaza la mayoría (≈ 75 % de pasos perdidos); el Digital Annealer evalúa los 48 bits en cada paso y usa el offset dinámico. En la mayoría de los problemas llega a una energía más baja.

---

## 7.2 El ejemplo A/B en dimod y en DADK

**D-Wave · dimod** (lo ejecutamos):

```python
import dimod
from dwave.samplers import SimulatedAnnealingSampler

xA = dimod.Binary("A")
xB = dimod.Binary("B")
H = -3*xA - 2*xB + 4*(xA + xB - 1)**2

sampler = SimulatedAnnealingSampler()
res = sampler.sample(H, num_reads=10, num_sweeps=100)
print(res.first.sample, res.first.energy)
```

**Fujitsu · DADK** (solo leemos):

```python
from dadk.BinPol import Term
from dadk.QUBOSolverCPU import QUBOSolverCPU

xA = Term(1, 0)   # coeficiente 1, variable nº 0
xB = Term(1, 1)   # coeficiente 1, variable nº 1
H = -3*xA - 2*xB + 4*(xA + xB - 1)**2

solver = QUBOSolverCPU(number_runs=4, number_iterations=100)
sol = solver.minimize(H).min_solution
print(sol.configuration, sol.energy)
```

| Paso | dimod | DADK |
|---|---|---|
| Variable | Por nombre: `Binary("A")` | Por número: `Term(1, 0)` |
| Hamiltoniano H | **Idéntico**: objetivo + P · (restricción)² | **Idéntico** |
| Resolver | `sample(H, num_reads, num_sweeps)` | `minimize(H)` con `number_runs`, `number_iterations` |
| Resultado | A = 1, B = 0 · energía −3 | [1, 0] · energía −3 |

Código completo en [`practicas/fujitsu/`](../practicas/fujitsu/) (solo lectura). Compáralo con el ejercicio 1 de la unidad 6.

---

## 7.3 De la CPU al Digital Annealer real

Para pasar del emulador al chip real **el QUBO no cambia**: solo cambia el solver.

```python
# antes: emulación en la CPU
# solver = QUBOSolverCPU(number_runs=4, number_iterations=100)
from dadk.QUBOSolverDAv4 import QUBOSolverDAv4
solver = QUBOSolverDAv4(time_limit_sec=1,
                        num_solution=16,
                        num_output_solution=5)
```

En lugar de contar iteraciones se le da **tiempo** (`time_limit_sec`). La máquina está en un clúster: no se usa desde el portátil, se le **envía un trabajo** con **Slurm**, el gestor de colas habitual en centros de datos y superordenadores.

| # | Paso | Comando |
|---|---|---|
| 1 | Conectarse a la red del laboratorio | Cliente **VPN** |
| 2 | Entrar en el nodo de acceso | `ssh usuario@nodo-de-login` |
| 3 | Activar el entorno con DADK | `module load pyfjsvda` |
| 4 | Enviar el trabajo a la cola | `sbatch submit.sh` |
| 5 | Ver si está en cola o corriendo | `squeue -u $USER` |
| 6 | Leer el resultado | `tail logs/job.out` |

`submit.sh` pide recursos (partición `da`, tiempo máximo, memoria) y lanza `python3 script.py`.

> **¿Por qué no lo usamos en clase?** La librería DADK tiene licencia de Fujitsu y el acceso al chip real exige contrato o acceso institucional. Por eso Fujitsu se queda en explicación, D-Wave en simulación e IBM llega hasta el ordenador real (unidades 8–12).

---

## ✅ Resumen de la unidad

- El **Digital Annealer** es un chip **clásico** que hace recocido simulado muy rápido: paralelismo, offset dinámico y réplicas.
- Conecta **todas las variables con todas**: no necesita *embedding*. Su límite es la **precisión** de los coeficientes.
- **DADK** escribe el QUBO igual que dimod; cambian los nombres (`Term`, `minimize`, `min_solution`).
- Del emulador al chip real **solo cambia el solver**; la ejecución real va por VPN → SSH → Slurm.

### Preguntas de repaso
1. ¿Es cuántico el Digital Annealer?
2. ¿Qué usa en lugar del efecto túnel para salir de un valle?
3. ¿Por qué no necesita *embedding*?
4. ¿Qué cambia en el código al pasar de la CPU al DA real?

<details><summary>Soluciones</summary>

1. No: es un chip digital clásico que imita el annealing. 2. El offset dinámico (sube la energía de referencia) y las réplicas a distinta temperatura. 3. Porque conecta todas las variables con todas. 4. Solo el solver; el QUBO es el mismo.
</details>
