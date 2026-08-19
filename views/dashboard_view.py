from datetime import date, datetime
from tkinter import TclError
from typing import Callable, Optional

import customtkinter as ctk

from database.db import Orcamento, Pedido, get_orcamentos, get_pedidos


class DashboardView:
    BG = "#111827"
    PANEL = "#0F172A"
    PANEL_HOVER = "#162033"
    BORDER = "#243041"
    TEXT = "#F8FAFC"
    MUTED = "#94A3B8"
    BLUE = "#2563EB"
    CYAN = "#0EA5E9"
    GREEN = "#10B981"
    YELLOW = "#F59E0B"
    RED = "#EF4444"
    PURPLE = "#8B5CF6"
    REVENUE_HIDDEN_TEXT = "R$ ••••••"
    _revenue_visible_preference = True

    ORDER_FINAL_STATUSES = {
        "concluído",
        "concluido",
        "finalizado",
        "cancelado",
        "cancelada",
    }

    ORDER_COMPLETED_STATUSES = {
        "concluído",
        "concluido",
        "finalizado",
    }

    BUDGET_FINAL_STATUSES = {
        "aprovado",
        "recusado",
        "expirado",
    }

    MONTHS = (
        "",
        "janeiro",
        "fevereiro",
        "março",
        "abril",
        "maio",
        "junho",
        "julho",
        "agosto",
        "setembro",
        "outubro",
        "novembro",
        "dezembro",
    )

    def __init__(
        self,
        parent,
        controller,
        on_novo_cliente: Optional[Callable[[], None]] = None,
        on_novo_pedido: Optional[Callable[[], None]] = None,
        on_novo_orcamento: Optional[Callable[[], None]] = None,
        on_ver_pedidos: Optional[Callable[[], None]] = None,
        on_ver_orcamentos: Optional[Callable[[], None]] = None,
    ) -> None:
        self.parent = parent
        self.controller = controller
        self.on_novo_cliente = on_novo_cliente
        self.on_novo_pedido = on_novo_pedido
        self.on_novo_orcamento = on_novo_orcamento
        self.on_ver_pedidos = on_ver_pedidos
        self.on_ver_orcamentos = on_ver_orcamentos

        self.metric_labels: dict[str, ctk.CTkLabel] = {}
        self.revenue_visible = self._revenue_visible_preference
        self.received_total = 0.0
        self.revenue_toggle_button: Optional[ctk.CTkButton] = None

        self.frame = ctk.CTkScrollableFrame(
            self.parent,
            fg_color=self.BG,
            corner_radius=10,
            scrollbar_button_color="#334155",
            scrollbar_button_hover_color="#475569",
        )
        self.frame.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=8,
        )
        self.frame.grid_columnconfigure(0, weight=1)

        self._build_header()
        self._build_metrics()
        self._build_main_content()
        self._build_quick_actions()
        self.refresh()

    def _build_header(self) -> None:
        header = ctk.CTkFrame(
            self.frame,
            fg_color="transparent",
        )
        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=16,
            pady=(14, 10),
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
            text=self._get_greeting(),
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color=self.TEXT,
        ).pack(anchor="w")

        today = date.today()
        formatted_date = (
            f"{today.day} de {self.MONTHS[today.month]} "
            f"de {today.year}"
        )

        ctk.CTkLabel(
            title_area,
            text=(
                f"{formatted_date}  •  "
                "Aqui está o resumo do Studio MD."
            ),
            font=ctk.CTkFont(size=13),
            text_color=self.MUTED,
        ).pack(
            anchor="w",
            pady=(5, 0),
        )

        ctk.CTkButton(
            header,
            text="Atualizar dados",
            command=self.refresh,
            width=130,
            height=38,
            fg_color="#1E293B",
            hover_color="#334155",
            border_width=1,
            border_color="#334155",
            text_color=self.TEXT,
        ).grid(
            row=0,
            column=1,
            sticky="e",
        )

    def _build_metrics(self) -> None:
        metrics = ctk.CTkFrame(
            self.frame,
            fg_color="transparent",
        )
        metrics.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=8,
            pady=6,
        )

        for column in range(5):
            metrics.grid_columnconfigure(
                column,
                weight=1,
                uniform="metrics",
            )

        cards = (
            (
                "clients",
                "Clientes",
                "Total cadastrado",
                "0",
                self.BLUE,
            ),
            (
                "orders",
                "Pedidos ativos",
                "Em produção",
                "0",
                self.GREEN,
            ),
            (
                "completed",
                "Pedidos concluídos",
                "Trabalhos entregues",
                "0",
                self.CYAN,
            ),
            (
                "budgets",
                "Orçamentos pendentes",
                "Aguardando decisão",
                "0",
                self.YELLOW,
            ),
            (
                "revenue",
                "Valores recebidos",
                "Total registrado",
                "R$ 0,00",
                self.PURPLE,
            ),
        )

        for column, card_data in enumerate(cards):
            self._create_metric_card(
                parent=metrics,
                column=column,
                key=card_data[0],
                title=card_data[1],
                subtitle=card_data[2],
                initial_value=card_data[3],
                accent=card_data[4],
            )

    def _create_metric_card(
        self,
        parent,
        column: int,
        key: str,
        title: str,
        subtitle: str,
        initial_value: str,
        accent: str,
    ) -> None:
        card = ctk.CTkFrame(
            parent,
            fg_color=self.PANEL,
            corner_radius=12,
            border_width=1,
            border_color=self.BORDER,
            height=135,
        )
        card.grid(
            row=0,
            column=column,
            sticky="nsew",
            padx=8,
            pady=8,
        )
        card.grid_propagate(False)
        card.grid_columnconfigure(0, weight=1)

        accent_bar = ctk.CTkFrame(
            card,
            width=4,
            height=90,
            corner_radius=3,
            fg_color=accent,
        )
        accent_bar.grid(
            row=0,
            column=0,
            rowspan=3,
            sticky="nsw",
            padx=(12, 0),
            pady=20,
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=self.MUTED,
        ).grid(
            row=0,
            column=1,
            sticky="sw",
            padx=(16, 12),
            pady=(18, 0),
        )

        value_label = ctk.CTkLabel(
            card,
            text=initial_value,
            font=ctk.CTkFont(size=27, weight="bold"),
            text_color=self.TEXT,
        )
        value_label.grid(
            row=1,
            column=1,
            sticky="w",
            padx=(16, 12),
            pady=(2, 0),
        )

        ctk.CTkLabel(
            card,
            text=subtitle,
            font=ctk.CTkFont(size=11),
            text_color="#64748B",
        ).grid(
            row=2,
            column=1,
            sticky="nw",
            padx=(16, 12),
            pady=(0, 16),
        )

        if key == "revenue":
            self.revenue_toggle_button = ctk.CTkButton(
                card,
                text="◉" if self.revenue_visible else "○",
                command=self._toggle_revenue_visibility,
                width=30,
                height=30,
                corner_radius=8,
                fg_color="transparent",
                hover_color="#312E81",
                border_width=1,
                border_color="#4C1D95",
                text_color=self.TEXT,
                font=ctk.CTkFont(size=16, weight="bold"),
            )
            self.revenue_toggle_button.grid(
                row=0,
                column=2,
                rowspan=2,
                sticky="ne",
                padx=(0, 10),
                pady=(12, 0),
            )

            if not self.revenue_visible:
                value_label.configure(text=self.REVENUE_HIDDEN_TEXT)

        card.grid_columnconfigure(1, weight=1)
        self.metric_labels[key] = value_label

    def _toggle_revenue_visibility(self) -> None:
        self.revenue_visible = not self.revenue_visible
        type(self)._revenue_visible_preference = self.revenue_visible
        self._update_revenue_display()

    def _update_revenue_display(self) -> None:
        label = self.metric_labels.get("revenue")
        if label is not None:
            text = (
                self._format_currency(self.received_total)
                if self.revenue_visible
                else self.REVENUE_HIDDEN_TEXT
            )
            self._safe_configure(label, text)

        if self.revenue_toggle_button is not None:
            try:
                if self.revenue_toggle_button.winfo_exists():
                    self.revenue_toggle_button.configure(
                        text="◉" if self.revenue_visible else "○"
                    )
            except (TclError, RuntimeError):
                pass

    def _build_main_content(self) -> None:
        content = ctk.CTkFrame(
            self.frame,
            fg_color="transparent",
        )
        content.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=8,
            pady=6,
        )
        content.grid_columnconfigure(0, weight=6)
        content.grid_columnconfigure(1, weight=5)

        deliveries_card = self._create_section_card(
            parent=content,
            column=0,
            title="Próximas entregas",
            subtitle="Prazos dos pedidos em andamento",
            button_text="Ver pedidos",
            button_command=self.on_ver_pedidos,
        )
        self.deliveries_container = ctk.CTkFrame(
            deliveries_card,
            fg_color="transparent",
        )
        self.deliveries_container.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=(4, 16),
        )

        budgets_card = self._create_section_card(
            parent=content,
            column=1,
            title="Orçamentos recentes",
            subtitle="Últimas propostas cadastradas",
            button_text="Ver orçamentos",
            button_command=self.on_ver_orcamentos,
        )
        self.budgets_container = ctk.CTkFrame(
            budgets_card,
            fg_color="transparent",
        )
        self.budgets_container.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=(4, 16),
        )

    def _create_section_card(
        self,
        parent,
        column: int,
        title: str,
        subtitle: str,
        button_text: str,
        button_command: Optional[Callable[[], None]],
    ) -> ctk.CTkFrame:
        card = ctk.CTkFrame(
            parent,
            fg_color=self.PANEL,
            corner_radius=12,
            border_width=1,
            border_color=self.BORDER,
            height=345,
        )
        card.grid(
            row=0,
            column=column,
            sticky="nsew",
            padx=8,
            pady=8,
        )
        card.grid_propagate(False)

        header = ctk.CTkFrame(
            card,
            fg_color="transparent",
        )
        header.pack(
            fill="x",
            padx=18,
            pady=(16, 10),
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
            text=title,
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=self.TEXT,
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_area,
            text=subtitle,
            font=ctk.CTkFont(size=11),
            text_color=self.MUTED,
        ).pack(
            anchor="w",
            pady=(3, 0),
        )

        ctk.CTkButton(
            header,
            text=button_text,
            command=button_command,
            width=105,
            height=30,
            fg_color="transparent",
            hover_color="#1E293B",
            border_width=1,
            border_color="#334155",
            text_color="#CBD5E1",
        ).grid(
            row=0,
            column=1,
            sticky="e",
        )

        return card

    def _build_quick_actions(self) -> None:
        section = ctk.CTkFrame(
            self.frame,
            fg_color=self.PANEL,
            corner_radius=12,
            border_width=1,
            border_color=self.BORDER,
        )
        section.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=16,
            pady=(8, 18),
        )

        header = ctk.CTkFrame(
            section,
            fg_color="transparent",
        )
        header.pack(
            fill="x",
            padx=18,
            pady=(16, 10),
        )

        ctk.CTkLabel(
            header,
            text="Ações rápidas",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=self.TEXT,
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Acesse as tarefas mais usadas com um clique.",
            font=ctk.CTkFont(size=11),
            text_color=self.MUTED,
        ).pack(
            anchor="w",
            pady=(3, 0),
        )

        actions = ctk.CTkFrame(
            section,
            fg_color="transparent",
        )
        actions.pack(
            fill="x",
            padx=12,
            pady=(0, 14),
        )

        for column in range(3):
            actions.grid_columnconfigure(
                column,
                weight=1,
                uniform="actions",
            )

        action_data = (
            (
                "+  Novo cliente",
                self.on_novo_cliente,
                self.BLUE,
                "#1D4ED8",
            ),
            (
                "+  Novo orçamento",
                self.on_novo_orcamento,
                self.YELLOW,
                "#D97706",
            ),
            (
                "+  Novo pedido",
                self.on_novo_pedido,
                self.GREEN,
                "#059669",
            ),
        )

        for column, action in enumerate(action_data):
            ctk.CTkButton(
                actions,
                text=action[0],
                command=action[1],
                height=44,
                corner_radius=8,
                fg_color=action[2],
                hover_color=action[3],
                font=ctk.CTkFont(size=13, weight="bold"),
            ).grid(
                row=0,
                column=column,
                sticky="ew",
                padx=6,
                pady=6,
            )

    def refresh(self) -> None:
        clients = list(self.controller.buscar_clientes())
        orders = list(get_pedidos())
        budgets = list(get_orcamentos())

        active_orders = [
            order
            for order in orders
            if self._normalize_status(order.status)
            not in self.ORDER_FINAL_STATUSES
        ]

        pending_budgets = [
            budget
            for budget in budgets
            if self._normalize_status(budget.status)
            not in self.BUDGET_FINAL_STATUSES
        ]

        completed_orders = [
            order
            for order in orders
            if self._normalize_status(order.status)
            in self.ORDER_COMPLETED_STATUSES
        ]

        received_total = sum(
            max(0.0, float(order.valor_recebido or 0.0))
            for order in orders
        )
        self.received_total = received_total

        self._animate_number(
            self.metric_labels["clients"],
            len(clients),
        )
        self._animate_number(
            self.metric_labels["orders"],
            len(active_orders),
        )
        self._animate_number(
            self.metric_labels["completed"],
            len(completed_orders),
        )
        self._animate_number(
            self.metric_labels["budgets"],
            len(pending_budgets),
        )
        if self.revenue_visible:
            self._animate_currency(
                self.metric_labels["revenue"],
                received_total,
            )
        else:
            self._update_revenue_display()

        self._render_deliveries(active_orders)
        self._render_recent_budgets(budgets[:5])

    def _render_deliveries(
        self,
        active_orders: list[Pedido],
    ) -> None:
        self._clear_container(self.deliveries_container)

        dated_orders = []
        for order in active_orders:
            deadline = self._parse_date(order.prazo)
            if deadline is not None:
                dated_orders.append((deadline, order))

        dated_orders.sort(key=lambda item: item[0])
        next_deliveries = dated_orders[:5]

        if not next_deliveries:
            self._create_empty_state(
                parent=self.deliveries_container,
                icon="○",
                title="Nenhuma entrega programada",
                description=(
                    "Adicione uma data no prazo dos pedidos "
                    "para acompanhar as próximas entregas."
                ),
                button_text="Ver pedidos",
                button_command=self.on_ver_pedidos,
            )
            return

        for index, (deadline, order) in enumerate(
            next_deliveries
        ):
            self._create_delivery_row(
                parent=self.deliveries_container,
                deadline=deadline,
                order=order,
                show_separator=index < len(next_deliveries) - 1,
            )

    def _create_delivery_row(
        self,
        parent,
        deadline: date,
        order: Pedido,
        show_separator: bool,
    ) -> None:
        row = ctk.CTkFrame(
            parent,
            fg_color="transparent",
        )
        row.pack(fill="x", pady=4)
        row.grid_columnconfigure(1, weight=1)

        deadline_text, deadline_color = (
            self._format_deadline(deadline)
        )

        date_badge = ctk.CTkFrame(
            row,
            width=48,
            height=48,
            fg_color="#172033",
            corner_radius=9,
            border_width=1,
            border_color=deadline_color,
        )
        date_badge.grid(
            row=0,
            column=0,
            rowspan=2,
            sticky="w",
            padx=(0, 12),
            pady=4,
        )
        date_badge.grid_propagate(False)

        ctk.CTkLabel(
            date_badge,
            text=f"{deadline.day:02d}",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=self.TEXT,
        ).pack(pady=(6, 0))

        ctk.CTkLabel(
            date_badge,
            text=self.MONTHS[deadline.month][:3].upper(),
            font=ctk.CTkFont(size=9, weight="bold"),
            text_color=deadline_color,
        ).pack()

        ctk.CTkLabel(
            row,
            text=order.cliente_nome or "Cliente não informado",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self.TEXT,
        ).grid(
            row=0,
            column=1,
            sticky="sw",
        )

        description = (
            order.descricao
            or order.pedido_numero
            or "Pedido"
        )
        ctk.CTkLabel(
            row,
            text=description,
            font=ctk.CTkFont(size=10),
            text_color=self.MUTED,
        ).grid(
            row=1,
            column=1,
            sticky="nw",
        )

        ctk.CTkLabel(
            row,
            text=deadline_text,
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=deadline_color,
        ).grid(
            row=0,
            column=2,
            rowspan=2,
            sticky="e",
            padx=(8, 0),
        )

        if show_separator:
            ctk.CTkFrame(
                parent,
                height=1,
                fg_color="#1E293B",
            ).pack(fill="x", pady=2)

    def _render_recent_budgets(
        self,
        budgets: list[Orcamento],
    ) -> None:
        self._clear_container(self.budgets_container)

        if not budgets:
            self._create_empty_state(
                parent=self.budgets_container,
                icon="◇",
                title="Nenhum orçamento cadastrado",
                description=(
                    "Crie seu primeiro orçamento para ele "
                    "aparecer neste painel."
                ),
                button_text="Novo orçamento",
                button_command=self.on_novo_orcamento,
            )
            return

        for index, budget in enumerate(budgets):
            self._create_budget_row(
                parent=self.budgets_container,
                budget=budget,
                show_separator=index < len(budgets) - 1,
            )

    def _create_budget_row(
        self,
        parent,
        budget: Orcamento,
        show_separator: bool,
    ) -> None:
        row = ctk.CTkFrame(
            parent,
            fg_color="transparent",
        )
        row.pack(fill="x", pady=5)
        row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            row,
            text=budget.numero,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self.TEXT,
        ).grid(
            row=0,
            column=0,
            sticky="sw",
        )

        ctk.CTkLabel(
            row,
            text=budget.cliente_nome or "Cliente não informado",
            font=ctk.CTkFont(size=10),
            text_color=self.MUTED,
        ).grid(
            row=1,
            column=0,
            sticky="nw",
        )

        status_color = self._get_status_color(
            budget.status
        )
        ctk.CTkLabel(
            row,
            text=budget.status or "Sem status",
            width=92,
            height=24,
            corner_radius=7,
            fg_color=self._darken_color(status_color),
            text_color=status_color,
            font=ctk.CTkFont(size=9, weight="bold"),
        ).grid(
            row=0,
            column=1,
            rowspan=2,
            padx=8,
        )

        ctk.CTkLabel(
            row,
            text=self._format_currency(
                budget.valor_total or 0.0
            ),
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=self.TEXT,
        ).grid(
            row=0,
            column=2,
            rowspan=2,
            sticky="e",
        )

        if show_separator:
            ctk.CTkFrame(
                parent,
                height=1,
                fg_color="#1E293B",
            ).pack(fill="x", pady=2)

    def _create_empty_state(
        self,
        parent,
        icon: str,
        title: str,
        description: str,
        button_text: str,
        button_command: Optional[Callable[[], None]],
    ) -> None:
        empty = ctk.CTkFrame(
            parent,
            fg_color="#111C2E",
            corner_radius=10,
            border_width=1,
            border_color="#243041",
        )
        empty.pack(
            fill="both",
            expand=True,
            pady=8,
        )

        ctk.CTkLabel(
            empty,
            text=icon,
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color="#475569",
        ).pack(
            pady=(28, 8),
        )

        ctk.CTkLabel(
            empty,
            text=title,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=self.TEXT,
        ).pack()

        ctk.CTkLabel(
            empty,
            text=description,
            font=ctk.CTkFont(size=11),
            text_color=self.MUTED,
            wraplength=330,
            justify="center",
        ).pack(
            padx=20,
            pady=(6, 14),
        )

        ctk.CTkButton(
            empty,
            text=button_text,
            command=button_command,
            width=130,
            height=34,
            fg_color=self.BLUE,
            hover_color="#1D4ED8",
        ).pack(
            pady=(0, 26),
        )

    def _animate_number(
        self,
        label: ctk.CTkLabel,
        final_value: int,
    ) -> None:
        steps = min(16, max(1, final_value))

        if final_value <= 0:
            self._safe_configure(label, "0")
            return

        def update(step: int = 0) -> None:
            value = round(final_value * step / steps)
            self._safe_configure(label, str(value))

            if step < steps:
                self.frame.after(
                    24,
                    lambda: update(step + 1),
                )

        update()

    def _animate_currency(
        self,
        label: ctk.CTkLabel,
        final_value: float,
    ) -> None:
        steps = 18

        if final_value <= 0:
            self._safe_configure(label, "R$ 0,00")
            return

        def update(step: int = 0) -> None:
            if not self.revenue_visible:
                self._update_revenue_display()
                return

            value = final_value * step / steps
            self._safe_configure(
                label,
                self._format_currency(value),
            )

            if step < steps:
                self.frame.after(
                    24,
                    lambda: update(step + 1),
                )

        update()

    @staticmethod
    def _safe_configure(
        label: ctk.CTkLabel,
        value: str,
    ) -> None:
        try:
            if label.winfo_exists():
                label.configure(text=value)
        except (TclError, RuntimeError):
            pass

    @staticmethod
    def _clear_container(container) -> None:
        for child in container.winfo_children():
            child.destroy()

    @staticmethod
    def _normalize_status(status: Optional[str]) -> str:
        return (status or "").strip().casefold()

    @staticmethod
    def _format_currency(value: float) -> str:
        formatted = f"{float(value):,.2f}"
        formatted = (
            formatted
            .replace(",", "X")
            .replace(".", ",")
            .replace("X", ".")
        )
        return f"R$ {formatted}"

    @staticmethod
    def _parse_date(value: Optional[str]) -> Optional[date]:
        if not value:
            return None

        clean_value = value.strip()
        formats = (
            "%d/%m/%Y",
            "%Y-%m-%d",
            "%d-%m-%Y",
            "%d/%m/%y",
        )

        for date_format in formats:
            try:
                return datetime.strptime(
                    clean_value,
                    date_format,
                ).date()
            except ValueError:
                continue

        return None

    def _format_deadline(
        self,
        deadline: date,
    ) -> tuple[str, str]:
        remaining_days = (deadline - date.today()).days

        if remaining_days < 0:
            days = abs(remaining_days)
            return (
                (
                    "Atrasado há 1 dia"
                    if days == 1
                    else f"Atrasado há {days} dias"
                ),
                self.RED,
            )

        if remaining_days == 0:
            return "Entrega hoje", self.RED

        if remaining_days == 1:
            return "Entrega amanhã", self.YELLOW

        if remaining_days <= 7:
            return f"Em {remaining_days} dias", self.YELLOW

        return deadline.strftime("%d/%m/%Y"), self.CYAN

    def _get_status_color(
        self,
        status: Optional[str],
    ) -> str:
        normalized = self._normalize_status(status)

        if normalized == "aprovado":
            return self.GREEN

        if normalized in {"recusado", "expirado"}:
            return self.RED

        if normalized in {
            "enviado",
            "aguardando resposta",
        }:
            return self.CYAN

        return self.YELLOW

    @staticmethod
    def _darken_color(color: str) -> str:
        color_map = {
            "#10B981": "#123B33",
            "#EF4444": "#412126",
            "#0EA5E9": "#12344A",
            "#F59E0B": "#3E3217",
        }
        return color_map.get(color, "#1E293B")

    @staticmethod
    def _get_greeting() -> str:
        hour = datetime.now().hour

        if hour < 12:
            return "Bom dia! Visão geral"

        if hour < 18:
            return "Boa tarde! Visão geral"

        return "Boa noite! Visão geral"


__all__ = ["DashboardView"]
