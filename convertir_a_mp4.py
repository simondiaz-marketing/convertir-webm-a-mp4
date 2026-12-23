"""Interfaz local para convertir videos a MP4 con FFmpeg."""

import os
import queue
import shutil
import subprocess
import sys
import threading
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

from tkinterdnd2 import DND_FILES, TkinterDnD


EXTENSIONES_VIDEO = (".webm", ".mkv", ".mov", ".avi", ".mp4", ".m4v", ".flv", ".wmv", ".ts")
NOMBRE_LOG_ERRORES = "convertidor-de-video-a-mp4-errores.log"

# Paleta tomada de la identidad visual de Descargador de video.
FONDO = "#111317"
CAMPO = "#1f2430"
BORDE = "#333b4d"
TEXTO = "#f2f4fa"
TENUE = "#9aa2b6"
MORADO = "#7d5fff"
MORADO_CLARO = "#8d72ff"
MORADO_OSCURO = "#6a4bf0"
DESHABILITADO = "#191e28"
VERDE = "#17b67e"
VERDE_TEXTO = "#2fd08a"
ROJO_TEXTO = "#ff6b6b"

_CLAVES_PROGRESO = (
    "frame=", "fps=", "stream_0_0_q=", "bitrate=", "total_size=",
    "out_time_us=", "out_time_ms=", "out_time=", "dup_frames=",
    "drop_frames=", "speed=", "progress=",
)


def ruta_recurso(*partes):
    """Ruta a un recurso empaquetado (assets/...) o del propio proyecto."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base.joinpath(*partes)


def ruta_herramienta(nombre):
    """Busca ffmpeg/ffprobe incluidos junto al ejecutable; si no, usa el PATH."""
    candidatas = []
    if getattr(sys, "frozen", False):
        candidatas.append(Path(sys.executable).resolve().parent / "bin" / nombre)
    candidatas.append(Path(__file__).resolve().parent / "bin" / nombre)
    for candidata in candidatas:
        if candidata.is_file():
            return str(candidata)
    return nombre


def _ffmpeg():
    return ruta_herramienta("ffmpeg.exe")


def _ffprobe():
    return ruta_herramienta("ffprobe.exe")


def _mezclar_color(origen, destino, t):
    """Interpola dos colores hex (#rrggbb); t=0 origen, t=1 destino."""
    t = max(0.0, min(1.0, t))
    a = [int(origen[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(destino[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def aplicar_estilo(raiz):
    """Configura el tema oscuro sobre clam (permite colores en Windows)."""
    estilo = ttk.Style(raiz)
    estilo.theme_use("clam")
    raiz.configure(bg=FONDO)

    estilo.configure(".", background=FONDO, foreground=TEXTO, font=("Segoe UI", 10))
    estilo.configure("TFrame", background=FONDO)
    estilo.configure("TLabel", background=FONDO, foreground=TENUE)
    estilo.configure("Estado.TLabel", background=FONDO, foreground=TENUE)
    estilo.configure("EstadoOk.TLabel", background=FONDO, foreground=VERDE_TEXTO)
    estilo.configure("EstadoError.TLabel", background=FONDO, foreground=ROJO_TEXTO)
    estilo.configure("Pie.TLabel", background=FONDO, foreground="#5f677a", font=("Segoe UI", 8))

    estilo.configure(
        "TEntry",
        fieldbackground=CAMPO,
        foreground=TEXTO,
        insertcolor=TEXTO,
        bordercolor=BORDE,
        lightcolor=BORDE,
        darkcolor=BORDE,
        padding=(8, 7),
    )
    estilo.map(
        "TEntry",
        fieldbackground=[("disabled", DESHABILITADO), ("readonly", CAMPO)],
        foreground=[("disabled", TENUE), ("readonly", TEXTO)],
    )

    estilo.configure(
        "Descargar.TButton",
        background=MORADO,
        foreground="#ffffff",
        font=("Segoe UI", 11, "bold"),
        borderwidth=0,
        focusthickness=0,
        padding=(10, 10),
        relief="flat",
        anchor="center",
    )
    estilo.map(
        "Descargar.TButton",
        background=[
            ("disabled", "#3b3557"),
            ("pressed", MORADO_OSCURO),
            ("active", MORADO_CLARO),
        ],
        foreground=[("disabled", "#a39cc4")],
    )

    estilo.configure(
        "Secundario.TButton",
        background=CAMPO,
        foreground=TEXTO,
        bordercolor=BORDE,
        lightcolor=CAMPO,
        darkcolor=CAMPO,
        padding=(14, 7),
        relief="flat",
    )
    estilo.map(
        "Secundario.TButton",
        background=[
            ("disabled", "#1b202c"),
            ("pressed", "#252b3a"),
            ("active", "#2a3142"),
        ],
        foreground=[("disabled", "#737b90")],
        bordercolor=[("disabled", "#2b3242")],
    )

    estilo.configure(
        "Verde.Horizontal.TProgressbar",
        troughcolor=CAMPO,
        background=VERDE,
        darkcolor=VERDE,
        lightcolor=VERDE,
        bordercolor=FONDO,
        thickness=18,
        borderwidth=0,
    )

    estilo.configure(
        "Treeview",
        background=CAMPO,
        fieldbackground=CAMPO,
        foreground=TEXTO,
        bordercolor=BORDE,
        lightcolor=BORDE,
        darkcolor=BORDE,
        rowheight=24,
        borderwidth=0,
    )
    estilo.map(
        "Treeview",
        background=[("selected", MORADO)],
        foreground=[("selected", "#ffffff")],
    )
    estilo.configure(
        "Treeview.Heading",
        background=FONDO,
        foreground=TENUE,
        relief="flat",
        bordercolor=FONDO,
        lightcolor=FONDO,
        darkcolor=FONDO,
        font=("Segoe UI", 9),
    )
    estilo.map(
        "Treeview.Heading",
        background=[("active", CAMPO)],
        foreground=[("active", TEXTO)],
    )
    return estilo


def _segundos_de_tiempo(texto):
    """Convierte HH:MM:SS.ffffff en segundos; devuelve None si no es válido."""
    try:
        horas, minutos, segundos = texto.split(":")
        return int(horas) * 3600 + int(minutos) * 60 + float(segundos)
    except (AttributeError, ValueError):
        return None


def duracion(ruta):
    """Obtiene la duración en segundos; devuelve 0 si FFprobe no puede leerla."""
    duraciones = []
    try:
        resultado = subprocess.run(
            [_ffprobe(), "-v", "error", "-show_entries", "format=duration:stream=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", ruta],
            text=True, capture_output=True, check=True, creationflags=subprocess.CREATE_NO_WINDOW,
        )
        for linea in resultado.stdout.splitlines():
            linea = linea.strip()
            if linea and linea.upper() != "N/A":
                try:
                    duraciones.append(float(linea))
                except ValueError:
                    pass
    except (OSError, subprocess.CalledProcessError, ValueError):
        pass

    # Algunos WebM tienen una duración de contenedor incorrecta (por ejemplo,
    # 3 s para un video de 3 min). Se calcula también desde los paquetes de video.
    try:
        resultado = subprocess.run(
            [_ffprobe(), "-v", "error", "-select_streams", "v:0",
             "-show_entries", "packet=pts_time,duration_time",
             "-of", "csv=p=0", ruta],
            text=True, capture_output=True, check=True, creationflags=subprocess.CREATE_NO_WINDOW,
        )
        max_paquete = 0.0
        for linea in resultado.stdout.splitlines():
            partes = linea.strip().split(",")
            if not partes or not partes[0]:
                continue
            try:
                pts = float(partes[0])
            except ValueError:
                continue
            try:
                dur = float(partes[1]) if len(partes) > 1 else 0.0
            except ValueError:
                dur = 0.0
            fin = pts + dur
            if fin > max_paquete:
                max_paquete = fin
        if max_paquete > 0:
            duraciones.append(max_paquete)
    except (OSError, subprocess.CalledProcessError, ValueError):
        pass

    return max(duraciones) if duraciones else 0.0


class Convertidor(TkinterDnD.Tk):
    def __init__(self, archivos_iniciales=()):
        super().__init__()
        self.title("Convertidor de video a MP4")
        self.geometry("860x640")
        self.minsize(740, 620)
        aplicar_estilo(self)
        try:
            self.iconbitmap(str(ruta_recurso("assets", "icon.ico")))
        except tk.TclError:
            pass
        self._anim_boton = None
        self._color_boton = MORADO
        self.cola = []
        self.eventos = queue.Queue()
        self.en_proceso = False
        self.cancelar = threading.Event()
        self.proceso = None
        self._carpeta_destino = None
        self._cerrando = False
        self.protocol("WM_DELETE_WINDOW", self._al_cerrar)
        self._crear_interfaz()
        self.after(100, self._leer_eventos)
        self.agregar_archivos(archivos_iniciales)

    def _crear_interfaz(self):
        marco = ttk.Frame(self, padding=12)
        marco.pack(fill="both", expand=True)
        formatos_admitidos = " · ".join(extension[1:].upper() for extension in EXTENSIONES_VIDEO)
        self.zona = tk.Label(
            marco,
            text=(
                "Arrastrá uno o más videos aquí (o elegí archivos con el botón)\n"
                f"Formatos admitidos: {formatos_admitidos}\n"
                "Salida: MP4 (video H.264 + audio AAC)"
            ),
            bg=CAMPO, fg=TENUE, relief="flat", bd=0, highlightthickness=1,
            highlightbackground=BORDE, highlightcolor=MORADO, padx=12, pady=14,
            font=("Segoe UI", 11), cursor="hand2",
        )
        self.zona.pack(fill="x")
        self.zona.bind("<Enter>", lambda _e: self.zona.configure(bg="#283044"))
        self.zona.bind("<Leave>", lambda _e: self.zona.configure(bg=CAMPO))
        self.zona.drop_target_register(DND_FILES)
        self.zona.dnd_bind("<<Drop>>", self._soltar)

        botones = ttk.Frame(marco)
        botones.pack(fill="x", pady=(10, 6))
        boton_agregar = ttk.Button(
            botones, text="Agregar archivos…", command=self._elegir,
            style="Secundario.TButton", cursor="hand2",
        )
        boton_agregar.pack(side="left")
        boton_quitar = ttk.Button(
            botones, text="Quitar seleccionado", command=self._quitar,
            style="Secundario.TButton", cursor="hand2",
        )
        boton_quitar.pack(side="left", padx=6)
        boton_vaciar = ttk.Button(
            botones, text="Vaciar cola", command=self._vaciar,
            style="Secundario.TButton", cursor="hand2",
        )
        boton_vaciar.pack(side="left")
        self.boton_convertir = ttk.Button(
            botones, text="Convertir cola", command=self._iniciar,
            style="Descargar.TButton", cursor="hand2",
        )
        self.boton_convertir.pack(side="right")
        self.boton_convertir.bind("<Enter>", lambda _e: self._fundir_boton(MORADO_CLARO))
        self.boton_convertir.bind("<Leave>", lambda _e: self._fundir_boton(MORADO))

        carpeta_frame = ttk.Frame(marco)
        carpeta_frame.pack(fill="x", pady=(0, 8))
        ttk.Label(carpeta_frame, text="Carpeta de destino:").pack(side="left")
        self.carpeta_destino_texto = tk.StringVar(
            value="Misma carpeta que el archivo original"
        )
        self.entrada_carpeta = ttk.Entry(
            carpeta_frame, textvariable=self.carpeta_destino_texto, state="readonly"
        )
        self.entrada_carpeta.pack(side="left", fill="x", expand=True, padx=(8, 8))
        boton_carpeta = ttk.Button(
            carpeta_frame, text="Elegir carpeta…", command=self._elegir_carpeta,
            style="Secundario.TButton", cursor="hand2",
        )
        boton_carpeta.pack(side="left")
        boton_original = ttk.Button(
            carpeta_frame, text="Carpeta original", command=self._usar_carpeta_original,
            style="Secundario.TButton", cursor="hand2",
        )
        boton_original.pack(side="left", padx=(6, 0))

        columnas = ("entrada", "salida", "estado")
        self.tabla = ttk.Treeview(marco, columns=columnas, show="headings", selectmode="browse", height=10)
        self.tabla.heading("entrada", text="Archivo original")
        self.tabla.heading("salida", text="Nombre de salida (.mp4)")
        self.tabla.heading("estado", text="Estado")
        self.tabla.column("entrada", width=300)
        self.tabla.column("salida", width=280)
        self.tabla.column("estado", width=130, anchor="center")
        self.tabla.pack(fill="both", expand=True)
        self.tabla.bind("<Double-1>", self._editar_salida)

        ttk.Label(marco, text="Progreso del archivo actual").pack(anchor="w", pady=(10, 0))
        self.progreso_archivo = ttk.Progressbar(
            marco, mode="determinate", maximum=100,
            style="Verde.Horizontal.TProgressbar",
        )
        self.progreso_archivo.pack(fill="x")
        ttk.Label(marco, text="Progreso total de la cola").pack(anchor="w", pady=(7, 0))
        self.progreso_total = ttk.Progressbar(
            marco, mode="determinate", maximum=100,
            style="Verde.Horizontal.TProgressbar",
        )
        self.progreso_total.pack(fill="x")
        self.estado = ttk.Label(
            marco, text="Listo. Doble clic sobre un nombre de salida para modificarlo.",
            style="Estado.TLabel",
        )
        self.estado.pack(anchor="w", pady=(8, 0))

        pie = ttk.Frame(marco)
        pie.pack(fill="x", pady=(6, 0))
        ttk.Label(pie, text="Simón Diaz", style="Pie.TLabel").pack(side="right")

    def _fundir_boton(self, destino, pasos=8):
        """Transición suave del color del botón Convertir cola al pasar el ratón."""
        if self._anim_boton is not None:
            try:
                self.after_cancel(self._anim_boton)
            except tk.TclError:
                pass
            self._anim_boton = None
        origen = self._color_boton
        estilo = ttk.Style(self)

        def paso(i):
            color = _mezclar_color(origen, destino, i / pasos)
            self._color_boton = color
            estilo.configure("Descargar.TButton", background=color)
            if i < pasos:
                self._anim_boton = self.after(18, lambda: paso(i + 1))
            else:
                self._anim_boton = None

        paso(1)

    def _al_cerrar(self):
        """Pide confirmación si hay una conversión en curso antes de salir."""
        if self.en_proceso:
            if not messagebox.askyesno(
                "Salir",
                "Hay una conversión en curso.\n\n¿Querés cancelarla y salir?",
                parent=self,
            ):
                return
            self.cancelar.set()
            if self.proceso is not None:
                try:
                    self.proceso.terminate()
                except OSError:
                    pass
        self._cerrando = True
        self.destroy()

    def _soltar(self, evento):
        self.agregar_archivos(self.tk.splitlist(evento.data))

    def _elegir(self):
        tipos = [
            ("Videos admitidos", " ".join("*" + extension for extension in EXTENSIONES_VIDEO)),
            ("Todos los archivos", "*.*"),
        ]
        self.agregar_archivos(filedialog.askopenfilenames(title="Elegir videos", filetypes=tipos))

    def _elegir_carpeta(self):
        carpeta = filedialog.askdirectory(title="Elegir carpeta de destino", parent=self)
        if carpeta:
            self._carpeta_destino = os.path.abspath(carpeta)
            self.carpeta_destino_texto.set(self._carpeta_destino)

    def _usar_carpeta_original(self):
        self._carpeta_destino = None
        self.carpeta_destino_texto.set("Misma carpeta que el archivo original")

    def agregar_archivos(self, rutas):
        existentes = {item["ruta"] for item in self.cola}
        for ruta in rutas:
            ruta = os.path.abspath(ruta)
            if not os.path.isfile(ruta) or ruta in existentes:
                continue
            nombre, extension = os.path.splitext(os.path.basename(ruta))
            if extension.lower() not in EXTENSIONES_VIDEO:
                continue
            item = {"ruta": ruta, "nombre": nombre, "duracion": duracion(ruta), "estado": "Pendiente"}
            item["id"] = self.tabla.insert("", "end", values=(os.path.basename(ruta), nombre + ".mp4", "Pendiente"))
            self.cola.append(item)
            existentes.add(ruta)

    def _quitar(self):
        seleccion = self.tabla.selection()
        if seleccion and not self.en_proceso:
            ident = seleccion[0]
            self.tabla.delete(ident)
            self.cola = [item for item in self.cola if item["id"] != ident]

    def _vaciar(self):
        if not self.en_proceso:
            self.tabla.delete(*self.tabla.get_children())
            self.cola.clear()

    def _editar_salida(self, evento):
        if self.en_proceso or self.tabla.identify_column(evento.x) != "#2":
            return
        ident = self.tabla.identify_row(evento.y)
        if not ident:
            return
        item = next(x for x in self.cola if x["id"] == ident)
        nombre = simpledialog.askstring("Nombre de salida", "Nombre del MP4 (sin extensión):", initialvalue=item["nombre"], parent=self)
        if nombre is not None:
            nombre = nombre.strip().removesuffix(".mp4").strip()
            if nombre and not any(c in nombre for c in '\\/:*?"<>|'):
                item["nombre"] = nombre
                self.tabla.set(ident, "salida", nombre + ".mp4")
            elif nombre:
                messagebox.showwarning("Nombre no válido", "El nombre contiene caracteres no permitidos en Windows.")

    def _iniciar(self):
        if self.en_proceso:
            return
        if not self.cola:
            messagebox.showinfo("Sin archivos", "Agregá al menos un video a la cola.")
            return
        self.en_proceso, self.cancelar = True, threading.Event()
        self.progreso_archivo["value"] = 0
        self.progreso_total["value"] = 0
        self.estado.configure(text="Iniciando conversión…", style="Estado.TLabel")
        self.boton_convertir.configure(state="disabled")
        threading.Thread(target=self._procesar_cola, daemon=True).start()

    def _procesar_cola(self):
        total = len(self.cola)
        carpeta_destino = self._carpeta_destino
        for indice, item in enumerate(self.cola):
            if self.cancelar.is_set():
                break
            try:
                if carpeta_destino:
                    os.makedirs(carpeta_destino, exist_ok=True)
                    carpeta = carpeta_destino
                else:
                    carpeta = os.path.dirname(item["ruta"])
            except OSError as error:
                self.eventos.put(("estado", item, "Error: no se pudo crear la carpeta"))
                self.eventos.put(("progreso", 0, int((indice + 1) / total * 100)))
                self._registrar_error(item, str(error))
                continue
            ruta_salida = os.path.join(carpeta, item["nombre"] + ".mp4")
            if os.path.normcase(ruta_salida) == os.path.normcase(item["ruta"]):
                self.eventos.put(("estado", item, "Omitido: misma ruta"))
                self.eventos.put(("progreso", 100, int((indice + 1) / total * 100)))
                continue
            if os.path.exists(ruta_salida):
                respuesta = queue.Queue()
                self.eventos.put(("sobrescribir", item, ruta_salida, respuesta))
                if not respuesta.get():
                    self.eventos.put(("estado", item, "Omitido"))
                    self.eventos.put(("progreso", 0, int((indice + 1) / total * 100)))
                    continue
            self.eventos.put(("estado", item, "Convirtiendo…"))
            self.eventos.put(("progreso", 0, int(indice / total * 100)))
            exito, detalle = self._convertir(item, ruta_salida, indice, total)
            if exito:
                self.eventos.put(("estado", item, "Convertido"))
                self.eventos.put(("progreso", 100, int((indice + 1) / total * 100)))
                if os.path.splitext(item["ruta"])[1].lower() != ".mp4":
                    respuesta = queue.Queue()
                    self.eventos.put(("borrar", item, respuesta))
                    if respuesta.get():
                        try:
                            os.remove(item["ruta"])
                            self.eventos.put(("estado", item, "Convertido y original borrado"))
                        except OSError as error:
                            self.eventos.put(("estado", item, "Convertido; no se borró original"))
                            self._registrar_error(item, str(error))
            else:
                self.eventos.put(("estado", item, "Error (ver registro)"))
                self.eventos.put(("progreso", 0, int((indice + 1) / total * 100)))
                self._registrar_error(item, detalle)
        self.eventos.put(("terminado",))

    def _convertir(self, item, salida, indice, total):
        cmd = [
            _ffmpeg(), "-hide_banner", "-nostdin", "-y",
            "-i", item["ruta"],
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart",
            "-progress", "pipe:1", "-nostats", "-loglevel", "error",
            salida,
        ]
        try:
            self.proceso = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            detalles = []
            for linea in self.proceso.stdout:
                if self.cancelar.is_set():
                    self.proceso.terminate()
                    break
                linea = linea.strip()
                if not linea:
                    continue
                if linea.startswith("out_time="):
                    segundos = _segundos_de_tiempo(linea.split("=", 1)[1])
                    if segundos is not None and item["duracion"]:
                        porcentaje = max(0, min(100, int(segundos / item["duracion"] * 100)))
                        self.eventos.put((
                            "progreso",
                            porcentaje,
                            int((indice + porcentaje / 100) / total * 100),
                        ))
                elif not linea.startswith(_CLAVES_PROGRESO):
                    detalles.append(linea)
            self.proceso.wait()
            return self.proceso.returncode == 0, "\n".join(detalles)
        except OSError as error:
            return False, str(error)

    def _registrar_error(self, item, detalle):
        ruta = os.path.join(os.path.dirname(item["ruta"]), NOMBRE_LOG_ERRORES)
        with open(ruta, "a", encoding="utf-8") as archivo:
            archivo.write(f"\n[{datetime.now():%Y-%m-%d %H:%M:%S}] {item['ruta']}\n{detalle}\n")

    def _leer_eventos(self):
        if self._cerrando:
            return
        try:
            while True:
                evento = self.eventos.get_nowait()
                if evento[0] == "estado":
                    _, item, texto = evento
                    self.tabla.set(item["id"], "estado", texto)
                    estilo = "Estado.TLabel"
                    if "Error" in texto or "no se borró" in texto:
                        estilo = "EstadoError.TLabel"
                    elif "Convertido" in texto:
                        estilo = "EstadoOk.TLabel"
                    self.estado.configure(text=texto, style=estilo)
                elif evento[0] == "progreso":
                    self.progreso_archivo["value"], self.progreso_total["value"] = evento[1], evento[2]
                elif evento[0] == "sobrescribir":
                    _, item, salida, respuesta = evento
                    respuesta.put(messagebox.askyesno("Archivo existente", f"Ya existe {os.path.basename(salida)}.\n\n¿Querés reemplazarlo?"))
                elif evento[0] == "borrar":
                    _, item, respuesta = evento
                    respuesta.put(messagebox.askyesno("Borrar original", f"Se creó el MP4 correctamente.\n\n¿Querés borrar el original?\n{os.path.basename(item['ruta'])}"))
                elif evento[0] == "terminado":
                    self.en_proceso = False
                    self.boton_convertir.configure(state="normal")
                    self.estado.configure(text="Cola finalizada.", style="Estado.TLabel")
                    messagebox.showinfo("Conversión finalizada", f"La cola terminó. Los errores, si hubo, están en {NOMBRE_LOG_ERRORES} junto al video.")
        except queue.Empty:
            pass
        if not self._cerrando:
            self.after(100, self._leer_eventos)


def main():
    ffmpeg = _ffmpeg()
    ffprobe = _ffprobe()
    if not (Path(ffmpeg).is_file() or shutil.which(ffmpeg)) or not (Path(ffprobe).is_file() or shutil.which(ffprobe)):
        raiz = tk.Tk(); raiz.withdraw()
        messagebox.showerror("FFmpeg no encontrado", "No se encontró FFmpeg o FFprobe. Reinstalá la aplicación o agregalos al PATH.")
        raiz.destroy()
        return 1
    app = Convertidor(sys.argv[1:])
    app.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
