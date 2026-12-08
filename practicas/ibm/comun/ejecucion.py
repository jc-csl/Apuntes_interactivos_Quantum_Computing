"""Utilidades compartidas por los ejercicios (hello_world, tsp...).

* Parámetros en un archivo externo `parametros.txt` con el formato
      VARIABLE = valor        # mín | máx | normal | explicación
  validados por tipo y rango.
* Una carpeta por ejecución: `ejecuciones/AAAA-MM-DD_HH-MM-SS_.../`.
* `salida.txt`: copia en texto plano de todo lo que se imprime en pantalla.
* Lectura de las credenciales de IBM desde `.env`.
"""

from __future__ import annotations

import difflib
import getpass
import os
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

RAIZ_PROYECTO = Path(__file__).resolve().parents[3]  # comun → ibm → practicas → raíz del repo (allí está .env)


# -----------------------------------------------------------------------------
# Parámetros
# -----------------------------------------------------------------------------
@dataclass
class Parametro:
    """Una variable configurable: valor normal (por defecto), rango u opciones y ayuda."""

    nombre: str
    defecto: object
    minimo: float | None = None
    maximo: float | None = None
    opciones: tuple | None = None
    ayuda: str = ""
    seccion: str | None = None  # si no es None, se escribe una cabecera antes
    equivalencia: object = None  # función valor -> texto, p. ej. 4 -> "9 qubits"

    def tipo(self):
        return type(self.defecto) if self.defecto is not None else str

    def rango(self) -> str:
        if isinstance(self.defecto, bool):
            return f"opciones: True, False | normal: {self.defecto}"
        if self.opciones:
            return f"opciones: {', '.join(self.opciones)} | normal: {self.defecto}"
        if self.minimo is not None:
            eq = (lambda v: f" ({self.equivalencia(v)})") if self.equivalencia else (lambda v: "")
            return (f"mín: {self.minimo}{eq(self.minimo)} | máx: {self.maximo}{eq(self.maximo)} | "
                    f"normal: {self.defecto}{eq(self.defecto)}")
        return f"{'texto o None' if self.defecto is None else 'texto'} | normal: {self.defecto}"

    def convertir(self, texto: str):
        """Texto del archivo -> valor del tipo del parámetro, validado."""
        t = texto.strip().strip("\"'")
        if t.lower() in ("none", "ninguno", ""):
            if self.defecto is None:
                return None
            raise ValueError(f"{self.nombre} no admite None ({self.rango()})")
        tipo = self.tipo()
        if tipo is bool:
            if t.lower() in ("true", "si", "sí", "1", "yes"):
                return True
            if t.lower() in ("false", "no", "0"):
                return False
            raise ValueError(f"{self.nombre} debe ser True o False")
        if tipo in (int, float):
            try:
                numero = float(t)
                if tipo is int and not numero.is_integer():
                    raise ValueError
                valor = tipo(numero)
            except ValueError:
                raise ValueError(f"{self.nombre} = {t} no es un número válido ({self.rango()})") from None
            if not self.minimo <= valor <= self.maximo:
                raise ValueError(f"{self.nombre} = {valor} fuera de rango ({self.rango()})")
            return valor
        if self.opciones and t not in self.opciones:
            raise ValueError(f"{self.nombre} = {t} no válido ({self.rango()})")
        return t


def formatear(valor) -> str:
    return "None" if valor is None else str(valor)


class Configuracion:
    """Lee, valida y escribe archivos de parámetros de un ejercicio."""

    def __init__(self, parametros: list[Parametro], archivo: Path, cabecera: list[str]):
        self.parametros = parametros
        self.por_nombre = {p.nombre: p for p in parametros}
        self.archivo = archivo
        self.cabecera = cabecera
        self.valores = SimpleNamespace(**{p.nombre: p.defecto for p in parametros})
        self.archivo_leido: Path | None = None

    def asignar(self, valores: dict, nombre: str, texto: str, origen: str) -> None:
        nombre = nombre.strip().upper()
        if nombre not in self.por_nombre:
            parecido = difflib.get_close_matches(nombre, self.por_nombre, n=1)
            pista = f" ¿Querías decir {parecido[0]}?" if parecido else ""
            raise SystemExit(f"{origen}: variable desconocida '{nombre}'.{pista}")
        try:
            valores[nombre] = self.por_nombre[nombre].convertir(texto)
        except ValueError as error:
            raise SystemExit(f"{origen}: {error}") from None

    def leer(self, ruta: Path) -> dict:
        valores = {}
        for numero, linea in enumerate(ruta.read_text(encoding="utf-8").splitlines(), start=1):
            contenido = linea.split("#", 1)[0].strip()
            if not contenido:
                continue
            if "=" not in contenido:
                raise SystemExit(f"{ruta.name}, línea {numero}: se esperaba 'VARIABLE = valor'")
            nombre, texto = contenido.split("=", 1)
            self.asignar(valores, nombre, texto, f"{ruta.name}, línea {numero}")
        return valores

    def escribir(self, ruta: Path, valores: dict, cabecera: list[str] | None = None) -> None:
        """Archivo 'VARIABLE = valor   # rango | ayuda' (formato de parametros.txt)."""
        lineas = [f"# {t}" if t else "#" for t in (self.cabecera if cabecera is None else cabecera)]
        for p in self.parametros:
            if p.seccion:
                lineas += ["", f"# ---------------- {p.seccion} ----------------"]
            izquierda = f"{p.nombre} = {formatear(valores[p.nombre])}"
            lineas.append(f"{izquierda:<36}# {p.rango()} | {p.ayuda}")
        ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")

    def cargar(self, archivo_alternativo: str | None, cambios: dict[str, object],
               expresiones: list[str] | None) -> SimpleNamespace:
        """Valores por defecto <- parametros.txt (o --config) <- línea de comandos."""
        ruta = Path(archivo_alternativo) if archivo_alternativo else self.archivo
        valores = {p.nombre: p.defecto for p in self.parametros}
        if ruta.exists():
            valores |= self.leer(ruta)
        elif archivo_alternativo:
            raise SystemExit(f"No existe el archivo de parámetros {ruta}")
        else:
            self.escribir(ruta, valores)
            print(f"Creado {relativa(ruta)} con los valores por defecto.")
        for nombre, valor in cambios.items():
            if valor is not None:
                self.asignar(valores, nombre, str(valor), "línea de comandos")
        for expresion in expresiones or []:
            if "=" not in expresion:
                raise SystemExit(f"--set necesita VARIABLE=valor (recibido '{expresion}')")
            nombre, texto = expresion.split("=", 1)
            self.asignar(valores, nombre, texto, "--set")
        self.valores.__dict__.update(valores)
        self.archivo_leido = ruta
        return self.valores

    def guardar_utilizadas(self, carpeta: Path, fecha: datetime, script: str, info: dict) -> None:
        """variables_utilizadas.txt: mismo formato que parametros.txt + datos calculados."""
        cabecera = [
            "VARIABLES UTILIZADAS EN ESTA EJECUCIÓN",
            f"Fecha y hora: {fecha:%Y-%m-%d %H:%M:%S}",
            f"Archivo de parámetros leído: {relativa(self.archivo_leido)}",
            f"Orden ejecutada: python {' '.join([script, *sys.argv[1:]])}",
            "",
            "Para repetir exactamente esta ejecución:",
            f"  python {script} --config {relativa(carpeta)}/variables_utilizadas.txt",
        ]
        ruta = carpeta / "variables_utilizadas.txt"
        self.escribir(ruta, vars(self.valores), cabecera)
        if info:
            with open(ruta, "a", encoding="utf-8") as f:
                f.write("\n# ---------------- DATOS CALCULADOS (solo informativos) ----------------\n")
                for clave, valor in info.items():
                    f.write(f"# {clave}: {valor}\n")


# -----------------------------------------------------------------------------
# Carpeta de ejecución y salida en texto
# -----------------------------------------------------------------------------
def relativa(ruta) -> str:
    """Ruta respecto a la carpeta del proyecto, para no depender del ordenador."""
    if ruta is None:
        return "-"
    try:
        return Path(ruta).resolve().relative_to(RAIZ_PROYECTO).as_posix()
    except ValueError:
        return Path(ruta).as_posix()


def crear_carpeta_ejecucion(base: Path, sufijo: str, fecha: datetime) -> Path:
    carpeta = base / f"{fecha:%Y-%m-%d_%H-%M-%S}_{sufijo}"
    carpeta.mkdir(parents=True, exist_ok=False)
    return carpeta


class Registro:
    """Escribe todo lo que se imprime en pantalla también en un archivo (salida.txt)."""

    def __init__(self, archivo: Path):
        self.archivo = open(archivo, "w", encoding="utf-8")
        self.consola = sys.stdout

    def write(self, texto: str) -> None:
        self.consola.write(texto)
        self.archivo.write(texto)
        self.archivo.flush()

    def flush(self) -> None:
        self.consola.flush()
        self.archivo.flush()

    def __getattr__(self, nombre):  # encoding, isatty... como la consola
        return getattr(self.consola, nombre)

    def __enter__(self):
        sys.stdout = self
        return self

    def __exit__(self, *_):
        sys.stdout = self.consola
        self.archivo.close()


def duracion(segundos: float) -> str:
    """12.3 -> '12 s'; 754 -> '12 min 34 s'."""
    segundos = max(0, int(round(segundos)))
    if segundos < 60:
        return f"{segundos} s"
    horas, resto = divmod(segundos, 3600)
    minutos, segundos = divmod(resto, 60)
    return f"{horas} h {minutos:02d} min" if horas else f"{minutos} min {segundos:02d} s"


class Progreso:
    """Línea de estado que se reescribe en el mismo sitio de la terminal.

    Solo se muestra en la consola (no se copia en salida.txt) y solo si es una terminal
    interactiva. Se actualiza como mucho una vez por `intervalo` segundos.
    """

    def __init__(self, intervalo: float = 1.0):
        self.consola = getattr(sys.stdout, "consola", sys.stdout)
        try:
            self.activo = self.consola.isatty()
        except Exception:
            self.activo = False
        self.intervalo = intervalo
        self.ultimo = 0.0
        self.ancho = 0

    def mostrar(self, texto: str, forzar: bool = False) -> None:
        import time as _time

        ahora = _time.monotonic()
        if not self.activo or (not forzar and ahora - self.ultimo < self.intervalo):
            return
        self.ultimo = ahora
        self.ancho = max(self.ancho, len(texto))
        self.consola.write("\r" + texto.ljust(self.ancho))
        self.consola.flush()

    def terminar(self) -> None:
        if self.activo and self.ancho:
            self.consola.write("\r" + " " * self.ancho + "\r")
            self.consola.flush()
            self.ancho = 0


def esperar_resultado(job, descripcion: str = "trabajo"):
    """Esperar un trabajo mostrando su estado y el tiempo transcurrido en una sola línea."""
    import time as _time

    progreso = Progreso(intervalo=1.0)
    inicio = _time.monotonic()
    try:
        while not job.done():
            try:
                estado = str(job.status()).split(".")[-1]
            except Exception:
                estado = "?"
            nombres = {"QUEUED": "en cola", "INITIALIZING": "iniciando", "RUNNING": "ejecutándose",
                       "VALIDATING": "validando"}
            progreso.mostrar(f"  Esperando {descripcion}: {nombres.get(estado, estado)} · "
                             f"{duracion(_time.monotonic() - inicio)} transcurridos", forzar=True)
            _time.sleep(2)
    finally:
        progreso.terminar()
    return job.result()


def ejecutar_registrando(funcion, carpeta: Path) -> None:
    """Ejecutar `funcion()` copiando la salida en salida.txt, también si falla."""
    with Registro(carpeta / "salida.txt"):
        try:
            funcion()
        except SystemExit as salida:
            if isinstance(salida.code, str):
                print(f"\nEJECUCIÓN DETENIDA: {salida.code}")
                raise SystemExit(1) from None
            raise
        except KeyboardInterrupt:
            print("\nEJECUCIÓN INTERRUMPIDA con Ctrl+C. Si ya se había enviado un trabajo a IBM, "
                  "sigue en la plataforma con el ID mostrado.")
            raise SystemExit(130) from None
        except Exception as error:
            print(f"\nERROR: {type(error).__name__}: {error}")
            raise


def seccion(titulo: str) -> None:
    print()
    print(titulo)
    print("-" * len(titulo))


# -----------------------------------------------------------------------------
# IBM Quantum
# -----------------------------------------------------------------------------
def conectar_ibm():
    """QiskitRuntimeService con IBM_QUANTUM_API_KEY e IBM_QUANTUM_CRN de .env."""
    from dotenv import load_dotenv
    from qiskit_ibm_runtime import QiskitRuntimeService

    # Las variables ya definidas en la terminal tienen prioridad sobre el archivo.
    load_dotenv(RAIZ_PROYECTO / ".env", override=False)
    token = os.environ.get("IBM_QUANTUM_API_KEY") or getpass.getpass("API key de IBM (no se mostrará): ")
    crn = os.environ.get("IBM_QUANTUM_CRN") or input("CRN de la instancia: ").strip()
    if not token.strip() or not crn:
        raise SystemExit("La API key y el CRN son obligatorios. Crea .env a partir de .env.example.")
    if token.startswith("CAMBIAR") or crn.startswith("CAMBIAR"):
        raise SystemExit("Tu .env aún tiene los valores CAMBIAR_... de la plantilla: escribe tu API key y tu CRN.\n"
                         "  Profesor: Copy-Item ..\\quantumibm_api_key\\.env.example .env")
    import re

    if re.fullmatch(r"ApiKey-[0-9a-fA-F-]{36}", token.strip()):
        raise SystemExit(
            "IBM_QUANTUM_API_KEY contiene el ID de la clave (ApiKey-...), no la clave secreta.\n"
            "  Crea una clave nueva en https://cloud.ibm.com/iam/apikeys (Crear), copia el valor que se\n"
            "  muestra UNA sola vez (unos 44 caracteres) y pégalo en .env después de IBM_QUANTUM_API_KEY=")
    try:
        return QiskitRuntimeService(token=token, instance=crn)
    except Exception as error:
        texto = str(error)
        if "API key could not be found" in texto or "valid API token" in texto:
            raise SystemExit("IBM no reconoce la API key de .env (¿revocada, incompleta o es el ID de la clave?).\n"
                             "  Crea una nueva en https://cloud.ibm.com/iam/apikeys y pégala en .env.") from None
        if "instance" in texto.lower() and "crn" in texto.lower():
            raise SystemExit(f"El CRN de .env no corresponde a una instancia accesible con esa clave: {texto}") from None
        raise


def elegir_backend(servicio, n_qubits: int, nombre: str | None):
    """El equipo indicado o, si es None, el menos ocupado con qubits suficientes."""
    if nombre:
        try:
            return servicio.backend(nombre)
        except Exception as error:  # nombre inexistente o sin acceso desde la instancia
            disponibles = [b.name for b in servicio.backends(simulator=False)]
            raise SystemExit(f"No se puede usar '{nombre}': {error}. Equipos accesibles: {disponibles}")
    return servicio.least_busy(simulator=False, operational=True, min_num_qubits=n_qubits)


def confirmar(mensaje: str, activo: bool) -> None:
    if activo and input(f"{mensaje} ¿Continuar? [s/N]: ").strip().lower() not in ("s", "si", "sí"):
        raise SystemExit("Envío cancelado por el usuario.")


def tiempos_trabajo(job, segundos_espera: float) -> dict:
    """ID, tiempo de espera local, tiempo en cola, tiempo cuántico facturado y marcas de IBM."""
    tiempos = {"id": job.job_id(), "espera_s": segundos_espera, "qpu_s": None, "cola_s": None,
               "creado": None, "inicio": None, "fin": None}
    try:
        import time as _time

        # IBM consolida el uso unos segundos después de terminar: se reintenta brevemente.
        for _ in range(10):
            metricas = job.metrics()
            uso = metricas.get("usage", {}) or {}
            if uso.get("status") == "complete" or uso.get("quantum_seconds"):
                break
            _time.sleep(3)
        tiempos["qpu_s"] = uso.get("quantum_seconds", job.usage())
        marcas = metricas.get("timestamps", {})
        leer = lambda t: datetime.fromisoformat(t.replace("Z", "+00:00")) if t else None  # noqa: E731
        tiempos["creado"], tiempos["inicio"], tiempos["fin"] = (
            leer(marcas.get("created")), leer(marcas.get("running")), leer(marcas.get("finished")))
        if tiempos["creado"] and tiempos["inicio"]:
            tiempos["cola_s"] = (tiempos["inicio"] - tiempos["creado"]).total_seconds()
    except Exception:  # el modo local (equipo falso) no ofrece métricas
        pass
    return tiempos


# -----------------------------------------------------------------------------
# Carpetas por tipo de ejecución y ficha del ordenador cuántico
# -----------------------------------------------------------------------------
def carpeta_tipo(base: Path, modo: str) -> Path:
    """ejecuciones/real_quantum para MODO = ibm; ejecuciones/simulacion para el resto."""
    return base / ("real_quantum" if modo == "ibm" else "simulacion")


def _mediana(valores) -> float | None:
    valores = sorted(v for v in valores if v is not None)
    return valores[len(valores) // 2] if valores else None


def trabajos_pendientes(backend) -> int | None:
    """Trabajos en cola del equipo en este momento (None si no se sabe, p. ej. equipo falso)."""
    try:
        return int(backend.status().pending_jobs)
    except Exception:
        return None


def describir_equipo(backend, isa=None, pendientes_al_enviar: int | None = None) -> dict:
    """Datos del ordenador cuántico (y del circuito transpilado para él) que interesa guardar."""
    datos: dict = {"Equipo": backend.name, "Qubits del procesador": backend.num_qubits}
    try:
        tipo = backend.configuration().processor_type or {}
        datos["Procesador"] = f"{tipo.get('family', '?')} r{tipo.get('revision', '?')}".strip()
    except Exception:
        pass
    crn = getattr(backend, "_instance", None)
    if crn:
        partes = str(crn).split(":")
        if len(partes) > 5 and partes[5]:
            datos["Región"] = partes[5]
        servicio = getattr(backend, "_service", None) or getattr(backend, "service", None)
        try:
            for instancia in servicio.instances():
                if instancia.get("crn") == crn:
                    datos["Instancia"] = f"{instancia.get('name', '?')} (plan {instancia.get('plan', '?')})"
        except Exception:
            pass
    if getattr(backend, "backend_version", None):
        datos["Versión del equipo"] = backend.backend_version
    if pendientes_al_enviar is not None:
        datos["Trabajos en cola del equipo al enviar"] = pendientes_al_enviar
    try:
        target = backend.target
        datos["Puertas nativas"] = ", ".join(sorted(n for n in target.operation_names
                                                   if n not in ("delay", "measure", "reset", "if_else",
                                                                "for_loop", "while_loop", "switch_case")))
        for nombre in ("cz", "ecr", "cx"):
            if nombre in target.operation_names:
                errores = [p.error for p in target[nombre].values() if p is not None]
                mediana = _mediana(errores)
                if mediana is not None:
                    datos[f"Error mediano de la puerta {nombre.upper()} (2 qubits)"] = f"{mediana:.2e}"
                break
        if "measure" in target.operation_names:
            mediana = _mediana(p.error for p in target["measure"].values() if p is not None)
            if mediana is not None:
                datos["Error mediano de lectura"] = f"{mediana:.2e}"
        props = target.qubit_properties or []
        t1 = _mediana(getattr(q, "t1", None) for q in props if q is not None)
        t2 = _mediana(getattr(q, "t2", None) for q in props if q is not None)
        if t1:
            datos["T1 mediano (µs)"] = f"{t1 * 1e6:.0f}"
        if t2:
            datos["T2 mediano (µs)"] = f"{t2 * 1e6:.0f}"
    except Exception:
        pass
    if isa is not None:
        try:
            fisicos = isa.layout.final_index_layout()
            datos["Qubits físicos usados"] = ", ".join(str(q) for q in fisicos)
        except Exception:
            pass
        datos["Circuito transpilado: profundidad"] = isa.depth()
        datos["Circuito transpilado: puertas de 2 qubits"] = sum(
            1 for inst in isa.data if inst.operation.num_qubits == 2)
        datos["Circuito transpilado: puertas totales"] = sum(isa.count_ops().values())
    return datos


def fidelidad_estimada(isa, backend) -> float | None:
    """Producto de (1 - error) de cada puerta y medida del circuito transpilado.

    Es la probabilidad aproximada de que el circuito se ejecute sin ningún error.
    Estimación pesimista pero útil para comparar tamaños.
    """
    try:
        target = backend.target
        fidelidad = 1.0
        for inst in isa.data:
            nombre = inst.operation.name
            if nombre in ("barrier", "delay") or nombre not in target.operation_names:
                continue
            qubits = tuple(isa.find_bit(q).index for q in inst.qubits)
            propiedades = target[nombre].get(qubits)
            if propiedades is not None and propiedades.error:
                fidelidad *= 1 - propiedades.error
        return fidelidad
    except Exception:
        return None


def guardar_equipo(carpeta: Path, equipo: dict, trabajos: list[dict], extra: dict | None = None) -> None:
    """equipo_cuantico.txt: en qué ordenador se ejecutó y cómo fue cada trabajo."""
    fmt = lambda v: "-" if v is None else (f"{v:%Y-%m-%d %H:%M:%S} UTC" if isinstance(v, datetime) else v)  # noqa: E731
    lineas = ["ORDENADOR CUÁNTICO UTILIZADO", "", *(f"{k}: {v}" for k, v in equipo.items())]
    if extra:
        lineas += ["", "OPCIONES DE EJECUCIÓN", "", *(f"{k}: {v}" for k, v in extra.items())]
    lineas += ["", "TRABAJOS ENVIADOS", ""]
    for i, t in enumerate(trabajos, start=1):
        lineas += [f"Trabajo {i}: {t['id']}",
                   f"  Creado: {fmt(t['creado'])}   Inicio: {fmt(t['inicio'])}   Fin: {fmt(t['fin'])}",
                   f"  Tiempo en cola: {fmt(None if t['cola_s'] is None else round(t['cola_s'], 1))} s   "
                   f"Tiempo cuántico facturado: {fmt(t['qpu_s'])} s   "
                   f"Espera total en este ordenador: {t['espera_s']:.1f} s"]
    total = sum(t["qpu_s"] or 0 for t in trabajos)
    lineas += ["", f"Tiempo cuántico total facturado: {total} s en {len(trabajos)} trabajo(s)"]
    (carpeta / "equipo_cuantico.txt").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def seccion_equipo_md(carpeta: Path, real: bool) -> list[str]:
    """Apartado de resumen.md con el ordenador usado, leído de equipo_cuantico.txt."""
    archivo = carpeta / "equipo_cuantico.txt"
    if not archivo.exists():
        return []
    lineas = archivo.read_text(encoding="utf-8").splitlines()
    datos, trabajos, total = [], [], None
    bloque = None
    for linea in lineas:
        if linea in ("ORDENADOR CUÁNTICO UTILIZADO", "OPCIONES DE EJECUCIÓN", "TRABAJOS ENVIADOS"):
            bloque = linea
        elif linea.startswith("Tiempo cuántico total facturado"):
            total = linea.split(":", 1)[1].strip()
        elif bloque == "ORDENADOR CUÁNTICO UTILIZADO" and ": " in linea:
            clave, valor = linea.rsplit(": ", 1)
            if not clave.startswith("Instancia") or not valor.startswith("crn:"):
                datos.append((clave, valor))
        elif bloque == "TRABAJOS ENVIADOS" and linea.startswith("Trabajo "):
            trabajos.append(linea.split(": ", 1)[1])
        elif bloque == "TRABAJOS ENVIADOS" and "Tiempo en cola" in linea and trabajos:
            trabajos[-1] += " · " + " · ".join(p.strip() for p in linea.strip().split("   ") if p.strip())
    importantes = ("Equipo", "Procesador", "Qubits del procesador", "Región", "Instancia",
                   "Trabajos en cola del equipo al enviar", "Qubits físicos usados",
                   "Circuito transpilado: puertas de 2 qubits", "Error mediano de la puerta CZ (2 qubits)",
                   "Error mediano de lectura", "T1 mediano (µs)", "T2 mediano (µs)")
    filas = [f"| {c} | {v} |" for c, v in datos if c in importantes]
    for i, t in enumerate(trabajos, start=1):
        partes = {}
        for parte in t.split(" · ")[1:]:
            if ":" in parte:
                c, v = parte.split(":", 1)
                partes[c.strip()] = v.strip()
        etiqueta = f"Trabajo {i}" if len(trabajos) > 1 else "Trabajo"
        filas.append(f"| {etiqueta} | `{t.split(' · ')[0]}` · en cola {partes.get('Tiempo en cola', '-')} · "
                     f"tiempo cuántico facturado {partes.get('Tiempo cuántico facturado', '-')} |")
    if total:
        filas.append(f"| Tiempo cuántico total facturado | {total} |")
    titulo = "## Ordenador cuántico utilizado" if real else "## Equipo simulado (modelo de ruido, sin coste)"
    return [titulo, "", "| | |", "|---|---|", *filas, ""]


def imprimir_equipo(equipo: dict) -> None:
    for clave, valor in equipo.items():
        print(f"{clave}: {valor}")


# -----------------------------------------------------------------------------
# Ejecución de un circuito en un equipo (real o simulado con ruido)
# -----------------------------------------------------------------------------
def obtener_backend(cfg, n_qubits: int):
    """MODO ibm: el ordenador real; si no, el equipo falso BACKEND_FALSO (simulación con su ruido)."""
    if cfg.MODO == "ibm":
        return elegir_backend(conectar_ibm(), n_qubits, cfg.NOMBRE_BACKEND)
    from qiskit_ibm_runtime import fake_provider

    return getattr(fake_provider, cfg.BACKEND_FALSO)()


def ejecutar_en_backend(backend, carpeta: Path, qc, cfg, info: dict, opciones: dict) -> dict:
    """Transpilar para el equipo, enviar un trabajo Sampler y guardar la ficha del equipo.

    `cfg` necesita MODO, NIVEL_TRANSPILACION, SEMILLA, SHOTS y CONFIRMAR_ENVIO.
    `opciones` se añade a equipo_cuantico.txt (grafo, capas...). Devuelve los conteos.
    """
    import time as _time

    from qiskit.transpiler import generate_preset_pass_manager
    from qiskit_ibm_runtime import SamplerV2

    real = cfg.MODO == "ibm"
    info["equipo"] = backend.name
    print(f"Equipo: {backend.name} ({backend.num_qubits} qubits)"
          + ("  <- ORDENADOR CUÁNTICO REAL" if real else "  <- simulación local con su modelo de ruido"),
          flush=True)
    isa = generate_preset_pass_manager(backend=backend, optimization_level=cfg.NIVEL_TRANSPILACION,
                                       seed_transpiler=cfg.SEMILLA).run(qc)
    dos_q = sum(1 for inst in isa.data if inst.operation.num_qubits == 2)
    print(f"Circuito transpilado (traducido a las puertas del equipo): profundidad {isa.depth()}, "
          f"puertas de 2 qubits: {dos_q}", flush=True)
    fidelidad = fidelidad_estimada(isa, backend)
    if fidelidad is not None:
        info["fidelidad_estimada"] = fidelidad
        print(f"Fidelidad estimada del circuito (sin ningún error): {100 * fidelidad:.1f} %", flush=True)
    if real:
        confirmar(f"Se enviará 1 trabajo de {cfg.SHOTS} shots a {backend.name}.", cfg.CONFIRMAR_ENVIO)

    sampler = SamplerV2(mode=backend)
    sampler.options.default_shots = cfg.SHOTS
    if real:  # mitigación ligera de errores
        sampler.options.dynamical_decoupling.enable = True
        sampler.options.dynamical_decoupling.sequence_type = "XY4"
        sampler.options.twirling.enable_gates = True
    pendientes = trabajos_pendientes(backend)
    inicio = _time.perf_counter()
    job = sampler.run([isa])
    info["id_trabajo"] = job.job_id()
    print(f"Trabajo enviado. ID: {job.job_id()}", flush=True)
    conteos = esperar_resultado(job, "el trabajo")[0].data.meas.get_counts()
    registro = [tiempos_trabajo(job, _time.perf_counter() - inicio)]
    t = registro[0]
    print(f"Espera: {t['espera_s']:.1f} s" + (f", en cola {t['cola_s']:.1f} s" if t["cola_s"] is not None else "")
          + (f", tiempo cuántico facturado {t['qpu_s']} s" if real and t["qpu_s"] is not None else ""))
    if real:
        info["tiempo_cuantico_s"] = t["qpu_s"]
    equipo = describir_equipo(backend, isa, pendientes)
    guardar_equipo(carpeta, equipo, registro, {
        "Shots": cfg.SHOTS, "Nivel de transpilación": cfg.NIVEL_TRANSPILACION,
        "Desacoplamiento dinámico": "XY4" if real else "no (simulación)",
        "Twirling de puertas": "sí" if real else "no (simulación)", **opciones})
    seccion("ORDENADOR CUÁNTICO UTILIZADO" if real else "EQUIPO SIMULADO (modelo de ruido)")
    imprimir_equipo(equipo)
    return conteos
