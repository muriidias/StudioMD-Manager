from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from modules.settings_service import SettingsService


class ConfiguracoesView:
    BG = "#111827"
    PANEL = "#0F172A"
    BORDER = "#243041"
    TEXT = "#F8FAFC"
    MUTED = "#94A3B8"
    BLUE = "#2563EB"

    def __init__(self, parent) -> None:
        self.parent = parent
        self.service = SettingsService()
        self.settings = self.service.carregar()
        self.vars: dict[str, ctk.StringVar] = {}
        self.pix_active_var = ctk.BooleanVar(
            value=bool(
                self.settings.get("pix_qr_ativo", True)
            )
        )

        self.frame = ctk.CTkScrollableFrame(
            parent,
            fg_color=self.BG,
            corner_radius=10,
            scrollbar_button_color="#334155",
        )
        self.frame.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=8,
        )
        self.frame.grid_columnconfigure(0, weight=1)

        self._build()

    def _build(self) -> None:
        header = ctk.CTkFrame(
            self.frame,
            fg_color="transparent",
        )
        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=18,
            pady=(18, 12),
        )
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Configurações",
            font=ctk.CTkFont(size=25, weight="bold"),
            text_color=self.TEXT,
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(
            header,
            text=(
                "Personalize os dados exibidos nos orçamentos, "
                "a pasta dos PDFs e o pagamento PIX."
            ),
            font=ctk.CTkFont(size=12),
            text_color=self.MUTED,
        ).grid(
            row=1,
            column=0,
            sticky="w",
            pady=(4, 0),
        )
        ctk.CTkButton(
            header,
            text="Salvar configurações",
            command=self.salvar,
            height=40,
            width=180,
            fg_color=self.BLUE,
            hover_color="#1D4ED8",
            font=ctk.CTkFont(size=12, weight="bold"),
        ).grid(
            row=0,
            column=1,
            rowspan=2,
            sticky="e",
        )

        content = ctk.CTkFrame(
            self.frame,
            fg_color="transparent",
        )
        content.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=18,
            pady=(0, 18),
        )
        content.grid_columnconfigure((0, 1), weight=1)

        company = self._section(
            content,
            row=0,
            column=0,
            title="Dados do Studio MD",
            subtitle="Essas informações aparecem no PDF.",
        )
        pdf = self._section(
            content,
            row=0,
            column=1,
            title="PDF e identidade",
            subtitle="Defina logo, cor e pasta de destino.",
        )
        terms = self._section(
            content,
            row=1,
            column=0,
            title="Condições comerciais",
            subtitle="Termos usados automaticamente nas propostas.",
        )
        pix = self._section(
            content,
            row=1,
            column=1,
            title="PIX",
            subtitle="Gere um QR Code opcional no orçamento.",
        )

        company_fields = (
            ("empresa_nome", "Nome da empresa"),
            ("empresa_subtitulo", "Subtítulo"),
            ("whatsapp", "WhatsApp"),
            ("email", "E-mail"),
            ("instagram", "Instagram"),
            ("cidade", "Cidade"),
            ("endereco", "Endereço"),
        )
        for row, (key, label) in enumerate(company_fields):
            self._entry(company, row, key, label)

        self._entry(
            pdf,
            0,
            "pdf_cor_primaria",
            "Cor principal (#2563EB)",
        )
        self._path_entry(
            pdf,
            1,
            "logo_path",
            "Logo personalizada",
            button_text="Escolher logo",
            command=self.escolher_logo,
        )
        self._path_entry(
            pdf,
            2,
            "pdf_pasta",
            "Pasta dos PDFs",
            button_text="Escolher pasta",
            command=self.escolher_pasta,
        )

        self._entry(
            terms,
            0,
            "revisoes_inclusas",
            "Revisões incluídas",
        )
        self._entry(
            terms,
            1,
            "sinal_percentual",
            "Sinal para iniciar (%)",
        )
        self._entry(
            terms,
            2,
            "politica_cancelamento",
            "Política de cancelamento",
        )

        self._entry(pix, 0, "pix_chave", "Chave PIX")
        self._entry(
            pix,
            1,
            "pix_nome",
            "Nome do recebedor",
        )
        self._entry(
            pix,
            2,
            "pix_cidade",
            "Cidade do recebedor",
        )
        ctk.CTkSwitch(
            pix,
            text="Exibir QR Code PIX no PDF",
            variable=self.pix_active_var,
            onvalue=True,
            offvalue=False,
            progress_color=self.BLUE,
        ).grid(
            row=3,
            column=0,
            columnspan=2,
            sticky="w",
            padx=16,
            pady=(10, 18),
        )

    def _section(
        self,
        parent,
        row: int,
        column: int,
        title: str,
        subtitle: str,
    ):
        card = ctk.CTkFrame(
            parent,
            fg_color=self.PANEL,
            corner_radius=12,
            border_width=1,
            border_color=self.BORDER,
        )
        card.grid(
            row=row,
            column=column,
            sticky="nsew",
            padx=6,
            pady=6,
        )
        card.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=self.TEXT,
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            padx=16,
            pady=(16, 2),
        )
        ctk.CTkLabel(
            card,
            text=subtitle,
            font=ctk.CTkFont(size=11),
            text_color=self.MUTED,
        ).grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="w",
            padx=16,
            pady=(0, 10),
        )
        return card

    def _entry(
        self,
        parent,
        row: int,
        key: str,
        label: str,
    ) -> None:
        grid_row = row + 2
        variable = ctk.StringVar(
            value=str(self.settings.get(key, ""))
        )
        self.vars[key] = variable
        ctk.CTkLabel(
            parent,
            text=label,
            text_color=self.MUTED,
            font=ctk.CTkFont(size=11),
        ).grid(
            row=grid_row,
            column=0,
            sticky="w",
            padx=(16, 8),
            pady=7,
        )
        ctk.CTkEntry(
            parent,
            textvariable=variable,
            height=36,
            fg_color="#111827",
            border_color="#334155",
        ).grid(
            row=grid_row,
            column=1,
            sticky="ew",
            padx=(0, 16),
            pady=7,
        )

    def _path_entry(
        self,
        parent,
        row: int,
        key: str,
        label: str,
        button_text: str,
        command,
    ) -> None:
        grid_row = row + 2
        variable = ctk.StringVar(
            value=str(self.settings.get(key, ""))
        )
        self.vars[key] = variable
        ctk.CTkLabel(
            parent,
            text=label,
            text_color=self.MUTED,
            font=ctk.CTkFont(size=11),
        ).grid(
            row=grid_row,
            column=0,
            sticky="w",
            padx=(16, 8),
            pady=7,
        )
        field = ctk.CTkFrame(
            parent,
            fg_color="transparent",
        )
        field.grid(
            row=grid_row,
            column=1,
            sticky="ew",
            padx=(0, 16),
            pady=7,
        )
        field.grid_columnconfigure(0, weight=1)
        ctk.CTkEntry(
            field,
            textvariable=variable,
            height=36,
            fg_color="#111827",
            border_color="#334155",
        ).grid(row=0, column=0, sticky="ew")
        ctk.CTkButton(
            field,
            text=button_text,
            command=command,
            width=105,
            height=36,
            fg_color="#475569",
            hover_color="#334155",
        ).grid(row=0, column=1, padx=(8, 0))

    def escolher_logo(self) -> None:
        selected = filedialog.askopenfilename(
            title="Escolha a logo do Studio MD",
            filetypes=(
                ("Imagens", "*.png *.jpg *.jpeg"),
                ("Todos os arquivos", "*.*"),
            ),
        )
        if not selected:
            return
        try:
            imported = self.service.importar_logo(selected)
        except ValueError as error:
            messagebox.showwarning("Logo inválida", str(error))
            return
        self.vars["logo_path"].set(imported)

    def escolher_pasta(self) -> None:
        selected = filedialog.askdirectory(
            title="Escolha a pasta dos orçamentos",
            initialdir=self.vars["pdf_pasta"].get()
            or str(Path.home() / "Documents"),
        )
        if selected:
            self.vars["pdf_pasta"].set(selected)

    def salvar(self) -> None:
        values = {
            key: variable.get().strip()
            for key, variable in self.vars.items()
        }
        values["pix_qr_ativo"] = self.pix_active_var.get()
        try:
            self.settings = self.service.salvar(values)
        except (OSError, ValueError) as error:
            messagebox.showerror(
                "Não foi possível salvar",
                str(error),
            )
            return
        messagebox.showinfo(
            "Configurações salvas",
            (
                "As novas configurações serão usadas "
                "nos próximos PDFs."
            ),
        )


__all__ = ["ConfiguracoesView"]
