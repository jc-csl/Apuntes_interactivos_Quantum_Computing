# Declaración de uso de inteligencia artificial

**Material:** «Un problema QUBO, tres máquinas» · Introducción a la computación cuántica (CFGS ASIR, Centro San Luis).
**Autores:** Jaime Corrales y Juan Carlos San Román · Proyecto ANNEALING (Viceconsejería de FP de Euskadi, curso 2025-26).
**Marco:** Guía de uso de la IA en el aula del Centro San Luis · **nivel verde** (uso permitido, declarado y supervisado).
**Fecha:** diciembre de 2026.

## Herramienta
IA generativa **Claude** (Anthropic), usada mediante **Claude Code** como asistente de programación y redacción.

## Para qué se ha usado

| Parte del material | Uso de la IA | Qué ha hecho el profesorado |
|---|---|---|
| Contenidos de las unidades | Mejora de redacción, formato, analogías y adaptación de los apuntes propios a diapositivas y a `md/` | Decide el temario, el enfoque y el nivel; revisa y corrige |
| Diagramas | Dibujo de diagramas SVG propios (por ejemplo, el esquema del Digital Annealer) | Decide qué se representa; valida |
| Simuladores de la web | Programación en JavaScript de los simuladores interactivos | Propone qué simular; revisa su uso en el aula |
| Scripts y notebooks | Programación y comentarios de los `.py` y `.ipynb` de las prácticas | Define las prácticas; las prueba con el alumnado |
| Noticias y estado del arte | Búsqueda y resumen de noticias recientes (ventaja cuántica, IA y criptografía post-cuántica) | Decide qué incluir; las fuentes van citadas |

## Cómo se ha verificado
- Las matemáticas de los simuladores se comprobaron contra **Qiskit** y **dimod** (mismas probabilidades y energías).
- Los scripts y notebooks se ejecutaron en simulación antes de publicarlos.
- Las noticias se contrastaron con varias fuentes, que aparecen citadas en la diapositiva o el apartado correspondiente. Donde las fuentes no coinciden, se indica.
- Las ejecuciones en ordenadores cuánticos reales de IBM las decide y lanza siempre el profesorado; la IA no gasta cuota.

## Lo que no se ha hecho con IA
- No se han compartido datos personales del alumnado ni claves de acceso (API key, CRN, cuentas de clúster).
- No se ha copiado material con licencia de terceros: el código DADK de Fujitsu es de elaboración propia y solo de lectura.
- La evaluación del alumnado no se delega en la IA.

## Responsabilidad
El contenido final es responsabilidad de los autores. Si encuentras un error, comunícalo al profesorado.
