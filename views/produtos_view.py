import sqlite3
from tkinter import messagebox, ttk

import customtkinter as ctk

from database.db import (
    add_produto,
    delete_produto,
    get_produto_por_id,
    get_produtos,
    update_produto,
)


class ProdutosView:
    BG = "#111827"
    PANEL = "#0F172A"
    BORDER = "#243041"
    TEXT = "#F8FAFC"
    MUTED = "#94A3B8"
    BLUE = "#2563EB"
    GREEN = "#10B981"
    RED = "#EF4444"

    def __init__(self, parent) -> None:
        self.parent = parent
        self.search_var = ctk.StringVar()
        self.total_var = ctk.StringVar(
            value="0 produtos cadastrados"
        )

        self.frame = ctk.CTkFrame(
            self.parent,
            fg_color=self.BG,
            corner_radius=10,
        )
        self.frame.pack(
            fill="both",
            expand=True,
            padx=16,
            pady=12,
        )
        self.frame.grid_columnconfigure(0, weight=1)
        self.frame.grid_rowconfigure(2, weight=1)

        self._configure_style()
        self._build_header()
        self._build_search()
        self._build_table()
        self._build_actions()
        self.refresh()

    def _configure_style(self) -> None:
        style = ttk.Style()

        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure(
            "Produtos.Treeview",
            background=self.PANEL,
            foreground="#E2E8F0",
            fieldbackground=self.PANEL,
            borderwidth=0,
            rowheight=34,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Produtos.Treeview.Heading",
            background="#1E293B",
            foreground=self.TEXT,
            borderwidth=0,
            relief="flat",
            font=("Segoe UI", 10, "bold"),
        )
        style.map(
            "Produtos.Treeview",
            background=[("selected", self.BLUE)],
            foreground=[("selected", "#FFFFFF")],
        )

    def _build_header(self) -> None:
        header = ctk.CTkFrame(
            self.frame,
            fg_color="transparent",
        )
        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=20,
            pady=(20, 10),
        )
        header.grid_columnconfigure(0, weight=1)

        title_area = ctk.CTkFrame(
            header,
            fg_color="transparent",
        )
        title_area.grid(
            row=0,
            column=0,
            sticky="w",
        )

        ctk.CTkLabel(
            title_area,
            text="Catálogo de produtos",
            font=ctk.CTkFont(size=25, weight="bold"),
            text_color=self.TEXT,
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_area,
            text=(
                "Cadastre produtos e valores para "
                "adicioná-los rapidamente aos orçamentos."
            ),
            font=ctk.CTkFont(size=13),
            text_color=self.MUTED,
        ).pack(
            anchor="w",
            pady=(4, 0),
        )

        ctk.CTkButton(
            header,
            text="+ Novo produto",
            command=self.open_add_dialog,
            width=150,
            height=40,
            fg_color=self.GREEN,
            hover_color="#059669",
            font=ctk.CTkFont(size=12, weight="bold"),
        ).grid(
            row=0,
            column=1,
            sticky="e",
        )

    def _build_search(self) -> None:
        search_card = ctk.CTkFrame(
            self.frame,
            fg_color=self.PANEL,
            corner_radius=10,
            border_width=1,
            border_color=self.BORDER,
        )
        search_card.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=20,
            pady=(4, 10),
        )
        search_card.grid_columnconfigure(0, weight=1)

        entry = ctk.CTkEntry(
            search_card,
            textvariable=self.search_var,
            placeholder_text="Pesquisar produto...",
            height=38,
            fg_color=self.BG,
            border_color="#334155",
        )
        entry.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(12, 8),
            pady=12,
        )
        entry.bind(
            "<Return>",
            lambda _event: self.refresh(),
        )

        ctk.CTkButton(
            search_card,
            text="Pesquisar",
            command=self.refresh,
            width=110,
            height=38,
            fg_color=self.BLUE,
            hover_color="#1D4ED8",
        ).grid(
            row=0,
            column=1,
            padx=4,
            pady=12,
        )

        ctk.CTkButton(
            search_card,
            text="Limpar",
            command=self.clear_search,
            width=90,
            height=38,
            fg_color="#475569",
            hover_color="#334155",
        ).grid(
            row=0,
            column=2,
            padx=(4, 12),
            pady=12,
        )

    def _build_table(self) -> None:
        table_card = ctk.CTkFrame(
            self.frame,
            fg_color=self.PANEL,
            corner_radius=10,
            border_width=1,
            border_color=self.BORDER,
        )
        table_card.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=20,
            pady=(0, 10),
        )
        table_card.grid_columnconfigure(0, weight=1)
        table_card.grid_rowconfigure(1, weight=1)

        table_header = ctk.CTkFrame(
            table_card,
            fg_color="transparent",
        )
        table_header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=14,
            pady=(12, 8),
        )
        table_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            table_header,
            text="Lista de preços",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=self.TEXT,
        ).grid(
            row=0,
            column=0,
            sticky="w",
        )

        ctk.CTkLabel(
            table_header,
            textvariable=self.total_var,
            font=ctk.CTkFont(size=11),
            text_color=self.MUTED,
        ).grid(
            row=0,
            column=1,
            sticky="e",
        )

        tree_frame = ctk.CTkFrame(
            table_card,
            fg_color="transparent",
        )
        tree_frame.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=14,
            pady=(0, 14),
        )
        tree_frame.grid_columnconfigure(0, weight=1)
        tree_frame.grid_rowconfigure(0, weight=1)

        self.tree = ttk.Treeview(
            tree_frame,
            columns=("id", "nome", "valor"),
            show="headings",
            style="Produtos.Treeview",
            selectmode="browse",
        )
        self.tree.heading("id", text="ID")
        self.tree.heading("nome", text="Produto ou serviço")
        self.tree.heading("valor", text="Valor unitário")

        self.tree.column(
            "id",
            width=70,
            minwidth=70,
            anchor="center",
        )
        self.tree.column(
            "nome",
            width=460,
            minwidth=220,
            anchor="w",
        )
        self.tree.column(
            "valor",
            width=180,
            minwidth=140,
            anchor="center",
        )

        scrollbar = ttk.Scrollbar(
            tree_frame,
            orient="vertical",
            command=self.tree.yview,
        )
        self.tree.configure(
            yscrollcommand=scrollbar.set,
        )

        self.tree.grid(
            row=0,
            column=0,
            sticky="nsew",
        )
        scrollbar.grid(
            row=0,
            column=1,
            sticky="ns",
        )

        self.tree.bind(
            "<Double-1>",
            lambda _event: self.edit_selected(),
        )

        self.empty_label = ctk.CTkLabel(
            tree_frame,
            text=(
                "Nenhum produto cadastrado\n\n"
                "Clique em “Novo produto” para "
                "montar sua lista de preços."
            ),
            font=ctk.CTkFont(size=14),
            text_color=self.MUTED,
            justify="center",
        )

    def _build_actions(self) -> None:
        actions = ctk.CTkFrame(
            self.frame,
            fg_color="transparent",
        )
        actions.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=20,
            pady=(0, 18),
        )

        ctk.CTkButton(
            actions,
            text="Editar produto",
            command=self.edit_selected,
            width=145,
            height=40,
            fg_color=self.BLUE,
            hover_color="#1D4ED8",
        ).pack(
            side="left",
            padx=(0, 8),
        )

        ctk.CTkButton(
            actions,
            text="Excluir produto",
            command=self.delete_selected,
            width=145,
            height=40,
            fg_color=self.RED,
            hover_color="#DC2626",
        ).pack(side="left")

    def refresh(self) -> None:
        search = self.search_var.get().strip() or None
        produtos = list(get_produtos(search))

        for item in self.tree.get_children():
            self.tree.delete(item)

        for produto in produtos:
            self.tree.insert(
                "",
                "end",
                iid=str(produto.id),
                values=(
                    produto.id,
                    produto.nome,
                    self._format_currency(
                        produto.valor_unitario
                    ),
                ),
            )

        quantity = len(produtos)
        self.total_var.set(
            (
                "1 produto cadastrado"
                if quantity == 1
                else f"{quantity} produtos cadastrados"
            )
        )

        if produtos:
            self.empty_label.place_forget()
        else:
            self.empty_label.place(
                relx=0.5,
                rely=0.5,
                anchor="center",
            )

    def clear_search(self) -> None:
        self.search_var.set("")
        self.refresh()

    def _get_selected_id(self) -> int | None:
        selection = self.tree.selection()

        if not selection:
            messagebox.showwarning(
                "Selecione um produto",
                "Selecione um produto na tabela.",
            )
            return None

        return int(selection[0])

    def open_add_dialog(self) -> None:
        self._open_product_dialog(
            title="Novo produto",
            produto_id=None,
        )

    def edit_selected(self) -> None:
        produto_id = self._get_selected_id()
        if produto_id is None:
            return

        self._open_product_dialog(
            title="Editar produto",
            produto_id=produto_id,
        )

    def delete_selected(self) -> None:
        produto_id = self._get_selected_id()
        if produto_id is None:
            return

        produto = get_produto_por_id(produto_id)
        if produto is None:
            self.refresh()
            return

        confirmed = messagebox.askyesno(
            "Excluir produto",
            (
                f"Excluir “{produto.nome}” da lista "
                "de preços?\n\n"
                "Orçamentos já salvos não serão alterados."
            ),
        )

        if not confirmed:
            return

        delete_produto(produto_id)
        self.refresh()

    def _open_product_dialog(
        self,
        title: str,
        produto_id: int | None,
    ) -> None:
        produto = (
            get_produto_por_id(produto_id)
            if produto_id is not None
            else None
        )

        dialog = ctk.CTkToplevel(
            self.frame.winfo_toplevel()
        )
        dialog.title(title)
        dialog.geometry("500x310")
        dialog.resizable(False, False)
        dialog.configure(fg_color="#0B1120")
        dialog.transient(self.frame.winfo_toplevel())
        dialog.grid_columnconfigure(0, weight=1)
        dialog.grid_rowconfigure(0, weight=1)

        content = ctk.CTkFrame(
            dialog,
            fg_color=self.PANEL,
            corner_radius=12,
            border_width=1,
            border_color=self.BORDER,
        )
        content.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=18,
            pady=18,
        )
        content.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            content,
            text=title,
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=self.TEXT,
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=20,
            pady=(18, 12),
        )

        nome_var = ctk.StringVar(
            value=produto.nome if produto else ""
        )
        valor_var = ctk.StringVar(
            value=(
                self._format_number(
                    produto.valor_unitario
                )
                if produto
                else ""
            )
        )

        ctk.CTkLabel(
            content,
            text="Nome do produto ou serviço",
            text_color="#CBD5E1",
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=20,
            pady=(4, 4),
        )

        nome_entry = ctk.CTkEntry(
            content,
            textvariable=nome_var,
            placeholder_text="Ex.: Camiseta personalizada",
            height=38,
            fg_color=self.BG,
            border_color="#475569",
        )
        nome_entry.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=20,
        )

        ctk.CTkLabel(
            content,
            text="Valor unitário",
            text_color="#CBD5E1",
        ).grid(
            row=3,
            column=0,
            sticky="w",
            padx=20,
            pady=(12, 4),
        )

        value_frame = ctk.CTkFrame(
            content,
            fg_color=self.BG,
            corner_radius=6,
            border_width=1,
            border_color="#475569",
            height=38,
        )
        value_frame.grid(
            row=4,
            column=0,
            sticky="ew",
            padx=20,
        )
        value_frame.grid_columnconfigure(1, weight=1)
        value_frame.grid_propagate(False)

        ctk.CTkLabel(
            value_frame,
            text="R$",
            width=38,
            text_color=self.MUTED,
            font=ctk.CTkFont(size=11, weight="bold"),
        ).grid(
            row=0,
            column=0,
            padx=(8, 0),
        )

        ctk.CTkEntry(
            value_frame,
            textvariable=valor_var,
            placeholder_text="0,00",
            height=34,
            fg_color="transparent",
            border_width=0,
        ).grid(
            row=0,
            column=1,
            sticky="ew",
            padx=(0, 4),
            pady=1,
        )

        buttons = ctk.CTkFrame(
            content,
            fg_color="transparent",
        )
        buttons.grid(
            row=5,
            column=0,
            sticky="ew",
            padx=20,
            pady=18,
        )
        buttons.grid_columnconfigure((0, 1), weight=1)

        def save() -> None:
            nome = nome_var.get().strip()

            try:
                valor = self._parse_currency(
                    valor_var.get()
                )
            except ValueError:
                messagebox.showwarning(
                    "Valor inválido",
                    "Informe um valor válido. Exemplo: 35,00",
                    parent=dialog,
                )
                return

            if not nome:
                messagebox.showwarning(
                    "Nome obrigatório",
                    "Informe o nome do produto.",
                    parent=dialog,
                )
                return

            try:
                if produto_id is None:
                    add_produto(
                        nome=nome,
                        valor_unitario=valor,
                    )
                else:
                    update_produto(
                        produto_id=produto_id,
                        nome=nome,
                        valor_unitario=valor,
                    )

            except sqlite3.IntegrityError:
                messagebox.showwarning(
                    "Produto duplicado",
                    (
                        "Já existe um produto com "
                        "esse nome."
                    ),
                    parent=dialog,
                )
                return

            except ValueError as error:
                messagebox.showwarning(
                    "Dados inválidos",
                    str(error),
                    parent=dialog,
                )
                return

            dialog.destroy()
            self.refresh()

        ctk.CTkButton(
            buttons,
            text="Salvar",
            command=save,
            height=38,
            fg_color=self.GREEN,
            hover_color="#059669",
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 5),
        )

        ctk.CTkButton(
            buttons,
            text="Cancelar",
            command=dialog.destroy,
            height=38,
            fg_color="#475569",
            hover_color="#334155",
        ).grid(
            row=0,
            column=1,
            sticky="ew",
            padx=(5, 0),
        )

        nome_entry.focus_set()
        dialog.after(100, dialog.grab_set)

    @staticmethod
    def _parse_currency(value: str) -> float:
        clean_value = (
            value
            .strip()
            .replace("R$", "")
            .replace(" ", "")
            .replace(".", "")
            .replace(",", ".")
        )

        if not clean_value:
            raise ValueError

        number = float(clean_value)
        if number < 0:
            raise ValueError

        return number

    @staticmethod
    def _format_number(value: float) -> str:
        formatted = f"{float(value):,.2f}"
        return (
            formatted
            .replace(",", "TEMP")
            .replace(".", ",")
            .replace("TEMP", ".")
        )

    @classmethod
    def _format_currency(cls, value: float) -> str:
        return f"R$ {cls._format_number(value)}"


__all__ = ["ProdutosView"]
