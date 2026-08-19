from pathlib import Path
from threading import Thread
from tkinter import filedialog, messagebox

import customtkinter as ctk

from marca_dagua import processar_imagens
from redimensionar_lote import redimensionar


EXTENSOES = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


class FerramentasImagemView:
    BG = "#111827"
    PANEL = "#0F172A"
    TEXT = "#F8FAFC"
    MUTED = "#94A3B8"
    BLUE = "#2563EB"
    GREEN = "#10B981"

    def __init__(self, parent) -> None:
        self.parent = parent
        self.origem_resize = ctk.StringVar()
        self.origem_marca = ctk.StringVar()
        self.logo = ctk.StringVar()
        self.texto = ctk.StringVar(value="STUDIO MD - PRÉVIA")
        self.status = ctk.StringVar(value="Pronto para processar.")
        self.frame = ctk.CTkScrollableFrame(parent, fg_color=self.BG)
        self.frame.pack(fill="both", expand=True, padx=8, pady=8)
        self.frame.grid_columnconfigure(0, weight=1)
        self._build()

    def _build(self) -> None:
        ctk.CTkLabel(
            self.frame, text="Ferramentas de imagem",
            font=ctk.CTkFont(size=25, weight="bold"), text_color=self.TEXT,
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(20, 2))
        ctk.CTkLabel(
            self.frame,
            text="Prepare artes para redes sociais e gere prévias com marca d'água.",
            text_color=self.MUTED,
        ).grid(row=1, column=0, sticky="w", padx=20, pady=(0, 16))

        resize = self._card(2, "Redimensionar arte", "Gera Feed, Story, WhatsApp, Facebook e A4.")
        self._path_field(resize, 2, self.origem_resize, "Selecionar imagem", self._selecionar_resize)
        self.resize_button = ctk.CTkButton(
            resize, text="Gerar 5 formatos", command=self._redimensionar,
            height=40, fg_color=self.BLUE,
        )
        self.resize_button.grid(row=3, column=0, columnspan=2, sticky="ew", padx=16, pady=(8, 16))

        marca = self._card(3, "Marca d'água em lote", "Use uma logo ou um texto em todas as imagens da pasta.")
        self._path_field(marca, 2, self.origem_marca, "Selecionar pasta", self._selecionar_pasta)
        self._path_field(marca, 3, self.logo, "Selecionar logo", self._selecionar_logo)
        ctk.CTkEntry(
            marca, textvariable=self.texto, placeholder_text="Texto da marca d'água",
            height=38, fg_color=self.BG,
        ).grid(row=4, column=0, columnspan=2, sticky="ew", padx=16, pady=6)
        self.marca_button = ctk.CTkButton(
            marca, text="Aplicar marca d'água", command=self._aplicar_marca,
            height=40, fg_color=self.GREEN,
        )
        self.marca_button.grid(row=5, column=0, columnspan=2, sticky="ew", padx=16, pady=(8, 16))
        ctk.CTkLabel(
            self.frame, textvariable=self.status, text_color="#CBD5E1",
        ).grid(row=4, column=0, sticky="w", padx=20, pady=14)

    def _card(self, row, title, subtitle):
        card = ctk.CTkFrame(
            self.frame, fg_color=self.PANEL, corner_radius=12,
            border_width=1, border_color="#243041",
        )
        card.grid(row=row, column=0, sticky="ew", padx=20, pady=7)
        card.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            card, text=title, font=ctk.CTkFont(size=17, weight="bold"),
            text_color=self.TEXT,
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=16, pady=(16, 2))
        ctk.CTkLabel(card, text=subtitle, text_color=self.MUTED).grid(
            row=1, column=0, columnspan=2, sticky="w", padx=16, pady=(0, 10)
        )
        return card

    @staticmethod
    def _path_field(parent, row, variable, button_text, command) -> None:
        ctk.CTkEntry(parent, textvariable=variable, height=38).grid(
            row=row, column=0, sticky="ew", padx=(16, 8), pady=6
        )
        ctk.CTkButton(
            parent, text=button_text, command=command, width=170,
            height=38, fg_color="#475569",
        ).grid(row=row, column=1, padx=(0, 16), pady=6)

    def _selecionar_resize(self) -> None:
        value = filedialog.askopenfilename(
            title="Escolha a arte",
            filetypes=(("Imagens", "*.png *.jpg *.jpeg *.webp *.bmp"),),
        )
        if value:
            self.origem_resize.set(value)

    def _selecionar_pasta(self) -> None:
        value = filedialog.askdirectory(title="Pasta com as imagens")
        if value:
            self.origem_marca.set(value)

    def _selecionar_logo(self) -> None:
        value = filedialog.askopenfilename(
            title="Escolha a logo",
            filetypes=(("Imagens", "*.png *.jpg *.jpeg"),),
        )
        if value:
            self.logo.set(value)

    def _executar(self, trabalho, sucesso) -> None:
        self.resize_button.configure(state="disabled")
        self.marca_button.configure(state="disabled")
        self.status.set("Processando imagens...")

        def worker() -> None:
            try:
                arquivos = trabalho()
                self.parent.after(0, lambda: self._finalizar(arquivos, sucesso))
            except Exception as error:
                self.parent.after(0, lambda erro=error: self._falhar(erro))

        Thread(target=worker, daemon=True).start()

    def _finalizar(self, arquivos, sucesso) -> None:
        self._habilitar()
        pasta = Path(arquivos[0]).parent if arquivos else ""
        self.status.set(f"Concluído: {len(arquivos)} arquivo(s) em {pasta}")
        messagebox.showinfo("Processamento concluído", f"{sucesso}\n\nArquivos salvos em:\n{pasta}")

    def _falhar(self, error) -> None:
        self._habilitar()
        self.status.set("Não foi possível concluir o processamento.")
        messagebox.showerror("Erro ao processar", str(error))

    def _habilitar(self) -> None:
        self.resize_button.configure(state="normal")
        self.marca_button.configure(state="normal")

    def _redimensionar(self) -> None:
        origem = Path(self.origem_resize.get().strip())
        if not origem.is_file():
            messagebox.showwarning("Selecione uma imagem", "Escolha a arte que deseja redimensionar.")
            return
        self._executar(lambda: redimensionar(origem), "Os cinco formatos foram gerados.")

    def _aplicar_marca(self) -> None:
        pasta = Path(self.origem_marca.get().strip())
        if not pasta.is_dir():
            messagebox.showwarning("Selecione uma pasta", "Escolha a pasta que contém as imagens.")
            return
        imagens = sorted(p for p in pasta.iterdir() if p.is_file() and p.suffix.lower() in EXTENSOES)
        if not imagens:
            messagebox.showwarning("Nenhuma imagem", "A pasta não contém imagens compatíveis.")
            return
        logo = Path(self.logo.get().strip()) if self.logo.get().strip() else None
        texto = self.texto.get().strip()
        self._executar(
            lambda: processar_imagens(imagens, pasta / "com_marca_dagua", logo, texto),
            "A marca d'água foi aplicada.",
        )


__all__ = ["FerramentasImagemView"]
