from collections.abc import Callable
import threading
import tkinter as tk
from tkinter import ttk

from services.importador_banco import sincronizar_banco_popular
from ui.componentes.tarjeta_pdf import TarjetaPdf
from ui.tokens import ESPACIADO, PALETA, Fuentes

OPCIONES_DIAS: dict[str, int] = {
    "Últimos 7 días": 7,
    "Últimos 15 días": 15,
    "Últimos 30 días": 30,
    "Últimos 60 días": 60,
    "Últimos 90 días": 90,
    "Últimos 180 días": 180,
    "Últimos 365 días": 365,
}

METRICAS = (
    ("revisados", "REVISADOS", "tinta_sec"),
    ("importados", "IMPORTADOS", "acento"),
    ("duplicados", "DUPLICADOS", "tinta_sec"),
    ("ignorados", "IGNORADOS", "tinta_tenue"),
)


class PanelBanco(tk.Frame):
    """Pestaña para sincronizar consumos desde correos IMAP sin bloquear la UI."""

    def __init__(
        self,
        parent: tk.Misc,
        fuentes: Fuentes,
        al_sincronizar: Callable[[], None],
    ) -> None:
        super().__init__(parent, bg=PALETA["papel"])
        self.fuentes = fuentes
        self.al_sincronizar = al_sincronizar
        self._sincronizando = False
        self._contadores: dict[str, tk.Label] = {}
        self._construir_interfaz()

    def _construir_interfaz(self) -> None:
        tarjeta = tk.Frame(
            self,
            bg=PALETA["folio"],
            highlightbackground=PALETA["borde_suave"],
            highlightthickness=1,
            padx=ESPACIADO["lg"],
            pady=ESPACIADO["lg"],
        )
        tarjeta.pack(fill="x", pady=(ESPACIADO["md"], 0))

        tk.Label(
            tarjeta,
            text="BANCO POPULAR · IMAP (SOLO LECTURA)",
            bg=PALETA["folio"],
            fg=PALETA["tinta_tenue"],
            font=self.fuentes["etiqueta_meta"],
        ).pack(anchor="w")

        tk.Label(
            tarjeta,
            text="Sincronizar consumos y retiros",
            bg=PALETA["folio"],
            fg=PALETA["tinta"],
            font=self.fuentes["titulo_seccion"],
        ).pack(anchor="w", pady=(2, 4))

        tk.Label(
            tarjeta,
            text=(
                "Lee únicamente los correos aprobados de tu bandeja de entrada "
                "sin marcarlos como leídos. Los movimientos ya registrados se "
                "omiten automáticamente."
            ),
            bg=PALETA["folio"],
            fg=PALETA["tinta_sec"],
            font=self.fuentes["cuerpo"],
            wraplength=680,
            justify="left",
        ).pack(anchor="w", pady=(0, ESPACIADO["md"]))

        fila_accion = tk.Frame(tarjeta, bg=PALETA["folio"])
        fila_accion.pack(fill="x", pady=(0, ESPACIADO["md"]))

        tk.Label(
            fila_accion,
            text="PERÍODO",
            bg=PALETA["folio"],
            fg=PALETA["tinta_tenue"],
            font=self.fuentes["etiqueta_meta"],
        ).pack(side="left", padx=(0, ESPACIADO["sm"]))

        self.combo_dias = ttk.Combobox(
            fila_accion,
            values=list(OPCIONES_DIAS.keys()),
            state="readonly",
            style="Ledger.TCombobox",
            width=18,
        )
        self.combo_dias.current(2)  # Últimos 30 días por defecto
        self.combo_dias.pack(side="left", padx=(0, ESPACIADO["md"]))
        self.combo_dias.bind(
            "<<ComboboxSelected>>", lambda _e: self.combo_dias.selection_clear()
        )

        self.btn_sync = ttk.Button(
            fila_accion,
            text="Sincronizar ahora",
            style="Primario.TButton",
            command=self._iniciar_sincronizacion,
            cursor="hand2",
        )
        self.btn_sync.pack(side="left")

        tk.Frame(tarjeta, bg=PALETA["borde_suave"], height=1).pack(
            fill="x", pady=(0, ESPACIADO["md"])
        )

        self.lbl_estado = tk.Label(
            tarjeta,
            text="Listo para sincronizar.",
            bg=PALETA["folio"],
            fg=PALETA["tinta_tenue"],
            font=self.fuentes["etiqueta"],
        )
        self.lbl_estado.pack(anchor="w", pady=(0, ESPACIADO["md"]))

        fila_metricas = tk.Frame(tarjeta, bg=PALETA["folio"])
        fila_metricas.pack(fill="x")
        for indice, (clave, titulo, color) in enumerate(METRICAS):
            if indice > 0:
                tk.Frame(fila_metricas, bg=PALETA["borde_suave"], width=1).pack(
                    side="left", fill="y", padx=ESPACIADO["lg"]
                )
            bloque = tk.Frame(fila_metricas, bg=PALETA["folio"])
            bloque.pack(side="left", fill="x", expand=True)
            tk.Label(
                bloque, text=titulo, bg=PALETA["folio"],
                fg=PALETA["tinta_tenue"], font=self.fuentes["etiqueta_meta"],
            ).pack(anchor="w")
            lbl = tk.Label(
                bloque, text="—", bg=PALETA["folio"],
                fg=PALETA[color], font=self.fuentes["cifra_hero"],
            )
            lbl.pack(anchor="w", pady=(2, 0))
            self._contadores[clave] = lbl

        self.tarjeta_pdf = TarjetaPdf(
            self,
            fuentes=self.fuentes,
            al_importar=self.al_sincronizar,
        )
        self.tarjeta_pdf.pack(fill="x", pady=(ESPACIADO["md"], 0))

    def _iniciar_sincronizacion(self) -> None:
        if self._sincronizando:
            return
        self._sincronizando = True
        dias = OPCIONES_DIAS[self.combo_dias.get()]
        self.btn_sync.configure(state="disabled", text="Sincronizando...")
        self.lbl_estado.configure(
            text="Conectando con Gmail y leyendo notificaciones...",
            fg=PALETA["tinta_sec"],
        )
        threading.Thread(target=self._ejecutar_en_hilo, args=(dias,), daemon=True).start()

    def _ejecutar_en_hilo(self, dias: int) -> None:
        try:
            resumen = sincronizar_banco_popular(dias=dias)
            self.after(0, self._finalizar_exito, resumen)
        except Exception as error:
            self.after(0, self._finalizar_error, str(error))

    def _finalizar_exito(self, resumen: dict[str, int]) -> None:
        if not self.winfo_exists():
            return
        for clave, lbl in self._contadores.items():
            lbl.configure(text=str(resumen.get(clave, 0)))
        nuevos = resumen.get("importados", 0)
        self.lbl_estado.configure(
            text=f"Sincronización completada. {nuevos} movimiento(s) nuevo(s).",
            fg=PALETA["acento"],
        )
        self.btn_sync.configure(state="normal", text="Sincronizar ahora")
        self._sincronizando = False
        self.al_sincronizar()

    def _finalizar_error(self, mensaje: str) -> None:
        if not self.winfo_exists():
            return
        self.lbl_estado.configure(text=f"Error: {mensaje}", fg=PALETA["peligro"])
        self.btn_sync.configure(state="normal", text="Sincronizar ahora")
        self._sincronizando = False     