# Problema del viajero · 5 ciudades · 16 qubits · ibm_fez (ordenador cuántico real)

**Ejecución:** ordenador cuántico real ibm_fez · 2026-11-27 12:07:11 · **tiempo de ejecución del script: 1 min 03 s (63 s)**  
**Parámetros:** `tsp/parametros.txt.realquantum` · mezclador XY · p = 1 · 10000 shots · qubits = (5-1)² = 16
**Ordenador cuántico:** ibm_fez

## Problema

![Problema](problema.png)

Salir de A y recorrer las 5 ciudades con el mínimo de km: 24 órdenes posibles. Óptimo exacto (fuerza bruta): **A → C → D → B → E → A = 230 km**.

## Resultado

![Mejores rutas](mejores_rutas.png)

| Indicador | Medido | Ideal sin ruido | Al azar |
|---|---:|---:|---:|
| Rutas válidas | 0.93 % | 47.46 % | 0.0366 % |
| Ruta óptima | 0.0600 % | 4.23 % | 0.0031 % |
| Señal ideal conservada | 1.88 % | 100 % | 0 % |

**Funcionamiento:** se conserva el 1.88 % de la señal ideal de rutas válidas; las rutas válidas medidas son x25 las del azar.

**Mejor ruta medida:** A → E → B → D → C → A = 230 km → **ÓPTIMO ENCONTRADO**

## Ordenador cuántico utilizado

| | |
|---|---|
| Equipo | ibm_fez |
| Qubits del procesador | 156 |
| Procesador | Heron r2 |
| Región | us-east |
| Instancia | open-instance (plan open) |
| Error mediano de la puerta CZ (2 qubits) | 2.46e-03 |
| Error mediano de lectura | 1.06e-02 |
| T1 mediano (µs) | 142 |
| T2 mediano (µs) | 99 |
| Qubits físicos usados | 93, 110, 112, 88, 79, 109, 111, 97, 90, 108, 98, 87, 92, 107, 91, 89 |
| Circuito transpilado: puertas de 2 qubits | 496 |
| Trabajo | `dc4n4tlhdvas73bq1560` · en cola 7.8 s · tiempo cuántico facturado 5 s |
| Tiempo cuántico total facturado | 5 s (dato consultado en IBM después de terminar) en 1 trabajo(s) |

Detalle: [salida.txt](salida.txt) · [variables_utilizadas.txt](variables_utilizadas.txt) · [probabilidades.png](probabilidades.png) · [equipo_cuantico.txt](equipo_cuantico.txt)
