# Informe: 7 ciudades en `ibm_fez` sin ninguna ruta válida

**Ejecución:** 2026-11-27 12:17:37 · ordenador cuántico real `ibm_fez` (IBM Heron r2, 156 qubits, us-east)  
**Trabajo:** `dc4n9rdhdvas73bq1as0` · 20 000 shots · 9 s de tiempo cuántico facturado · 1,9 s en cola

## Conclusión

Con **7 ciudades (36 qubits)** el ordenador cuántico real **no midió ninguna ruta válida** en
20 000 intentos, aunque el simulador ideal predecía un 17,5 %. La causa es el **ruido del
hardware actual**: el circuito es tan largo que prácticamente ninguna ejecución termina sin
errores. El resultado es **indistinguible del azar**.

Con **5 ciudades** en el mismo ordenador el algoritmo **sí encontró la ruta óptima**. El límite
práctico del hardware actual para este ejercicio está, por tanto, en **5 ciudades**.

## Qué se pidió al ordenador

![Problema de 7 ciudades](problema.png)

Salir de A, visitar las 7 ciudades y volver a A con el mínimo de km: 720 órdenes posibles.
El óptimo exacto (fuerza bruta) es **A → C → D → F → B → E → G → A = 263 km**.

## Resultado medido frente a lo esperado

| Indicador | Medido en `ibm_fez` | Ideal sin ruido | Al azar |
|---|---:|---:|---:|
| Rutas válidas | **0 %** (0 de 20 000) | 17,51 % | 1,0·10⁻⁶ % |
| Ruta óptima | **0 %** | 0,055 % | 2,9·10⁻⁹ % |
| Respetan «una ciudad por posición» | **0 %** (0 de 20 000) | 100 % | 6,8·10⁻⁵ % |
| Señal ideal conservada | **0 %** | 100 % | 0 % |

El dato más revelador es la tercera fila. El circuito XY ideal produce **siempre** cadenas con
exactamente una ciudad en cada posición; si no hubiera ruido, el 100 % lo cumpliría. En el
ordenador real **ninguna** de las 20 000 mediciones lo cumple: el estado cuántico se ha
destruido por completo antes de medirse.

## Por qué ocurre: el circuito es demasiado largo para el ruido actual

| | 5 ciudades | 7 ciudades |
|---|---:|---:|
| Qubits | 16 | 36 |
| Puertas de 2 qubits tras transpilar | 496 | **2165** (×4,4) |
| Capas de puertas de 2 qubits | 165 | **455** (×2,8) |
| Duración estimada del circuito | ≈ 20 µs | **≈ 52 µs** |
| Fidelidad estimada del circuito | ≈ 17 % | **≈ 0,025 %** |
| Rutas válidas medidas | 0,93 % (25 veces más que el azar) | **0 %** |
| Ruta óptima | **encontrada** (230 km) | no |
| Señal ideal conservada | 1,9 % | **0 %** |

1. **Errores de puerta acumulados.** Cada puerta CZ de `ibm_fez` falla en torno a un 0,25 %
   de las veces (mediana) y cada lectura un 1,1 %. Con 2165 puertas de dos qubits, la
   probabilidad de que el circuito completo se ejecute sin ningún error es de
   (1 − 0,0025)²¹⁶⁵ ≈ 0,5 %; contando también puertas de un qubit y lecturas, **≈ 0,025 %**.
2. **Decoherencia.** El circuito dura unos 52 µs, más de la mitad del tiempo de coherencia
   de fase de los qubits (T2 mediano ≈ 99 µs; T1 ≈ 142 µs). Durante ese tiempo los qubits
   pierden la superposición y el entrelazamiento que el algoritmo necesita.
3. **Por qué crece tan deprisa.** Los qubits = (N − 1)², y el número de interacciones del
   problema crece todavía más rápido. Además, el procesador solo conecta qubits vecinos, así
   que el transpilador añade puertas SWAP para mover la información: con 7 ciudades el
   circuito tiene 4,4 veces más puertas de dos qubits que con 5.

Con la fidelidad estimada, el número esperado de rutas válidas era
0,00025 × 17,5 % × 20 000 ≈ **1**. Además, en la ejecución de 5 ciudades el hardware real
rindió unas 9 veces peor que esa estimación, así que lo esperable era **ninguna**. El
resultado coincide con lo previsto.

## Qué no lo arreglaría y qué sí

* **Más shots no ayudan**: si casi ninguna ejecución sale sin errores, repetir más veces solo
  da más ruido.
* **Sí ayudarían** circuitos más cortos o hardware con menos error:
  * menos ciudades (**5 es el máximo que ha funcionado**);
  * puertas fraccionarias `RZZ` nativas de Heron, que reducen el número de puertas;
  * técnicas de mitigación de errores más costosas (por ejemplo, extrapolación a ruido cero);
  * procesadores futuros con menos error por puerta y más conectividad.

## Coste

20 000 shots costaron **9 s de tiempo cuántico**, con 1,9 s de cola, y el script tardó 51 s
en total. Como experimento sobre los límites del hardware es barato, pero no conviene
repetirlo esperando otro resultado. Las ejecuciones útiles son las de 4 o 5 ciudades.

## Archivos de esta ejecución

[resumen.md](resumen.md) · [salida.txt](salida.txt) · [equipo_cuantico.txt](equipo_cuantico.txt) ·
[variables_utilizadas.txt](variables_utilizadas.txt) · [probabilidades.png](probabilidades.png)

Comparación con la ejecución que sí funcionó:
[5 ciudades en `ibm_fez`](../2026-11-27_12-07-11_ibm_fez_5ciudades/resumen.md)
