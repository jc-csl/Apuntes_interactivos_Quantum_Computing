# 10 · IBM.QAOA · De términos a puertas (simulación y real)

> **Objetivo de la unidad:** conocer QAOA, el algoritmo con el que un ordenador de puertas resuelve un QUBO: un circuito con dos «ruedas» que un ordenador clásico va ajustando.
>
> 🧪 **Simulador en la web (10.2):** gira γ y β, mira el paisaje de energía y pulsa *Optimizar* para ver el bucle híbrido en marcha.

---

## 10.1 QAOA: una radio con dos ruedas

QAOA (*Quantum Approximate Optimization Algorithm*) prepara un circuito con tres bloques:

1. **H en todos los qubits:** todas las soluciones a la vez, por igual (una moneda por variable).
2. **Bloque de coste** (RZ y RZZ, unidad 8): marca cada solución según su energía. Lo regula la rueda **γ**.
3. **Mezclador** (RX): hace interferir las soluciones. Lo regula la rueda **β**.

Los bloques 2 y 3 forman una **capa** y se pueden repetir *p* veces. Más capas dan mejor resultado en un ordenador perfecto, pero más puertas y, por tanto, más ruido en uno real.

> **Analogía.** Una radio antigua con dos ruedas: girándolas, la emisora buena (la solución de menor energía) suena cada vez más fuerte y las demás se apagan. Nadie sabe de antemano dónde están las posiciones buenas: hay que probar.

**El bucle híbrido**

```text
🖥️ Ordenador clásico ── γ, β ──►  ⚛️ Ordenador cuántico
 (optimizador COBYLA)  ◄── energía media ── (ejecuta y mide muchas veces)
```

- **Truco para gastar poca cuota:** los ángulos se buscan en el simulador (gratis); con pocos qubits se calcula exacto. Al ordenador real solo se envía el circuito final: unos segundos de cuota.
- **¿Por qué «aproximado»?** QAOA no garantiza la mejor solución: aumenta mucho su probabilidad. Por eso se mide muchas veces y se elige la cadena de menor energía.

---

## 10.2 Simulador: las ruedas γ y β (en la web)

El circuito del A/B es `H, H → RZZ(4γ) → RZ(3γ), RZ(2γ) → RX(2β), RX(2β) → medir`. La web calcula sus probabilidades exactas y dibuja el **paisaje de QAOA**: cada punto es una pareja (γ, β); amarillo = energía media baja (bueno), morado = alta (malo).

1. Con γ = 0 el coste no marca nada: sale el 25 % para todas, como al azar. Mueve β: no cambia nada. ¿Por qué?
2. Busca a mano, pulsando en el mapa, la zona más amarilla. ¿Qué probabilidad consigues para `01`?
3. Pulsa *Optimizar*: el ordenador clásico prueba ángulos vecinos y se queda con los mejores. Es el **bucle híbrido**.

---

## 10.3 Práctica 1 · El A/B con QAOA: el mismo QUBO que en D-Wave

Script: [practicas/ibm/beneficio_qaoa/beneficio_qaoa.py](../practicas/ibm/beneficio_qaoa/beneficio_qaoa.py). Escribe el QUBO con dimod **igual que el ejercicio 1** de la unidad 6 y lo lleva a IBM:

```powershell
# 1. Simulador ideal
.\.venv\Scripts\python.exe practicas\ibm\beneficio_qaoa\beneficio_qaoa.py
# 2. Con el ruido de un chip Heron
.\.venv\Scripts\python.exe practicas\ibm\beneficio_qaoa\beneficio_qaoa.py --modo simulador_ruido
# 3. Ordenador REAL (≈ 2-3 s de cuota)
.\.venv\Scripts\python.exe practicas\ibm\beneficio_qaoa\beneficio_qaoa.py --ibm
```

Qué hace: (1) el QUBO y sus 4 energías, (2) la tabla de traducción QUBO = Pauli, (3) busca γ y β en el simulador, (4) ejecuta el circuito, (5) compara con el azar.

| Cadena | A | B | Energía | Ideal | Con ruido (FakeFez) |
|---|---|---|---|---|---|
| **`01`** | **1** | **0** | **−3** | **83,0 %** | **83,5 %** |
| `10` | 0 | 1 | −2 | 14,5 % | 13,5 % |
| `11` | 1 | 1 | −1 | 2,1 % | 1,9 % |
| `00` | 0 | 0 | 4 | 0,5 % | 1,1 % |

Con 1 capa la respuesta buena sale **≈ 83 %** de las veces, frente al **25 %** al azar. El circuito transpilado solo tiene **3 puertas de 2 qubits**: el ruido apenas le afecta.

> **Retos.** 1) `--capas 2`: ¿mejora el ideal? 2) `--set P=1`: ¿qué cadena gana ahora y por qué? 3) Compara tu ejecución real con estas dos columnas.

---

## 10.4 Max-Cut: el mismo método con 5 nodos

Repartir los nodos de una red en dos grupos cortando el máximo de enlaces (ejercicio 5 de D-Wave). El QUBO es el mismo que en dimod:

**H = −Σ (xi + xj − 2·xi·xj) → Pauli: Σ 0,5·Zi Zj − 3**

Solo quedan términos Z·Z: una RZZ por enlace. Con 5 nodos y 6 enlaces:

| red5 · 1 capa | Al azar | QAOA ideal | Con ruido (FakeFez) |
|---|---|---|---|
| Probabilidad de un corte óptimo | 12,5 % | 41,5 % | ≈ 40 % |
| Corte medio (de 5) | 3,00 | 4,11 | ≈ 4,05 |
| Puertas de 2 qubits tras transpilar | 6 RZZ lógicas → 19 puertas en el chip | | |

```powershell
.\.venv\Scripts\python.exe practicas\ibm\maxcut\maxcut_qaoa.py               # ideal
.\.venv\Scripts\python.exe practicas\ibm\maxcut\maxcut_qaoa.py --capas 2      # 2 capas
.\.venv\Scripts\python.exe practicas\ibm\maxcut\maxcut_qaoa.py --modo simulador_ruido
```

🧪 **Simulador en la web (10.4b):** [corta tú la red5](https://jc-csl.github.io/Apuntes_interactivos_Quantum_Computing/#s10-4b). Pulsa los nodos para cambiarlos de grupo. El corte máximo es 5 y solo 4 de los 32 repartos lo consiguen (12,5 % al azar, frente al 41,5 % de QAOA ideal).

![Paisaje de Max-Cut](../practicas/ibm/imagenes/maxcut_paisaje.png)

*El paisaje de Max-Cut: la misma idea que el simulador 10.2, con 5 qubits. La versión final en un IBM real es la unidad 12.*
