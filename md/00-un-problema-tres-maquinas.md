# 0 · Un problema QUBO, tres máquinas

> **Objetivo de la unidad:** ver el mapa del curso. Escribimos un problema de optimización **una sola vez** y vemos cómo lo resuelven tres ordenadores muy distintos.

## 0.1 Vídeo de introducción

🎬 [Vídeo de introducción a la computación cuántica](https://youtu.be/d8aE6t_DBW4)

Mientras lo ves, apunta las respuestas a estas tres preguntas. Las resolveremos durante el curso:

1. ¿En qué se diferencia un **qubit** de un bit?
2. ¿Para qué tipo de problemas sirve un ordenador cuántico… y para cuáles **no**?
3. ¿Por qué los ordenadores cuánticos de hoy **se equivocan**?

## 0.2 Mapa del curso

```text
        El problema se escribe UNA vez como QUBO:
        datos → variables 0/1 → objetivo → restricciones → H
                              │
       ┌──────────────────────┼──────────────────────┐
  D-Wave (dimod)        Fujitsu (DADK)          IBM (Qiskit · QAOA)
  annealing cuántico    annealing digital       puertas cuánticas
  ▶ simulación          📖 solo explicación      ▶ simulación + ▶ real
       └──────────────────────┼──────────────────────┘
              Interpretar y comparar: ¿quién acierta,
              cuánto tarda y por qué?
```

| Máquina | Analogía | En el curso |
|---|---|---|
| **D-Wave** | Una bola que rueda hacia el valle más bajo y **atraviesa** las colinas | Simulación: aquí aprendemos a escribir el QUBO (unidades 3–6) |
| **Fujitsu** | Un chip **clásico** que imita el annealing con miles de exploradores en paralelo | Solo explicación: su librería no es pública (unidad 7) |
| **IBM** | El QUBO se traduce a **puertas** y una «radio con dos ruedas» (QAOA) busca la respuesta | Simulación y ordenador real: el eje de las prácticas, porque la ejecución real es gratuita (unidades 8–12) |

## 0.3 El ejemplo de todo el curso

Hay que elegir **un** proyecto: **A** da un beneficio de 3 y **B** de 2. La respuesta es obvia (A), y precisamente por eso sirve: podemos comprobar que las tres máquinas llegan a ella. Al final, el mismo método resuelve **Max-Cut** en un IBM real.
