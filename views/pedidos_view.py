from datetime import date
from typing import Optional

import customtkinter as ctk
from tkinter import messagebox, ttk

from database.db import (
    Pedido,
    add_pagamento,
    get_pagamentos,
    get_pedido_por_id,
    get_pedidos,
    update_pedido,
)


class PedidosView:
    BG = "#111827"
    PANEL = "#0F172A"
    BORDER = "#243041"
    TEXT = "#F8FAFC"
    MUTED = "#94A3B8"
    BLUE = "#2563EB"
    GREEN = "#10B981"
    YELLOW = "#F59E0B"
    RED = "#EF4444"

    PENDING_PAYMENT_STATUSES = {
        "aguardando pagamento",
        "pagamento pendente",
        "pagamento parcial",
        "pendente",
    }

    PAYMENT_METHODS = (
        "PIX",
        "Dinheiro",
        "Cartão de crédito",
        "Cartão de débito",
        "Transferência",
        "Boleto",
        "Outro",
    )

    COLUMNS = (
        "id",
        "numero",
        "cliente",
        "descricao",
        "status",
        "pagamento",
        "prazo",
        "valor_total",
        "valor_recebido",
        "saldo",
    )

    def __init__(self, parent) -> None:
        self.parent = parent
        self.search_var = ctk.StringVar()
        self.total_var = ctk.StringVar(
            value="0 pedidos encontrados"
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

        self._configurar_estilo()
        self._criar_interface()
        self.refresh()

    def _configurar_estilo(self) -> None:
        style = ttk.Style()

        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure(
            "Pedidos.Treeview",
            background=self.PANEL,
            foreground="#E2E8F0",
            fieldbackground=self.PANEL,
            borderwidth=0,
            rowheight=34,
            font=("Segoe UI", 10),
        )

        style.configure(
            "Pedidos.Treeview.Heading",
            background="#1E293B",
            foreground=self.TEXT,
            borderwidth=0,
            relief="flat",
            font=("Segoe UI", 10, "bold"),
        )

        style.map(
            "Pedidos.Treeview",
            background=[("selected", self.BLUE)],
            foreground=[("selected", "#FFFFFF")],
        )

    def _criar_interface(self) -> None:
        self.frame.grid_columnconfigure(0, weight=1)
        self.frame.grid_rowconfigure(2, weight=1)

        self._criar_cabecalho()
        self._criar_pesquisa()
        self._criar_tabela()
        self._criar_acoes()

    def _criar_cabecalho(self) -> None:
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
            text="Pedidos",
            font=ctk.CTkFont(size=25, weight="bold"),
            text_color=self.TEXT,
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_area,
            text=(
                "Acompanhe a produção, os prazos "
                "e os pagamentos."
            ),
            font=ctk.CTkFont(size=13),
            text_color=self.MUTED,
        ).pack(
            anchor="w",
            pady=(4, 0),
        )

        ctk.CTkButton(
            header,
            text="+ Novo pedido",
            command=self.novo_pedido,
            width=145,
            height=40,
            fg_color=self.GREEN,
            hover_color="#059669",
            font=ctk.CTkFont(size=12, weight="bold"),
        ).grid(
            row=0,
            column=1,
            sticky="e",
        )

    def _criar_pesquisa(self) -> None:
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
            placeholder_text=(
                "Pesquisar por número, cliente, "
                "status ou prazo..."
            ),
            height=38,
            fg_color="#111827",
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
            lambda _event: self.pesquisar(),
        )

        ctk.CTkButton(
            search_card,
            text="Pesquisar",
            command=self.pesquisar,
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
            command=self.limpar_pesquisa,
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

    def _criar_tabela(self) -> None:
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

        top = ctk.CTkFrame(
            table_card,
            fg_color="transparent",
        )
        top.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=14,
            pady=(12, 8),
        )
        top.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top,
            text="Lista de pedidos",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=self.TEXT,
        ).grid(
            row=0,
            column=0,
            sticky="w",
        )

        ctk.CTkLabel(
            top,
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
            columns=self.COLUMNS,
            show="headings",
            style="Pedidos.Treeview",
            selectmode="browse",
        )

        headings = {
            "id": "ID",
            "numero": "Pedido",
            "cliente": "Cliente",
            "descricao": "Descrição",
            "status": "Produção",
            "pagamento": "Pagamento",
            "prazo": "Prazo",
            "valor_total": "Valor",
            "valor_recebido": "Recebido",
            "saldo": "Saldo",
        }

        widths = {
            "id": 45,
            "numero": 105,
            "cliente": 150,
            "descricao": 170,
            "status": 125,
            "pagamento": 100,
            "prazo": 95,
            "valor_total": 100,
            "valor_recebido": 100,
            "saldo": 100,
        }

        for column in self.COLUMNS:
            self.tree.heading(
                column,
                text=headings[column],
            )
            self.tree.column(
                column,
                width=widths[column],
                minwidth=widths[column],
                anchor=(
                    "center"
                    if column in {
                        "id",
                        "numero",
                        "status",
                        "pagamento",
                        "prazo",
                        "valor_total",
                        "valor_recebido",
                        "saldo",
                    }
                    else "w"
                ),
            )

        self.tree.tag_configure(
            "pago",
            foreground="#6EE7B7",
        )
        self.tree.tag_configure(
            "parcial",
            foreground="#FCD34D",
        )

        vertical_scroll = ttk.Scrollbar(
            tree_frame,
            orient="vertical",
            command=self.tree.yview,
        )
        horizontal_scroll = ttk.Scrollbar(
            tree_frame,
            orient="horizontal",
            command=self.tree.xview,
        )

        self.tree.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set,
        )

        self.tree.grid(
            row=0,
            column=0,
            sticky="nsew",
        )
        vertical_scroll.grid(
            row=0,
            column=1,
            sticky="ns",
        )
        horizontal_scroll.grid(
            row=1,
            column=0,
            sticky="ew",
        )

        self.empty_label = ctk.CTkLabel(
            tree_frame,
            text=(
                "Nenhum pedido encontrado\n\n"
                "Crie um pedido a partir de um "
                "orçamento aprovado."
            ),
            font=ctk.CTkFont(size=14),
            text_color=self.MUTED,
            justify="center",
        )

    def _criar_acoes(self) -> None:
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
            text="Registrar pagamento",
            command=self.confirmar_pagamento,
            width=180,
            height=40,
            fg_color=self.GREEN,
            hover_color="#059669",
            font=ctk.CTkFont(size=12, weight="bold"),
        ).pack(
            side="left",
            padx=(0, 8),
        )

        ctk.CTkButton(
            actions,
            text="Histórico financeiro",
            command=self.ver_historico_pagamentos,
            width=165,
            height=40,
            fg_color="#8B5CF6",
            hover_color="#7C3AED",
            font=ctk.CTkFont(size=12, weight="bold"),
        ).pack(
            side="left",
            padx=(0, 8),
        )

        ctk.CTkButton(
            actions,
            text="Marcar como concluído",
            command=self.marcar_como_concluido,
            width=180,
            height=40,
            fg_color=self.BLUE,
            hover_color="#1D4ED8",
            font=ctk.CTkFont(size=12, weight="bold"),
        ).pack(
            side="left",
            padx=(0, 8),
        )

        ctk.CTkButton(
            actions,
            text="Atualizar",
            command=self.refresh,
            width=110,
            height=40,
            fg_color="#475569",
            hover_color="#334155",
        ).pack(side="left")

    def refresh(self, termo: str | None = None) -> None:
        if termo is None:
            termo = self.search_var.get().strip() or None

        pedidos = list(get_pedidos(termo))

        for item in self.tree.get_children():
            self.tree.delete(item)

        for pedido in pedidos:
            payment_status, tag = (
                self._obter_status_pagamento(pedido)
            )

            self.tree.insert(
                "",
                "end",
                iid=str(pedido.id),
                values=(
                    pedido.id,
                    pedido.pedido_numero,
                    pedido.cliente_nome,
                    pedido.descricao or "",
                    pedido.status or "",
                    payment_status,
                    pedido.prazo or "",
                    self._formatar_moeda(
                        pedido.valor_total
                    ),
                    self._formatar_moeda(
                        pedido.valor_recebido
                    ),
                    self._formatar_moeda(
                        pedido.saldo_pendente
                    ),
                ),
                tags=(tag,),
            )

        quantity = len(pedidos)
        self.total_var.set(
            (
                "1 pedido encontrado"
                if quantity == 1
                else f"{quantity} pedidos encontrados"
            )
        )

        if pedidos:
            self.empty_label.place_forget()
        else:
            self.empty_label.place(
                relx=0.5,
                rely=0.5,
                anchor="center",
            )

    def pesquisar(self) -> None:
        self.refresh(
            self.search_var.get().strip() or None
        )

    def limpar_pesquisa(self) -> None:
        self.search_var.set("")
        self.refresh(termo=None)

    def _obter_id_selecionado(self) -> int | None:
        selection = self.tree.selection()

        if not selection:
            messagebox.showwarning(
                "Selecione um pedido",
                (
                    "Selecione um pedido na tabela "
                    "antes de continuar."
                ),
            )
            return None

        return int(selection[0])

    def _confirmar_pagamento_total_legado(self) -> None:
        pedido_id = self._obter_id_selecionado()
        if pedido_id is None:
            return

        pedido = get_pedido_por_id(pedido_id)
        if pedido is None:
            messagebox.showerror(
                "Pedido não encontrado",
                (
                    "Esse pedido não foi encontrado. "
                    "Atualize a lista e tente novamente."
                ),
            )
            self.refresh()
            return

        total = max(0.0, float(pedido.valor_total or 0.0))
        recebido = max(
            0.0,
            float(pedido.valor_recebido or 0.0),
        )

        if total <= 0:
            messagebox.showwarning(
                "Pedido sem valor",
                (
                    "Informe um valor maior que zero "
                    "antes de confirmar o pagamento."
                ),
            )
            return

        if recebido >= total:
            messagebox.showinfo(
                "Pagamento já confirmado",
                (
                    "Esse pedido já está totalmente pago.\n\n"
                    "Nenhum valor foi adicionado novamente."
                ),
            )
            return

        confirmed = messagebox.askyesno(
            "Confirmar pagamento",
            (
                f"Pedido: {pedido.pedido_numero}\n"
                f"Cliente: {pedido.cliente_nome}\n"
                f"Valor: {self._formatar_moeda(total)}\n\n"
                "Confirmar que o pagamento total "
                "foi recebido?"
            ),
        )

        if not confirmed:
            return

        current_status = (pedido.status or "").strip()
        normalized_status = current_status.casefold()

        new_status = current_status
        if (
            not new_status
            or normalized_status
            in self.PENDING_PAYMENT_STATUSES
        ):
            new_status = "Pago"

        try:
            update_pedido(
                pedido_id=pedido.id,
                orcamento_id=pedido.orcamento_id,
                orcamento_numero=pedido.orcamento_numero,
                cliente_id=pedido.cliente_id,
                cliente_nome=pedido.cliente_nome,
                descricao=pedido.descricao,
                servicos=pedido.servicos,
                valor_total=total,
                valor_recebido=total,
                saldo_pendente=0.0,
                data_inicio=pedido.data_inicio,
                prazo=pedido.prazo,
                prioridade=pedido.prioridade,
                status=new_status,
                observacoes=pedido.observacoes,
                checklist=pedido.checklist,
            )

        except Exception as error:
            messagebox.showerror(
                "Erro ao confirmar pagamento",
                (
                    "Não foi possível confirmar "
                    f"o pagamento.\n\n{error}"
                ),
            )
            return

        self.refresh()

        messagebox.showinfo(
            "Pagamento confirmado",
            (
                "Pagamento confirmado com sucesso.\n\n"
                f"{self._formatar_moeda(total)} foi "
                "adicionado aos valores recebidos "
                "do Dashboard."
            ),
        )

    def confirmar_pagamento(self) -> None:
        pedido_id = self._obter_id_selecionado()
        if pedido_id is None:
            return

        pedido = get_pedido_por_id(pedido_id)
        if pedido is None:
            messagebox.showerror(
                "Pedido não encontrado",
                "Atualize a lista e tente novamente.",
            )
            return

        saldo = max(
            0.0,
            float(pedido.valor_total or 0.0)
            - float(pedido.valor_recebido or 0.0),
        )
        if saldo <= 0.009:
            messagebox.showinfo(
                "Pedido pago",
                "Esse pedido já está totalmente pago.",
            )
            return

        dialog = ctk.CTkToplevel(self.frame)
        dialog.title("Registrar pagamento")
        dialog.geometry("520x470")
        dialog.resizable(False, False)
        dialog.transient(self.frame.winfo_toplevel())
        dialog.configure(fg_color=self.BG)
        dialog.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            dialog,
            text="Registrar pagamento",
            font=ctk.CTkFont(size=21, weight="bold"),
            text_color=self.TEXT,
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=24,
            pady=(22, 4),
        )
        ctk.CTkLabel(
            dialog,
            text=(
                f"{pedido.pedido_numero} - {pedido.cliente_nome}\n"
                f"Saldo pendente: {self._formatar_moeda(saldo)}"
            ),
            text_color=self.MUTED,
            justify="left",
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=24,
            pady=(0, 14),
        )

        form = ctk.CTkFrame(
            dialog,
            fg_color=self.PANEL,
            corner_radius=10,
            border_width=1,
            border_color=self.BORDER,
        )
        form.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=24,
            pady=4,
        )
        form.grid_columnconfigure(1, weight=1)

        amount_var = ctk.StringVar(
            value=f"{saldo:.2f}".replace(".", ",")
        )
        method_var = ctk.StringVar(value="PIX")
        date_var = ctk.StringVar(
            value=date.today().strftime("%d/%m/%Y")
        )

        fields = (
            ("Valor recebido", amount_var),
            ("Data", date_var),
        )
        for row, (label, variable) in enumerate(fields):
            ctk.CTkLabel(
                form,
                text=label,
                text_color=self.MUTED,
            ).grid(
                row=row,
                column=0,
                sticky="w",
                padx=(16, 10),
                pady=8,
            )
            ctk.CTkEntry(
                form,
                textvariable=variable,
                fg_color="#111827",
                border_color="#334155",
            ).grid(
                row=row,
                column=1,
                sticky="ew",
                padx=(0, 16),
                pady=8,
            )

        ctk.CTkLabel(
            form,
            text="Forma",
            text_color=self.MUTED,
        ).grid(
            row=2,
            column=0,
            sticky="w",
            padx=(16, 10),
            pady=8,
        )
        ctk.CTkOptionMenu(
            form,
            values=list(self.PAYMENT_METHODS),
            variable=method_var,
            fg_color="#1E293B",
            button_color=self.BLUE,
        ).grid(
            row=2,
            column=1,
            sticky="ew",
            padx=(0, 16),
            pady=8,
        )

        ctk.CTkLabel(
            form,
            text="Observação",
            text_color=self.MUTED,
        ).grid(
            row=3,
            column=0,
            sticky="nw",
            padx=(16, 10),
            pady=8,
        )
        observation = ctk.CTkTextbox(
            form,
            height=70,
            fg_color="#111827",
            border_width=1,
            border_color="#334155",
        )
        observation.grid(
            row=3,
            column=1,
            sticky="ew",
            padx=(0, 16),
            pady=(8, 16),
        )

        def save_payment() -> None:
            raw = (
                amount_var.get()
                .replace("R$", "")
                .replace(" ", "")
            )
            if "," in raw:
                raw = raw.replace(".", "").replace(",", ".")
            try:
                value = round(float(raw), 2)
            except ValueError:
                messagebox.showwarning(
                    "Valor inválido",
                    "Informe um valor como 250,00.",
                    parent=dialog,
                )
                return

            try:
                add_pagamento(
                    pedido_id=pedido.id,
                    valor=value,
                    forma=method_var.get(),
                    data_pagamento=date_var.get().strip(),
                    observacao=observation.get(
                        "1.0",
                        "end",
                    ).strip(),
                )
            except ValueError as error:
                messagebox.showwarning(
                    "Pagamento inválido",
                    str(error),
                    parent=dialog,
                )
                return
            except Exception as error:
                messagebox.showerror(
                    "Erro ao registrar pagamento",
                    str(error),
                    parent=dialog,
                )
                return

            dialog.destroy()
            self.refresh()
            messagebox.showinfo(
                "Pagamento registrado",
                (
                    f"{self._formatar_moeda(value)} foi adicionado "
                    "ao histórico e ao Dashboard."
                ),
            )

        buttons = ctk.CTkFrame(
            dialog,
            fg_color="transparent",
        )
        buttons.grid(
            row=3,
            column=0,
            sticky="e",
            padx=24,
            pady=18,
        )
        ctk.CTkButton(
            buttons,
            text="Cancelar",
            command=dialog.destroy,
            width=100,
            fg_color="#475569",
            hover_color="#334155",
        ).pack(side="left", padx=5)
        ctk.CTkButton(
            buttons,
            text="Salvar pagamento",
            command=save_payment,
            width=150,
            fg_color=self.GREEN,
            hover_color="#059669",
        ).pack(side="left", padx=5)
        dialog.after(100, dialog.grab_set)

    def ver_historico_pagamentos(self) -> None:
        pedido_id = self._obter_id_selecionado()
        if pedido_id is None:
            return

        pedido = get_pedido_por_id(pedido_id)
        payments = get_pagamentos(pedido_id)

        dialog = ctk.CTkToplevel(self.frame)
        dialog.title("Histórico financeiro")
        dialog.geometry("760x430")
        dialog.minsize(680, 360)
        dialog.transient(self.frame.winfo_toplevel())
        dialog.configure(fg_color=self.BG)
        dialog.grid_columnconfigure(0, weight=1)
        dialog.grid_rowconfigure(1, weight=1)

        title = (
            f"Histórico - {pedido.pedido_numero}"
            if pedido is not None
            else "Histórico financeiro"
        )
        ctk.CTkLabel(
            dialog,
            text=title,
            font=ctk.CTkFont(size=21, weight="bold"),
            text_color=self.TEXT,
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
                "data",
                "forma",
                "valor",
                "observacao",
            ),
            show="headings",
        )
        for column, text, width in (
            ("data", "Data", 120),
            ("forma", "Forma", 150),
            ("valor", "Valor", 120),
            ("observacao", "Observação", 300),
        ):
            tree.heading(column, text=text)
            tree.column(
                column,
                width=width,
                anchor=(
                    "e" if column == "valor" else "w"
                ),
            )
        tree.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=20,
            pady=(0, 12),
        )
        for payment in payments:
            tree.insert(
                "",
                "end",
                values=(
                    payment.data_pagamento,
                    payment.forma,
                    self._formatar_moeda(payment.valor),
                    payment.observacao or "",
                ),
            )

        if not payments:
            tree.insert(
                "",
                "end",
                values=(
                    "-",
                    "-",
                    "Nenhum pagamento",
                    "",
                ),
            )

        ctk.CTkButton(
            dialog,
            text="Fechar",
            command=dialog.destroy,
            width=110,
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

    def marcar_como_concluido(self) -> None:
        pedido_id = self._obter_id_selecionado()
        if pedido_id is None:
            return

        pedido = get_pedido_por_id(pedido_id)
        if pedido is None:
            messagebox.showerror(
                "Pedido não encontrado",
                (
                    "Esse pedido não foi encontrado. "
                    "Atualize a lista e tente novamente."
                ),
            )
            self.refresh()
            return

        current_status = (pedido.status or "").strip()
        if current_status.casefold() in {
            "concluído",
            "concluido",
            "finalizado",
        }:
            messagebox.showinfo(
                "Pedido já concluído",
                "Esse pedido já está marcado como concluído.",
            )
            return

        confirmed = messagebox.askyesno(
            "Concluir pedido",
            (
                f"Pedido: {pedido.pedido_numero}\n"
                f"Cliente: {pedido.cliente_nome}\n\n"
                "Confirmar que esse pedido foi concluído?"
            ),
        )

        if not confirmed:
            return

        try:
            update_pedido(
                pedido_id=pedido.id,
                orcamento_id=pedido.orcamento_id,
                orcamento_numero=pedido.orcamento_numero,
                cliente_id=pedido.cliente_id,
                cliente_nome=pedido.cliente_nome,
                descricao=pedido.descricao,
                servicos=pedido.servicos,
                valor_total=pedido.valor_total,
                valor_recebido=pedido.valor_recebido,
                saldo_pendente=pedido.saldo_pendente,
                data_inicio=pedido.data_inicio,
                prazo=pedido.prazo,
                prioridade=pedido.prioridade,
                status="Concluído",
                observacoes=pedido.observacoes,
                checklist=pedido.checklist,
            )

        except Exception as error:
            messagebox.showerror(
                "Erro ao concluir pedido",
                (
                    "Não foi possível concluir "
                    f"o pedido.\n\n{error}"
                ),
            )
            return

        self.refresh()

        messagebox.showinfo(
            "Pedido concluído",
            (
                "O pedido foi marcado como concluído.\n\n"
                "Ele aparecerá no card "
                "'Pedidos concluídos' do Dashboard."
            ),
        )

    def novo_pedido(self) -> None:
        messagebox.showinfo(
            "Como criar um pedido",
            (
                "Abra a área de Orçamentos, selecione "
                "um orçamento aprovado e clique em "
                "'Criar pedido'."
            ),
        )

    @staticmethod
    def _obter_status_pagamento(
        pedido: Pedido,
    ) -> tuple[str, str]:
        total = max(0.0, float(pedido.valor_total or 0.0))
        recebido = max(
            0.0,
            float(pedido.valor_recebido or 0.0),
        )

        if total > 0 and recebido >= total:
            return "Pago", "pago"

        if recebido > 0:
            return "Parcial", "parcial"

        return "Pendente", ""

    @staticmethod
    def _formatar_moeda(value: float) -> str:
        formatted = f"{float(value or 0.0):,.2f}"
        formatted = (
            formatted
            .replace(",", "X")
            .replace(".", ",")
            .replace("X", ".")
        )
        return f"R$ {formatted}"


__all__ = ["PedidosView"]
