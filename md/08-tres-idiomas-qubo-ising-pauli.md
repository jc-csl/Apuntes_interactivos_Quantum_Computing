# 8 · IBM.Qiskit · Tres idiomas: QUBO → Ising → Pauli (simulación)

> **Objetivo de la unidad:** llevar el ejemplo A/B a un ordenador de puertas. IBM no entiende de «energías»: solo ejecuta puertas sobre qubits. Hay que **traducir** el QUBO, y cada paso es solo un cambio de idioma: el problema es el mismo.
>
> 🧪 **Simulador en la web (8.4):** escribe un QUBO de dos variables y míralo en los cuatro idiomas a la vez.

---

## 8.1 Un problema, cuatro idiomas

El annealer de D-Wave entiende directamente «busca la energía más baja de H». Un ordenador de puertas no: hay que convertir H en instrucciones para el circuito. Es como **compilar**: el programa (el QUBO) es el mismo, cambia el lenguaje de la máquina.

| Idioma | Variable | Analogía | El ejemplo A/B |
|---|---|---|---|
| **QUBO** | x ∈ {0, 1} | Interruptor apagado / encendido | H = 8·xA·xB − 7·xA − 6·xB + 4 |
| **Ising** | z ∈ {+1, −1} | Imán o flecha ↑ / ↓ | H = 2·zA·zB + 1,5·zA + 1·zB − 0,5 |
| **Pauli** | operadores Z y X | Z: «etiqueta» que vale +1 si el qubit da 0 y −1 si da 1 · X: «mezclador» | H_C = 2·Z_A Z_B + 1,5·Z_A + 1·Z_B · H_M = X_A + X_B |
| **Circuito** | puertas | Cada término se convierte en una puerta | H, H → RZZ(4γ) → RZ(3γ) en A, RZ(2γ) en B → RX(2β), RX(2β) → medir |

> **Lo importante:** las cuatro filas describen el mismo problema y dan las mismas energías. Por eso el QUBO se escribe **una sola vez**, con dimod, y el ordenador de puertas lo recibe traducido.

---

## 8.2 Paso 1 · De QUBO a Ising: de interruptores a flechas

Un qubit, al medirlo, da 0 o 1. Pero la puerta Z (la que «mide la energía») no devuelve 0 o 1, sino +1 o −1. Por eso se cambia de variable con una única regla:

**x = (1 − z) / 2**

| Qubit medido | x (QUBO) | z (Ising) |
|---|---|---|
| 0 | 0 | +1 ↑ |
| 1 | 1 | −1 ↓ |

Se sustituye cada x en el QUBO del A/B y se agrupa:

```text
# H = 8·xA·xB − 7·xA − 6·xB + 4
−7·xA      = −3,5 + 3,5·zA
−6·xB      = −3   + 3·zB
 8·xA·xB   =  2   − 2·zA − 2·zB + 2·zA·zB
 +4        =  4
──────────────────────────────────────
H = 2·zA·zB + 1,5·zA + 1·zB − 0,5
```

| xA xB | zA zB | H QUBO | H Ising | IBM mide |
|---|---|---|---|---|
| 0 0 | +1 +1 | 4 | 4 | `00` |
| **1 0** | **−1 +1** | **−3** | **−3** | **`01` ← la buena** |
| 0 1 | +1 −1 | −2 | −2 | `10` |
| 1 1 | −1 −1 | −1 | −1 | `11` |

> ⚠️ **Dos errores típicos.**
> 1. IBM escribe las cadenas **de derecha a izquierda**: `01` significa A = 1, B = 0.
> 2. `to_ising()` de dimod usa el convenio contrario, x = (1 + s)/2, y los términos lineales salen con el signo cambiado. Por eso usamos nuestro propio `qubo_a_pauli()`.

---

## 8.3 Paso 2 · De Ising a puertas: cada término, una puerta

En el idioma de IBM, la variable z del qubit i es el operador **Z_i**. Cada término del Ising se convierte en una puerta del bloque de coste, y se añade un **mezclador** con X:

| Término | Puerta | A/B |
|---|---|---|
| h · Z_i | RZ(2·h·γ) en el qubit i | RZ(3γ) en A · RZ(2γ) en B |
| J · Z_i Z_j | RZZ(2·J·γ) entre i y j | RZZ(4γ) |
| Mezclador X_i | RX(2·β) en cada qubit | RX(2β) en A y en B |
| Constante | ninguna (no cambia qué solución gana) | −0,5 |

**¿Por qué hacen falta Z y X?**
- Las puertas que vienen de **Z** (RZ, RZZ) solo **marcan** cada solución con una fase según su coste. Solas no cambian lo que se mide.
- Las puertas **X** (RX, el mezclador) remueven la mezcla: hacen que las marcas **interfieran** (unidad 1) y las soluciones buenas se refuercen.
- **γ** regula cuánto marca el coste y **β** cuánto se mezcla: son las «ruedas» de QAOA (unidad 10).

En Python, la traducción la hace [practicas/ibm/comun/qubo.py](../practicas/ibm/comun/qubo.py), a partir del **mismo QUBO** que en D-Wave:

```python
import dimod
from comun.qubo import qubo_a_pauli, circuito_qaoa
xA, xB = dimod.Binary("A"), dimod.Binary("B")
H = -3*xA - 2*xB + 4*(xA + xB - 1)**2   # pasos 1-5: igual que en D-Wave
op, cte = qubo_a_pauli(H)        # QUBO → Ising → Pauli
print(op)    # 2·ZZ + 1,5·IZ + 1·ZI   (la letra de la derecha es A)
qc = circuito_qaoa(op, [γ], [β])  # Pauli → circuito (qaoa_ansatz de Qiskit)
```

Compruébalo tú: `.\.venv\Scripts\python.exe practicas\ibm\comun\qubo.py` verifica que las 4 energías coinciden en los dos idiomas.

---

## 8.4 Simulador: el traductor (en la web)

Escribe a, b, c y d de **H = a·xA + b·xB + c·xA·xB + d** y la web muestra el QUBO, el Ising, el Pauli, el circuito y la tabla de energías.

1. Pulsa *A/B con P = 1*: ¿cuál es ahora la combinación de menor energía? ¿Por qué ya no sirve (unidad 4)?
2. Pulsa *Max-Cut: un enlace*: el término lineal desaparece en Ising y solo queda Z·Z. ¿Qué dos cadenas ganan?
3. Cambia solo **d**: las energías se desplazan pero la ganadora no cambia, y el circuito es **idéntico**.
