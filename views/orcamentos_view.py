import json
import logging
import os
import subprocess
import webbrowser
from pathlib import Path
from tkinter import messagebox
from typing import Dict, List, Optional
from urllib.parse import quote

import customtkinter as ctk
from tkinter import ttk

from modules.cliente_controller import ClienteController
from modules.orcamento_controller import OrcamentoController
from database.db import Orcamento, Produto, get_produtos
from modules.settings_service import SettingsService


LOGGER = logging.getLogger("StudioMD.OrcamentosView")


class OrcamentosView:
    STATUS_CHOICES = [
        "Rascunho",
        "Enviado",
        "Aguardando resposta",
        "Aprovado",
        "Recusado",
        "Expirado",
    ]

    PAYMENT_METHODS = [
        "Dinheiro",
        "Cartão de crédito",
        "Cartão de débito",
        "PIX",
        "Transferência",
        "Cheque",
        "Boleto",
        "Outro",
    ]

    def __init__(
        self,
        parent,
        controller: OrcamentoController,
        cliente_controller: ClienteController,
        initial_cliente_id: Optional[int] = None,
    ):
        self.parent = parent
        self.controller = controller
        self.cliente_controller = cliente_controller
        self.initial_cliente_id = initial_cliente_id
        self.selected_orcamento_id: Optional[int] = None
        self._sort_reverse = False
        self.active_dialog = None
        self.services_container = None
        self.service_rows = []
        self.frame = ctk.CTkFrame(self.parent, fg_color="#111827")
        self.frame.pack(fill="both", expand=True, padx=16, pady=12)

        self._build_header()
        self._build_table()
        self._build_actions()
        self.refresh()

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self.frame, fg_color="#111827")
        header.pack(fill="x", padx=8, pady=(8, 4))

        ctk.CTkButton(
            header,
            text="Novo orçamento",
            command=self.open_add_dialog,
            fg_color="#f59e0b",
        ).pack(side="left", padx=(0, 8))

        self.search_var = ctk.StringVar()
        ctk.CTkEntry(
            header,
            width=260,
            placeholder_text="Pesquisar orçamentos...",
            textvariable=self.search_var,
            fg_color="#1f2937",
        ).pack(side="left", padx=(0, 8))
        ctk.CTkButton(
            header,
            text="Pesquisar",
            command=self.on_search,
            fg_color="#0ea5e9",
        ).pack(side="left", padx=(0, 8))
        ctk.CTkButton(
            header,
            text="Limpar",
            command=self.on_clear_search,
            fg_color="#6b7280",
        ).pack(side="left")

        ctk.CTkButton(
            header,
            text="Abrir pasta de PDFs",
            command=self._open_pdf_folder,
            fg_color="#475569",
            hover_color="#334155",
        ).pack(
            side="right",
            padx=(8, 0),
        )

    def _build_table(self) -> None:
        cols = (
            "id",
            "numero",
            "versao",
            "cliente",
            "status",
            "valor_total",
            "prazo",
            "validade",
            "forma_pagamento",
            "criado_em",
        )
        table_frame = ctk.CTkFrame(self.frame, fg_color="#111827")
        table_frame.pack(fill="both", expand=True, padx=8, pady=8)

        self.tree = ttk.Treeview(
            table_frame,
            columns=cols,
            show="headings",
            selectmode="browse",
        )
        for col in cols:
            title = col.replace("_", " ").title()
            self.tree.heading(col, text=title, command=lambda c=col: self.sort_by(c))
            self.tree.column(col, width=120, anchor="w")
        self.tree.column("id", width=48, anchor="center")
        self.tree.column("numero", width=120)
        self.tree.column("versao", width=70, anchor="center")
        self.tree.column("cliente", width=180)
        self.tree.column("status", width=140)
        self.tree.column("valor_total", width=120, anchor="e")
        self.tree.column("criado_em", width=140, anchor="center")
        self.tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=0, column=1, sticky="ns")
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(0, weight=1)

        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.bind("<Double-1>", self.open_details_dialog)

    def _build_actions(self) -> None:
        actions = ctk.CTkFrame(self.frame, fg_color="#111827")
        actions.pack(fill="x", padx=8, pady=(0, 12))

        ctk.CTkButton(
            actions,
            text="Visualizar detalhes",
            command=self.open_details_dialog,
            fg_color="#2563eb",
            width=118,
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            actions,
            text="Editar",
            command=self.open_edit_dialog,
            fg_color="#0ea5e9",
            width=78,
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            actions,
            text="Duplicar",
            command=self.on_duplicate,
            fg_color="#f59e0b",
            width=82,
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            actions,
            text="Aprovar",
            command=self.on_approve,
            fg_color="#10b981",
            width=82,
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            actions,
            text="Gerar PDF",
            command=self.on_generate_pdf,
            fg_color="#8b5cf6",
            width=92,
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            actions,
            text="WhatsApp",
            command=self.on_send_whatsapp,
            fg_color="#059669",
            width=94,
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            actions,
            text="Histórico",
            command=self.on_history,
            fg_color="#475569",
            width=88,
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            actions,
            text="Criar pedido",
            command=self.on_create_order,
            fg_color="#64748b",
            width=100,
        ).pack(side="left", padx=4)

    def refresh(self, termo: Optional[str] = None) -> None:
        for row in self.tree.get_children():
            self.tree.delete(row)
        orcamentos = list(self.controller.buscar_orcamentos(termo))
        for orc in orcamentos:
            self.tree.insert(
                "",
                "end",
                values=(
                    orc.id,
                    orc.numero,
                    f"v{orc.versao}",
                    orc.cliente_nome,
                    orc.status,
                    f"{orc.valor_total:.2f}",
                    orc.prazo or "",
                    orc.validade or "",
                    orc.forma_pagamento or "",
                    orc.criado_em,
                ),
            )

    def on_search(self) -> None:
        termo = self.search_var.get().strip()
        self.refresh(termo if termo else None)

    def on_clear_search(self) -> None:
        self.search_var.set("")
        self.refresh()

    def on_select(self, event=None) -> None:
        selection = self.tree.selection()
        if not selection:
            self.selected_orcamento_id = None
            return
        values = self.tree.item(selection[0], "values")
        if values:
            self.selected_orcamento_id = int(values[0])

    def sort_by(self, column: str) -> None:
        items = []
        for item in self.tree.get_children(""):
            values = self.tree.item(item, "values")
            items.append((values, item))

        def key(pair):
            value = pair[0][self.tree["columns"].index(column)]
            if column == "id":
                return int(value)
            if column == "valor_total":
                try:
                    return float(value)
                except ValueError:
                    return 0.0
            return value.lower()

        items.sort(key=key, reverse=self._sort_reverse)
        for index, (_, item) in enumerate(items):
            self.tree.move(item, "", index)
        self._sort_reverse = not self._sort_reverse
    def _close_active_dialog(self) -> None:
        dialog = self.active_dialog

        self.active_dialog = None
        self.services_container = None
        self.service_rows = []

        if dialog is None:
            return

        try:
            if dialog.winfo_exists():
                try:
                    dialog.grab_release()
                except Exception:
                    pass

                dialog.destroy()

        except Exception:
            pass
    def open_add_dialog(self) -> None:
        self._open_orcamento_dialog("Novo Orçamento", initial_cliente_id=self.initial_cliente_id)

    def open_edit_dialog(self) -> None:
        if self.selected_orcamento_id is None:
            messagebox.showwarning("Aviso", "Selecione um orçamento para editar.")
            return
        orcamento = self.controller.get_orcamento_por_id(self.selected_orcamento_id)
        if orcamento is None:
            messagebox.showerror("Erro", "Orçamento não encontrado.")
            return
        self._open_orcamento_dialog("Editar Orçamento", orcamento)

    def open_details_dialog(self, event=None) -> None:
        if self.selected_orcamento_id is None:
            messagebox.showwarning("Aviso", "Selecione um orçamento para visualizar.")
            return
        orcamento = self.controller.get_orcamento_por_id(self.selected_orcamento_id)
        if orcamento is None:
            messagebox.showerror("Erro", "Orçamento não encontrado.")
            return
        self._open_orcamento_dialog("Detalhes do Orçamento", orcamento, readonly=True)

    def _open_orcamento_dialog(
        self,
        title: str,
        orcamento: Optional[Orcamento] = None,
        readonly: bool = False,
        initial_cliente_id: Optional[int] = None,
    ) -> None:
        if (
            self.active_dialog is not None
            and self.active_dialog.winfo_exists()
        ):
            self.active_dialog.focus_force()
            self.active_dialog.lift()
            return

        top = ctk.CTkToplevel(self.parent)
        self.active_dialog = top

        top.title(title)
        top.geometry("900x700")
        top.protocol(
            "WM_DELETE_WINDOW",
            self._close_active_dialog,
        )

        top.after(
            100,
            top.grab_set,
        )
        self.numero_var = ctk.StringVar(value=orcamento.numero if orcamento else "A gerar")
        self.cliente_var = ctk.StringVar()
        self.descricao_var = ctk.StringVar(value=orcamento.descricao if orcamento else "")
        self.prazo_var = ctk.StringVar(value=orcamento.prazo if orcamento else "")
        self.validade_var = ctk.StringVar(value=orcamento.validade if orcamento else "")
        self.forma_pagamento_var = ctk.StringVar(value=orcamento.forma_pagamento if orcamento else "")
        self.observacoes_var = ctk.StringVar(value=orcamento.observacoes if orcamento else "")
        self.status_var = ctk.StringVar(value=orcamento.status if orcamento else "Rascunho")
        self.valor_total_var = ctk.StringVar(value=f"{orcamento.valor_total:.2f}" if orcamento else "0.00")

        orcamentos_clients = list(self.cliente_controller.buscar_clientes())
        if not orcamentos_clients:
            messagebox.showwarning("Aviso", "Cadastre um cliente antes de criar um orçamento.")
            top.destroy()
            return

        clients = {f"{client.id} - {client.nome}": client.id for client in orcamentos_clients}
        default_client_key = None
        if orcamento:
            for label, client_id in clients.items():
                if client_id == orcamento.cliente_id:
                    default_client_key = label
                    break
        elif initial_cliente_id is not None:
            default_client_key = next((label for label, cid in clients.items() if cid == initial_cliente_id), None)

        layout = ctk.CTkScrollableFrame(
            top,
            fg_color="#111827",
            corner_radius=8,
        )
        layout.pack(fill="both", expand=True, padx=16, pady=16)
        layout.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(layout, text="Número", text_color="#d1d5db").grid(row=0, column=0, sticky="w", pady=4)
        ctk.CTkLabel(layout, textvariable=self.numero_var, text_color="#ffffff").grid(row=0, column=1, sticky="w", pady=4)

        ctk.CTkLabel(layout, text="Cliente", text_color="#d1d5db").grid(row=1, column=0, sticky="w", pady=4)
        cliente_combo = ctk.CTkComboBox(
            layout,
            values=list(clients.keys()),
            variable=self.cliente_var,
            fg_color="#1f2937",
            button_color="#2563eb",
        )
        cliente_combo.grid(row=1, column=1, sticky="ew", pady=4)
        if default_client_key is not None:
            self.cliente_var.set(default_client_key)
        else:
            self.cliente_var.set(list(clients.keys())[0])

        ctk.CTkLabel(layout, text="Descrição", text_color="#d1d5db").grid(row=2, column=0, sticky="w", pady=4)
        ctk.CTkEntry(layout, textvariable=self.descricao_var, fg_color="#1f2937").grid(row=2, column=1, sticky="ew", pady=4)

        ctk.CTkLabel(layout, text="Status", text_color="#d1d5db").grid(row=3, column=0, sticky="w", pady=4)
        ctk.CTkComboBox(
            layout,
            values=self.STATUS_CHOICES,
            variable=self.status_var,
            fg_color="#1f2937",
            button_color="#2563eb",
        ).grid(row=3, column=1, sticky="ew", pady=4)

        ctk.CTkLabel(layout, text="Forma de pagamento", text_color="#d1d5db").grid(row=4, column=0, sticky="w", pady=4)
        ctk.CTkComboBox(
            layout,
            values=self.PAYMENT_METHODS,
            variable=self.forma_pagamento_var,
            fg_color="#1f2937",
            button_color="#2563eb",
        ).grid(row=4, column=1, sticky="ew", pady=4)

        ctk.CTkLabel(layout, text="Prazo", text_color="#d1d5db").grid(row=5, column=0, sticky="w", pady=4)
        ctk.CTkEntry(layout, textvariable=self.prazo_var, fg_color="#1f2937").grid(row=5, column=1, sticky="ew", pady=4)

        ctk.CTkLabel(layout, text="Validade", text_color="#d1d5db").grid(row=6, column=0, sticky="w", pady=4)
        ctk.CTkEntry(layout, textvariable=self.validade_var, fg_color="#1f2937").grid(row=6, column=1, sticky="ew", pady=4)

        total_card = ctk.CTkFrame(
            layout,
            fg_color="#0F172A",
            corner_radius=10,
            border_width=1,
            border_color="#1E3A5F",
        )
        total_card.grid(
            row=7,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(14, 8),
        )

        total_card.grid_columnconfigure(
            0,
            weight=1,
        )

        ctk.CTkLabel(
            total_card,
            text="VALOR TOTAL",
            font=ctk.CTkFont(
                size=12,
                weight="bold",
            ),
            text_color="#94A3B8",
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=18,
            pady=(14, 2),
        )

        ctk.CTkLabel(
            total_card,
            textvariable=self.valor_total_var,
            font=ctk.CTkFont(
                size=25,
                weight="bold",
            ),
            text_color="#10B981",
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=18,
            pady=(2, 14),
        )

        service_section = ctk.CTkFrame(
            layout,
            fg_color="#0F172A",
            corner_radius=10,
            border_width=1,
            border_color="#243041",
        )
        service_section.grid(
            row=9,
            column=0,
            columnspan=2,
            sticky="nsew",
            pady=(12, 8),
        )
        service_section.grid_columnconfigure(0, weight=1)
        service_section.grid_rowconfigure(2, weight=1)

        service_title = ctk.CTkFrame(
            service_section,
            fg_color="transparent",
        )
        service_title.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=14,
            pady=(12, 6),
        )
        service_title.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            service_title,
            text="Produtos e serviços",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#F8FAFC",
        ).grid(
            row=0,
            column=0,
            sticky="w",
        )

        ctk.CTkLabel(
            service_title,
            text="Informe os itens que fazem parte do orçamento.",
            font=ctk.CTkFont(size=10),
            text_color="#94A3B8",
        ).grid(
            row=1,
            column=0,
            sticky="w",
            pady=(2, 0),
        )

        columns_header = ctk.CTkFrame(
            service_section,
            fg_color="#111827",
            corner_radius=7,
        )
        columns_header.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=14,
            pady=(4, 2),
        )
        columns_header.grid_columnconfigure(0, weight=5)
        columns_header.grid_columnconfigure(1, weight=2)
        columns_header.grid_columnconfigure(2, weight=2)
        columns_header.grid_columnconfigure(3, weight=2)
        columns_header.grid_columnconfigure(4, weight=1)

        ctk.CTkLabel(
            columns_header,
            text="Nome do produto ou serviço",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#CBD5E1",
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=8,
            pady=8,
        )

        ctk.CTkLabel(
            columns_header,
            text="Quantidade",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#CBD5E1",
        ).grid(
            row=0,
            column=1,
            sticky="w",
            padx=8,
            pady=8,
        )

        ctk.CTkLabel(
            columns_header,
            text="Valor unitário",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#CBD5E1",
        ).grid(
            row=0,
            column=2,
            sticky="w",
            padx=8,
            pady=8,
        )

        ctk.CTkLabel(
            columns_header,
            text="Subtotal",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#CBD5E1",
        ).grid(
            row=0,
            column=3,
            sticky="w",
            padx=8,
            pady=8,
        )

        ctk.CTkLabel(
            columns_header,
            text="Ação",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#CBD5E1",
        ).grid(
            row=0,
            column=4,
            sticky="e",
            padx=8,
            pady=8,
        )

        self.services_container = ctk.CTkScrollableFrame(
            service_section,
            fg_color="#111827",
            height=220,
        )
        self.services_container.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=14,
            pady=(2, 6),
        )
        self.services_container.grid_columnconfigure(0, weight=1)

        self.service_rows: List[Dict] = []

        service_actions = ctk.CTkFrame(
            service_section,
            fg_color="transparent",
        )
        service_actions.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=14,
            pady=(4, 12),
        )
        service_actions.grid_columnconfigure(0, weight=1)

        if not readonly:
            ctk.CTkButton(
                service_actions,
                text="Escolher do catálogo",
                command=self._open_catalog_dialog,
                fg_color="#10B981",
                hover_color="#059669",
                height=38,
                width=190,
            ).grid(
                row=0,
                column=1,
                sticky="e",
                padx=(0, 8),
            )

            ctk.CTkButton(
                service_actions,
                text="+ Item personalizado",
                command=self._add_service_row,
                fg_color="#2563EB",
                hover_color="#1D4ED8",
                height=38,
                width=180,
            ).grid(
                row=0,
                column=2,
                sticky="e",
            )

        ctk.CTkLabel(layout, text="Observações", text_color="#d1d5db").grid(row=10, column=0, sticky="w", pady=4)
        self.observacoes_entry = ctk.CTkTextbox(layout, width=760, height=100, fg_color="#1f2937")
        self.observacoes_entry.grid(row=11, column=0, columnspan=2, sticky="ew", pady=4)
        if orcamento and orcamento.observacoes:
            self.observacoes_entry.insert("0.0", orcamento.observacoes)

        button_row = ctk.CTkFrame(
            layout,
            fg_color="#111827",
        )
        button_row.grid(
            row=12,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=12,
        )
        button_row.grid_columnconfigure(
            (0, 1, 2),
            weight=1,
        )

        if not readonly:
            ctk.CTkButton(
                button_row,
                text="Salvar",
                command=lambda: self._save_orcamento(
                    top,
                    clients,
                    orcamento,
                ),
                fg_color="#2563EB",
            ).grid(
                row=0,
                column=0,
                padx=6,
                pady=8,
                sticky="ew",
            )

        ctk.CTkButton(
            button_row,
            text="Fechar",
            command=self._close_active_dialog,
            fg_color="#6B7280",
        ).grid(
            row=0,
            column=1,
            padx=6,
            pady=8,
            sticky="ew",
        )

        if readonly:
            ctk.CTkButton(
                button_row,
                text="Duplicar",
                command=lambda: (
                    self._close_active_dialog(),
                    self.on_duplicate(),
                ),
                fg_color="#F59E0B",
            ).grid(
                row=0,
                column=2,
                padx=6,
                pady=8,
                sticky="ew",
            )

        if orcamento is None:
            self._add_service_row()
        else:
            for item in orcamento.servicos:
                self._add_service_row(item)

            self._update_total()

        if readonly:
            cliente_combo.configure(
                state="disabled"
            )

            for row in self.service_rows:
                row["servico"].configure(
                    state="disabled"
                )
                row["quantidade"].configure(
                    state="disabled"
                )
                row["valor_unitario"].configure(
                    state="disabled"
                )
                row["remove"].configure(
                    state="disabled"
                )

            self.observacoes_entry.configure(
                state="disabled"
            )

    def _open_catalog_dialog(self) -> None:
        products = list(get_produtos())

        if not products:
            messagebox.showinfo(
                "Catálogo vazio",
                (
                    "Nenhum produto foi cadastrado.\n\n"
                    "Abra a aba Produtos e cadastre "
                    "sua lista de preços."
                ),
                parent=self.active_dialog,
            )
            return

        parent_window = (
            self.active_dialog
            if self.active_dialog is not None
            else self.frame.winfo_toplevel()
        )

        dialog = ctk.CTkToplevel(parent_window)
        dialog.title("Escolher produto do catálogo")
        dialog.geometry("720x500")
        dialog.minsize(620, 420)
        dialog.configure(fg_color="#0B1120")
        dialog.transient(parent_window)
        dialog.grid_columnconfigure(0, weight=1)
        dialog.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(
            dialog,
            fg_color="#0F172A",
            corner_radius=10,
            border_width=1,
            border_color="#243041",
        )
        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=16,
            pady=(16, 8),
        )
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Catálogo de produtos",
            font=ctk.CTkFont(size=19, weight="bold"),
            text_color="#F8FAFC",
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            padx=16,
            pady=(14, 2),
        )

        ctk.CTkLabel(
            header,
            text=(
                "Dê dois cliques no produto ou "
                "selecione e clique em Adicionar."
            ),
            font=ctk.CTkFont(size=11),
            text_color="#94A3B8",
        ).grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="w",
            padx=16,
            pady=(0, 10),
        )

        search_var = ctk.StringVar()
        search_entry = ctk.CTkEntry(
            header,
            textvariable=search_var,
            placeholder_text="Pesquisar produto...",
            height=36,
            fg_color="#111827",
            border_color="#475569",
        )
        search_entry.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=(16, 6),
            pady=(0, 14),
        )

        table_card = ctk.CTkFrame(
            dialog,
            fg_color="#0F172A",
            corner_radius=10,
            border_width=1,
            border_color="#243041",
        )
        table_card.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=16,
            pady=8,
        )
        table_card.grid_columnconfigure(0, weight=1)
        table_card.grid_rowconfigure(0, weight=1)

        tree = ttk.Treeview(
            table_card,
            columns=("nome", "valor"),
            show="headings",
            selectmode="browse",
        )
        tree.heading("nome", text="Produto ou serviço")
        tree.heading("valor", text="Valor unitário")
        tree.column(
            "nome",
            width=430,
            minwidth=260,
            anchor="w",
        )
        tree.column(
            "valor",
            width=180,
            minwidth=130,
            anchor="center",
        )

        scrollbar = ttk.Scrollbar(
            table_card,
            orient="vertical",
            command=tree.yview,
        )
        tree.configure(
            yscrollcommand=scrollbar.set,
        )
        tree.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(10, 0),
            pady=10,
        )
        scrollbar.grid(
            row=0,
            column=1,
            sticky="ns",
            padx=(0, 10),
            pady=10,
        )

        product_map: Dict[int, Produto] = {}

        def format_currency(value: float) -> str:
            formatted = f"{float(value):,.2f}"
            formatted = (
                formatted
                .replace(",", "TEMP")
                .replace(".", ",")
                .replace("TEMP", ".")
            )
            return f"R$ {formatted}"

        def refresh_catalog() -> None:
            for item in tree.get_children():
                tree.delete(item)

            product_map.clear()
            search = search_var.get().strip() or None

            for product in get_produtos(search):
                product_map[product.id] = product
                tree.insert(
                    "",
                    "end",
                    iid=str(product.id),
                    values=(
                        product.nome,
                        format_currency(
                            product.valor_unitario
                        ),
                    ),
                )

        def close_dialog() -> None:
            dialog.destroy()

            if (
                self.active_dialog is not None
                and self.active_dialog.winfo_exists()
            ):
                self.active_dialog.after(
                    60,
                    self.active_dialog.grab_set,
                )

        def add_selected(_event=None) -> None:
            selection = tree.selection()

            if not selection:
                messagebox.showwarning(
                    "Selecione um produto",
                    "Selecione um produto do catálogo.",
                    parent=dialog,
                )
                return

            product_id = int(selection[0])
            product = product_map.get(product_id)

            if product is None:
                refresh_catalog()
                return

            self._add_service_row(
                {
                    "servico": product.nome,
                    "quantidade": 1,
                    "valor_unitario": (
                        product.valor_unitario
                    ),
                }
            )
            close_dialog()

        ctk.CTkButton(
            header,
            text="Pesquisar",
            command=refresh_catalog,
            width=100,
            height=36,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
        ).grid(
            row=2,
            column=1,
            padx=(6, 16),
            pady=(0, 14),
        )

        search_entry.bind(
            "<Return>",
            lambda _event: refresh_catalog(),
        )
        tree.bind("<Double-1>", add_selected)

        buttons = ctk.CTkFrame(
            dialog,
            fg_color="transparent",
        )
        buttons.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=16,
            pady=(8, 16),
        )
        buttons.grid_columnconfigure(0, weight=1)

        ctk.CTkButton(
            buttons,
            text="Adicionar selecionado",
            command=add_selected,
            width=180,
            height=38,
            fg_color="#10B981",
            hover_color="#059669",
        ).grid(
            row=0,
            column=1,
            padx=(0, 8),
        )

        ctk.CTkButton(
            buttons,
            text="Cancelar",
            command=close_dialog,
            width=110,
            height=38,
            fg_color="#475569",
            hover_color="#334155",
        ).grid(
            row=0,
            column=2,
        )

        dialog.protocol(
            "WM_DELETE_WINDOW",
            close_dialog,
        )

        refresh_catalog()
        search_entry.focus_set()
        dialog.after(100, dialog.grab_set)

    def _add_service_row(
        self,
        data: Optional[dict] = None,
    ) -> None:
        row_frame = ctk.CTkFrame(
            self.services_container,
            fg_color="#1F2937",
            corner_radius=8,
        )
        row_frame.grid_columnconfigure(0, weight=5)
        row_frame.grid_columnconfigure(1, weight=2)
        row_frame.grid_columnconfigure(2, weight=2)
        row_frame.grid_columnconfigure(3, weight=2)
        row_frame.grid_columnconfigure(4, weight=1)
        row_frame.pack(fill="x", pady=4, padx=4)

        servico_text = ctk.StringVar(value=(data.get("servico") if data else ""))
        quantidade_text = ctk.StringVar(value=str(data.get("quantidade", "")) if data else "")
        valor_text = ctk.StringVar(value=f"{data.get('valor_unitario', '')}" if data else "")
        subtotal_text = ctk.StringVar(value="R$ 0,00")

        entry_servico = ctk.CTkEntry(
            row_frame,
            textvariable=servico_text,
            placeholder_text="Ex.: Camiseta personalizada",
            fg_color="#111827",
            border_color="#475569",
            height=38,
        )
        entry_servico.grid(row=0, column=0, sticky="ew", padx=4, pady=4)
        entry_quantidade = ctk.CTkEntry(
            row_frame,
            textvariable=quantidade_text,
            placeholder_text="Ex.: 10",
            fg_color="#111827",
            border_color="#475569",
            height=38,
        )
        entry_quantidade.grid(row=0, column=1, sticky="ew", padx=4, pady=4)
        value_frame = ctk.CTkFrame(
            row_frame,
            fg_color="#111827",
            corner_radius=6,
            border_width=1,
            border_color="#475569",
            height=38,
        )
        value_frame.grid(
            row=0,
            column=2,
            sticky="ew",
            padx=4,
            pady=4,
        )
        value_frame.grid_columnconfigure(1, weight=1)
        value_frame.grid_propagate(False)

        ctk.CTkLabel(
            value_frame,
            text="R$",
            width=32,
            text_color="#94A3B8",
            font=ctk.CTkFont(size=11, weight="bold"),
        ).grid(
            row=0,
            column=0,
            padx=(8, 0),
            pady=1,
        )

        entry_valor = ctk.CTkEntry(
            value_frame,
            textvariable=valor_text,
            placeholder_text="35,00",
            fg_color="transparent",
            border_width=0,
            height=34,
        )
        entry_valor.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=(0, 4),
            pady=1,
        )

        subtotal_label = ctk.CTkLabel(
            row_frame,
            textvariable=subtotal_text,
            height=38,
            corner_radius=6,
            fg_color="#111827",
            text_color="#10B981",
            font=ctk.CTkFont(size=11, weight="bold"),
            anchor="w",
        )
        subtotal_label.grid(
            row=0,
            column=3,
            sticky="ew",
            padx=4,
            pady=4,
        )
        remove_button = ctk.CTkButton(
            row_frame,
            text="×",
            fg_color="#EF4444",
            hover_color="#DC2626",
            width=34,
            height=38,
            command=lambda: self._remove_service_row(
                row_frame
            ),
        )
        remove_button.grid(
            row=0,
            column=4,
            sticky="e",
            padx=4,
            pady=4,
        )

        for var in (quantidade_text, valor_text):
            var.trace_add("write", lambda *args: self._update_total())

        self.service_rows.append(
            {
                "frame": row_frame,
                "servico": entry_servico,
                "quantidade": entry_quantidade,
                "valor_unitario": entry_valor,
                "subtotal_var": subtotal_text,
                "subtotal_label": subtotal_label,
                "remove": remove_button,
            }
        )
        self._update_total()

    def _remove_service_row(self, frame: ctk.CTkFrame) -> None:
            for row in list(self.service_rows):
                if row["frame"] == frame:
                    row["frame"].destroy()
                    self.service_rows.remove(row)
                    break
            self._update_total()

    def _update_total(self) -> None:
        total = 0.0

        for row in self.service_rows:
            row["subtotal_var"].set("R$ 0,00")

            quantidade_texto = (
                row["quantidade"]
                .get()
                .strip()
                .replace(",", ".")
            )

            valor_texto = (
                row["valor_unitario"]
                .get()
                .strip()
                .replace("R$", "")
                .replace(" ", "")
                .replace(".", "")
                .replace(",", ".")
            )

            try:
                quantidade = (
                    float(quantidade_texto)
                    if quantidade_texto
                    else 0.0
                )

                valor = (
                    float(valor_texto)
                    if valor_texto
                    else 0.0
                )

            except ValueError:
                continue

            subtotal = quantidade * valor

            subtotal_formatado = (
                f"{subtotal:,.2f}"
                .replace(",", "TEMP")
                .replace(".", ",")
                .replace("TEMP", ".")
            )

            row["subtotal_var"].set(
                f"R$ {subtotal_formatado}"
            )

            total += subtotal

        valor_formatado = (
            f"{total:,.2f}"
            .replace(",", "TEMP")
            .replace(".", ",")
            .replace("TEMP", ".")
        )

        self.valor_total_var.set(
            f"R$ {valor_formatado}"
        )
    def _gather_service_items(
        self,
    ) -> List[dict]:
        items: List[dict] = []

        for indice, row in enumerate(
            self.service_rows,
            start=1,
        ):
            servico = (
                row["servico"]
                .get()
                .strip()
            )

            quantidade_texto = (
                row["quantidade"]
                .get()
                .strip()
            )

            valor_texto = (
                row["valor_unitario"]
                .get()
                .strip()
                .replace("R$", "")
                .replace(".", "")
                .replace(",", ".")
            )

            if not servico:
                raise ValueError(
                    f"Informe o nome do serviço {indice}."
                )

            try:
                quantidade = int(quantidade_texto)
            except ValueError:
                raise ValueError(
                    f"A quantidade do serviço {indice} é inválida."
                )

            if quantidade <= 0:
                raise ValueError(
                    f"A quantidade do serviço {indice} "
                    "deve ser maior que zero."
                )

            try:
                valor_unitario = float(valor_texto)
            except ValueError:
                raise ValueError(
                    f"O valor do serviço {indice} é inválido."
                )

            if valor_unitario < 0:
                raise ValueError(
                    f"O valor do serviço {indice} "
                    "não pode ser negativo."
                )

            items.append(
                {
                    "servico": servico,
                    "quantidade": quantidade,
                    "valor_unitario": valor_unitario,
                }
            )

        if not items:
            raise ValueError(
                "Adicione pelo menos um serviço."
            )

        return items
    def _show_feedback(
        self,
        titulo: str,
        mensagem: str,
        tipo: str = "info",
        parent=None,
    ) -> None:
        janela_principal = (
            parent
            if parent is not None
            else self.frame.winfo_toplevel()
        )

        cores = {
            "success": "#10B981",
            "warning": "#F59E0B",
            "error": "#EF4444",
            "info": "#2563EB",
        }

        icones = {
            "success": "✓",
            "warning": "!",
            "error": "×",
            "info": "i",
        }

        cor = cores.get(tipo, cores["info"])
        icone = icones.get(tipo, icones["info"])

        dialog = ctk.CTkToplevel(
            janela_principal
        )
        dialog.title(titulo)
        dialog.geometry("450x250")
        dialog.resizable(False, False)
        dialog.configure(fg_color="#0B1120")
        dialog.transient(janela_principal)

        dialog.grid_columnconfigure(0, weight=1)
        dialog.grid_rowconfigure(0, weight=1)

        card = ctk.CTkFrame(
            dialog,
            fg_color="#111827",
            corner_radius=14,
        )
        card.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=18,
            pady=18,
        )

        icone_label = ctk.CTkLabel(
            card,
            text=icone,
            width=52,
            height=52,
            corner_radius=26,
            fg_color=cor,
            text_color="#FFFFFF",
            font=ctk.CTkFont(
                size=28,
                weight="bold",
            ),
        )
        icone_label.pack(pady=(22, 12))

        ctk.CTkLabel(
            card,
            text=titulo,
            text_color="#F8FAFC",
            font=ctk.CTkFont(
                size=19,
                weight="bold",
            ),
        ).pack()

        ctk.CTkLabel(
            card,
            text=mensagem,
            text_color="#CBD5E1",
            font=ctk.CTkFont(size=13),
            wraplength=370,
            justify="center",
        ).pack(
            padx=24,
            pady=(8, 16),
        )

        ctk.CTkButton(
            card,
            text="Entendido",
            command=dialog.destroy,
            width=130,
            height=38,
            fg_color=cor,
            hover_color=cor,
        ).pack(pady=(0, 20))

        dialog.update_idletasks()

        largura = dialog.winfo_width()
        altura = dialog.winfo_height()

        x = (
            janela_principal.winfo_rootx()
            + (
                janela_principal.winfo_width()
                - largura
            )
            // 2
        )

        y = (
            janela_principal.winfo_rooty()
            + (
                janela_principal.winfo_height()
                - altura
            )
            // 2
        )

        dialog.geometry(
            f"{largura}x{altura}+{x}+{y}"
        )

        dialog.after(100, dialog.grab_set)
    def _save_orcamento(
        self,
        top,
        clients: Dict[str, int],
        orcamento: Optional[Orcamento],
    ) -> None:
        cliente_key = self.cliente_var.get()
        cliente_id = clients.get(cliente_key)

        if cliente_id is None:
            self._show_feedback(
                titulo="Cliente obrigatório",
                mensagem="Selecione um cliente válido.",
                tipo="warning",
                parent=top,
            )
            return

        descricao = (
            self.descricao_var
            .get()
            .strip()
        )

        if not descricao:
            self._show_feedback(
                titulo="Descrição obrigatória",
                mensagem=(
                    "Informe uma descrição "
                    "para o orçamento."
                ),
                tipo="warning",
                parent=top,
            )
            return

        forma_pagamento = (
            self.forma_pagamento_var
            .get()
            .strip()
        )

        if not forma_pagamento:
            self._show_feedback(
                titulo="Forma de pagamento",
                mensagem=(
                    "Selecione uma forma "
                    "de pagamento."
                ),
                tipo="warning",
                parent=top,
            )
            return

        prazo = (
            self.prazo_var
            .get()
            .strip()
        )

        if not prazo:
            self._show_feedback(
                titulo="Prazo obrigatório",
                mensagem="Informe o prazo de entrega.",
                tipo="warning",
                parent=top,
            )
            return

        validade = (
            self.validade_var
            .get()
            .strip()
        )

        if not validade:
            self._show_feedback(
                titulo="Validade obrigatória",
                mensagem=(
                    "Informe a validade "
                    "do orçamento."
                ),
                tipo="warning",
                parent=top,
            )
            return

        try:
            servicos = self._gather_service_items()

        except ValueError as erro:
            self._show_feedback(
                titulo="Serviços inválidos",
                mensagem=str(erro),
                tipo="warning",
                parent=top,
            )
            return

        observacoes = (
            self.observacoes_entry
            .get("0.0", "end")
            .strip()
        )

        orcamento_id = (
            orcamento.id
            if orcamento is not None
            else None
        )

        confirmar = messagebox.askyesno(
            "Salvar orçamento",
            (
                "Deseja salvar as informações "
                "deste orçamento?"
            ),
            parent=top,
        )

        if not confirmar:
            return

        try:
            self.controller.salvar_orcamento(
                cliente_id=cliente_id,
                servicos=servicos,
                desconto=0.0,
                descricao=descricao,
                prazo=prazo,
                validade=validade,
                forma_pagamento=forma_pagamento,
                observacoes=observacoes,
                status=(
                    self.status_var
                    .get()
                    .strip()
                    or "Rascunho"
                ),
                orcamento_id=orcamento_id,
            )

            self.refresh(
                self.search_var.get().strip()
                or None
            )

            self._close_active_dialog()

            self._show_feedback(
                titulo="Orçamento salvo",
                mensagem=(
                    "O orçamento foi salvo "
                    "com sucesso."
                ),
                tipo="success",
            )

        except ValueError as erro:
            self._show_feedback(
                titulo="Não foi possível salvar",
                mensagem=str(erro),
                tipo="warning",
                parent=top,
            )

        except Exception as erro:
            LOGGER.exception(
                "Erro inesperado ao salvar o orçamento."
            )
            self._show_feedback(
                titulo="Erro inesperado",
                mensagem=(
                    "Ocorreu um erro ao salvar "
                    f"o orçamento.\n\n{erro}"
                ),
                tipo="error",
                parent=top,
            )

    def on_duplicate(self) -> None:
        if self.selected_orcamento_id is None:
            messagebox.showwarning(
                "Aviso",
                "Selecione um orçamento para duplicar.",
            )
            return
        try:
            self.controller.duplicar_orcamento(
                self.selected_orcamento_id
            )
        except ValueError as exc:
            messagebox.showerror("Erro", str(exc))
            return
        self.refresh(self.search_var.get().strip() or None)
        messagebox.showinfo(
            "Sucesso",
            "Orçamento duplicado como rascunho.",
        )

    def on_approve(self) -> None:
        if self.selected_orcamento_id is None:
            messagebox.showwarning(
                "Aviso",
                "Selecione um orçamento para aprovar.",
            )
            return

        dialog = ctk.CTkInputDialog(
            title="Registrar aceite",
            text=(
                "Digite o nome da pessoa que aprovou "
                "o orçamento:"
            ),
        )
        accepted_by = dialog.get_input()
        if accepted_by is None:
            return

        try:
            pedido_id = self.controller.aprovar_orcamento(
                self.selected_orcamento_id,
                aceito_por=accepted_by.strip() or "Cliente",
            )
        except ValueError as exc:
            messagebox.showerror("Erro", str(exc))
            return

        self.refresh(self.search_var.get().strip() or None)
        messagebox.showinfo(
            "Orçamento aprovado",
            (
                "O aceite foi registrado e o pedido "
                f"ID {pedido_id} foi criado automaticamente."
            ),
        )

    @staticmethod
    def _get_pdf_folder() -> Path:
        settings = SettingsService().carregar()
        folder = Path(settings["pdf_pasta"]).expanduser()
        folder.mkdir(
            parents=True,
            exist_ok=True,
        )
        return folder

    def _open_pdf_folder(self) -> None:
        folder = self._get_pdf_folder()

        try:
            os.startfile(str(folder))
        except OSError as error:
            messagebox.showerror(
                "Não foi possível abrir a pasta",
                (
                    "A pasta existe neste endereço:\n\n"
                    f"{folder}\n\n"
                    f"Detalhes: {error}"
                ),
            )

    def on_generate_pdf(self) -> None:
            if self.selected_orcamento_id is None:
                messagebox.showwarning("Aviso", "Selecione um orçamento para gerar PDF.")
                return
            try:
                path = self.controller.gerar_pdf(
                    self.selected_orcamento_id,
                    destino=None,
                    logo_path=None,
                )
            except ModuleNotFoundError:
                messagebox.showerror("Erro", "Biblioteca 'fpdf' não encontrada. Instale com pip install fpdf.")
                return
            except Exception as exc:
                messagebox.showerror("Erro", str(exc))
                return

            pdf_path = Path(path)

            try:
                os.startfile(str(pdf_path))
            except OSError:
                self._open_pdf_folder()

            messagebox.showinfo(
                "PDF gerado",
                (
                    "O orçamento foi gerado e aberto.\n\n"
                    f"Arquivo:\n{pdf_path.name}"
                ),
            )

    def on_send_whatsapp(self) -> None:
        if self.selected_orcamento_id is None:
            messagebox.showwarning(
                "Aviso",
                "Selecione um orçamento para enviar.",
            )
            return

        orcamento = self.controller.get_orcamento_por_id(
            self.selected_orcamento_id
        )
        if orcamento is None:
            messagebox.showerror(
                "Erro",
                "Orçamento não encontrado.",
            )
            return

        cliente = self.cliente_controller.get_cliente_por_id(
            orcamento.cliente_id
        )
        phone = ""
        if cliente is not None:
            phone = cliente.whatsapp or cliente.telefone or ""
        digits = "".join(character for character in phone if character.isdigit())
        if len(digits) in {10, 11}:
            digits = f"55{digits}"
        if len(digits) < 12:
            messagebox.showwarning(
                "WhatsApp não cadastrado",
                (
                    "Cadastre um WhatsApp válido para o cliente "
                    "antes de enviar o orçamento."
                ),
            )
            return

        try:
            pdf_path = Path(
                self.controller.gerar_pdf(
                    self.selected_orcamento_id,
                    destino=None,
                    logo_path=None,
                )
            )
        except Exception as error:
            messagebox.showerror(
                "Não foi possível gerar o PDF",
                str(error),
            )
            return

        message = (
            f"Olá, {orcamento.cliente_nome}! "
            f"Segue o orçamento {orcamento.numero} "
            f"(versão {orcamento.versao}) do Studio MD, "
            f"no valor de R$ {orcamento.valor_total:,.2f}. "
            "O PDF já está pronto para ser anexado."
        )
        url = f"https://wa.me/{digits}?text={quote(message)}"

        try:
            subprocess.Popen(
                ["explorer.exe", f"/select,{pdf_path}"],
                creationflags=(
                    subprocess.CREATE_NO_WINDOW
                    if hasattr(subprocess, "CREATE_NO_WINDOW")
                    else 0
                ),
            )
        except OSError:
            self._open_pdf_folder()

        webbrowser.open(url)
        messagebox.showinfo(
            "WhatsApp aberto",
            (
                "A conversa e a pasta do PDF foram abertas.\n\n"
                "Agora arraste o PDF para a conversa e envie."
            ),
        )

    def on_history(self) -> None:
        if self.selected_orcamento_id is None:
            messagebox.showwarning(
                "Aviso",
                "Selecione um orçamento para ver o histórico.",
            )
            return

        versions = list(
            self.controller.buscar_versoes(
                self.selected_orcamento_id
            )
        )
        if not versions:
            messagebox.showinfo(
                "Histórico",
                "Nenhuma versão foi encontrada.",
            )
            return

        dialog = ctk.CTkToplevel(self.frame)
        dialog.title("Histórico do orçamento")
        dialog.geometry("760x430")
        dialog.minsize(680, 360)
        dialog.transient(self.frame.winfo_toplevel())
        dialog.configure(fg_color="#111827")
        dialog.grid_columnconfigure(0, weight=1)
        dialog.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            dialog,
            text="Histórico de versões",
            font=ctk.CTkFont(size=21, weight="bold"),
            text_color="#F8FAFC",
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=20,
            pady=(18, 10),
        )

        tree = ttk.Treeview(
            dialog,
            columns=(
                "versao",
                "data",
                "status",
                "valor",
                "aceite",
            ),
            show="headings",
        )
        headings = {
            "versao": "Versão",
            "data": "Data",
            "status": "Status",
            "valor": "Valor",
            "aceite": "Aceite",
        }
        widths = {
            "versao": 80,
            "data": 150,
            "status": 130,
            "valor": 120,
            "aceite": 180,
        }
        for column in tree["columns"]:
            tree.heading(column, text=headings[column])
            tree.column(
                column,
                width=widths[column],
                anchor="center",
            )
        tree.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=20,
            pady=(0, 12),
        )

        for version in versions:
            data = version.dados
            value = float(data.get("valor_total", 0.0) or 0.0)
            tree.insert(
                "",
                "end",
                values=(
                    f"v{version.versao}",
                    version.criado_em,
                    data.get("status", ""),
                    f"R$ {value:,.2f}",
                    data.get("aceito_por", "") or "-",
                ),
            )

        ctk.CTkButton(
            dialog,
            text="Fechar",
            command=dialog.destroy,
            width=120,
            fg_color="#475569",
            hover_color="#334155",
        ).grid(
            row=2,
            column=0,
            sticky="e",
            padx=20,
            pady=(0, 16),
        )
        dialog.after(100, dialog.grab_set)

    def on_create_order(self) -> None:
            if self.selected_orcamento_id is None:
                messagebox.showwarning("Aviso", "Selecione um orçamento aprovado para criar pedido.")
                return
            try:
                pedido_id = self.controller.criar_pedido_a_partir_do_orcamento(self.selected_orcamento_id)
            except ValueError as exc:
                messagebox.showerror("Erro", str(exc))
                return
            messagebox.showinfo("Sucesso", f"Pedido criado com ID {pedido_id}.")


__all__ = ["OrcamentosView"]
