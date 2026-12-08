# Pendiente

Lista de trabajo del curso. Detalle de cada fase en [PLANIFICACION.md](PLANIFICACION.md) (§9).
Cuando una tarea se termina, se **mueve** al apartado [HECHO](#hecho) con la fecha.

## Por hacer

- [ ] **F6 · Ejecuciones reales en IBM** (P5 Bell, P1 A/B, P6 Max-Cut): resultados, pruebas e imágenes para integrar en la web y completar la tabla 2.4. *Aplazada: se hará más adelante. Gasta cuota: solo cuando se decida.*
- [ ] **U12 · Max-Cut final y comparativa** (después de F6).
- [ ] **Guía docente** (aplazada).

### Por verificar
- [ ] Cuota actual del plan Open de IBM.
- [ ] Número de bits del Digital Annealer v4 (la web dice 100.000).
- [ ] Si el plan Open da acceso a `ibm_basquecountry`; si no, usar el equipo menos ocupado.
- [ ] `practicas/ibm/comun/comprobar_conexion.py`: probarlo con una cuenta real (no envía trabajos ni gasta cuota).
- [ ] Ventaja cuántica: seguir el [rastreador](https://quantum-advantage-tracker.github.io/) y la revisión del resultado de IBM y la Universidad de Chicago (julio de 2026). Estimación de Shor para RSA-2048 (Google 2025: < 1 semana con ≈ 1 millón de qubits físicos).
- [ ] Noticia de la diapositiva 2.7d (IA y retículos, diciembre de 2026): revisar si hay novedades o correcciones de los artículos de Anthropic y si se confirma la refutación de la ETH que anunció OpenAI.

## HECHO

- [x] **F0 · Entorno** (2026-12-08): Python 3.12 con dimod y Qiskit en un solo `.venv`; 9 scripts de D-Wave y Bell, Max-Cut y TSP en simulación ideal y con ruido.
- [x] **F1 · Unidades 0–6** (2026-12-08): vídeo, mapa «un problema, tres máquinas», tablas 2.1 y 2.2 y explicaciones del manual de IBM; espejo en `md/`.
- [x] **F2 · Fujitsu** (2026-12-08): unidad 7 en la web y en `md/` (chip clásico, A/B en DADK al lado de dimod, ejecución real con VPN → SSH → Slurm); figura propia `img/dwave-vs-fujitsu-flujo.svg` en lugar de la infografía hecha con IA; código DADK de referencia en `practicas/fujitsu/`; términos nuevos en el glosario.
- [x] **README en la raíz** (2026-12-08): movido desde `md/` para que GitHub lo muestre al entrar.
- [x] **F3 · Scripts IBM unificados** (2026-12-08): `practicas/ibm/comun/qubo.py` (`qubo_a_pauli`, `circuito_qaoa` con `qaoa_ansatz` y autocomprobación); `practicas/ibm/beneficio_qaoa/` (A/B: 83 % ideal y con ruido frente al 25 % al azar); Max-Cut parte del QUBO de dimod con el mismo resultado (41,5 % ideal); envío al equipo compartido en `comun/ejecucion.py`.
- [x] **Ampliaciones de teoría** (2026-12-08): animaciones propias de esfera de Bloch y entrelazamiento (U1); memoria y átomos en 1.6; ventaja cuántica (U1 y U7); Shor y Grover en dos diapositivas con tiempos de RSA-2048 y AES; ciberseguridad cuántica en U2 (QKD frente a Diffie-Hellman, BB84 con su animación y criptografía post-cuántica); glosario ampliado.
- [x] **F4 · Unidades 8–11** (2026-12-08): tres idiomas, puertas y Bell, QAOA e IBM real en la web y en `md/` (08–11). Simuladores nuevos: traductor QUBO → Ising → Pauli (8.4), circuitos de 2 qubits (9.2), ruedas γ/β con paisaje y bucle híbrido (10.2), calculadora de cuota (11.4) y Grover paso a paso (1.7c), comprobados contra Qiskit. `comun/comprobar_conexion.py`. Glosario con apartado F (IBM). Plan de simulaciones en PLANIFICACION §11.
- [x] **Títulos con plataforma y modo** (2026-12-08): unidades 3–11 llevan en el índice, en los `md/` y en cada diapositiva una etiqueta como *D-Wave.dimod · simulación*, *Fujitsu.DADK · solo explicación* o *IBM.QAOA · simulación y real*.
- [x] **F4b · Simuladores nuevos** (2026-12-08): túnel con bolita en 1.10, cadenas de qubits en D-Wave (3.8b), penalización P (4.5b), Digital Annealer frente a recocido (7.1b), ruido en Bell (9.3b), Max-Cut interactivo (10.4b) y SWAP animado (11.3). Se descartan Bloch y BB84 propios: ya están las animaciones externas.
- [x] **IA frente a la criptografía post-cuántica** (2026-12-08): diapositiva 2.7d y apartado 2.6.3 de `md/02`. Explica el anuncio de Anthropic (ataque teórico a los retículos de ML-KEM y ML-DSA, ninguna clave rota), el rumor falso sobre RSA-2048 que movió la bolsa y la recomendación de seguir migrando con esquemas híbridos y cripto-agilidad.
- [x] **Imagen de Fujitsu** (2026-12-08): la foto `fujitsu-dau-chip.jpg` se sustituye por un esquema propio, `img/fujitsu-da-esquema.svg` (U2), y se borra del repositorio.
- [x] **Ventaja cuántica, estado a finales de 2026** (2026-12-08): en U1 (1.1), U2 (hoja de ruta de IBM) y el glosario. Hay anuncios de ventaja verificada en tareas de laboratorio (IBM y la Universidad de Chicago, julio de 2026, todavía en revisión), pero ninguno en optimización.
- [x] **F5 · Notebooks** (2026-12-08): `practicas/dwave/` (P0 y ejercicios 1–6), `beneficio_qaoa.ipynb` (P1), `maxcut_qaoa.ipynb` con `comun/qubo.py` y `practicas/00_comparativa/un_problema_tres_maquinas.ipynb`. Todos ejecutados en simulación.
- [x] **F7 · Glosario, fuentes y declaración de IA** (2026-12-08): glosario unificado en la web y en `md/13`, diapositiva «Fuentes, créditos y declaración de uso de IA», sección de licencia en el README y `DECLARACION_IA.md`.
