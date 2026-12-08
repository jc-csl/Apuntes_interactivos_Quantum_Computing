# Problema del viajero · 7 ciudades · 36 qubits · ibm_fez (ordenador cuántico real)

**Ejecución:** ordenador cuántico real ibm_fez · 2026-11-27 12:17:37 · **tiempo de ejecución del script: 51.4 s**  
**Parámetros:** `tsp/parametros.txt.realquantum` · mezclador XY · p = 1 · 20000 shots · qubits = (7-1)² = 36
**Ordenador cuántico:** ibm_fez · trabajo `dc4n9rdhdvas73bq1as0` · en cola: 1.9 s · tiempo cuántico facturado: 9 s

## Problema

![Problema](problema.png)

Salir de A y recorrer las 7 ciudades con el mínimo de km: 720 órdenes posibles. Óptimo exacto (fuerza bruta): **A → C → D → F → B → E → G → A = 263 km**.

## Resultado

![Mejores rutas](mejores_rutas.png)

| Indicador | Medido | Ideal sin ruido | Al azar |
|---|---:|---:|---:|
| Rutas válidas | 0.0000 % | 17.51 % | 1.0e-06 % |
| Ruta óptima | 0.0000 % | 0.0552 % | 2.9e-09 % |
| Respetan «una ciudad por posición» (el ruido lo rompe) | 0.0000 % | 100.00 % | 6.8e-05 % |
| Fidelidad estimada del circuito | 0.0251 % | 100 % | - |
| Señal ideal conservada | 0.0000 % | 100 % | 0 % |

**Funcionamiento:** se conserva el 0.0000 % de la señal ideal de rutas válidas (el ruido domina: el resultado es indistinguible del azar).

**No se midió ninguna ruta válida** (demasiado ruido o pocos shots).

**Análisis de por qué no salió ninguna ruta válida:** [informe_sin_rutas_validas.md](informe_sin_rutas_validas.md)

## Ordenador cuántico utilizado

| | |
|---|---|
| Equipo | ibm_fez |
| Qubits del procesador | 156 |
| Procesador | Heron r2 |
| Región | us-east |
| Instancia | open-instance (plan open) |
| Trabajos en cola del equipo al enviar | 1 |
| Error mediano de la puerta CZ (2 qubits) | 2.46e-03 |
| Error mediano de lectura | 1.06e-02 |
| T1 mediano (µs) | 142 |
| T2 mediano (µs) | 99 |
| Qubits físicos usados | 133, 109, 89, 79, 90, 119, 103, 87, 83, 128, 110, 129, 86, 97, 96, 127, 112, 118, 85, 93, 105, 106, 115, 91, 88, 94, 108, 107, 99, 92, 114, 131, 111, 95, 98, 113 |
| Circuito transpilado: puertas de 2 qubits | 2165 |
| Trabajo | `dc4n9rdhdvas73bq1as0` · en cola 1.9 s · tiempo cuántico facturado 9 s |
| Tiempo cuántico total facturado | 9 s en 1 trabajo(s) |

Detalle: [salida.txt](salida.txt) · [variables_utilizadas.txt](variables_utilizadas.txt) · [probabilidades.png](probabilidades.png) · [equipo_cuantico.txt](equipo_cuantico.txt)
