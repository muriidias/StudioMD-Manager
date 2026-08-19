from typing import Callable, Optional
from tkinter import messagebox

import customtkinter as ctk
from PIL import Image

from config import APP_NAME, VERSAO, resource_path
from database.db import Usuario, init_db
from modules.auth_service import AuthService
from modules.cliente_controller import ClienteController
from modules.cliente_service import ClienteService
from modules.orcamento_controller import OrcamentoController
from modules.orcamento_service import OrcamentoService
from views.clientes_view import ClientesView
from views.configuracoes_view import ConfiguracoesView
from views.dashboard_view import DashboardView
from views.login_view import ContaDialog, LoginView
from views.orcamentos_view import OrcamentosView
from views.pedidos_view import PedidosView
from views.produtos_view import ProdutosView
from views.ferramentas_imagem_view import FerramentasImagemView


class App:
    BG = "#0B1120"
    SIDEBAR_BG = "#0F172A"
    CONTENT_BG = "#111827"
    ACTIVE = "#2563EB"
    ACTIVE_HOVER = "#1D4ED8"
    INACTIVE_HOVER = "#1E293B"
    TEXT = "#F8FAFC"
    MUTED = "#94A3B8"

    MENU_ITEMS = (
        ("▦", "Dashboard", "dashboard"),
        ("♙", "Clientes", "clientes"),
        ("▣", "Pedidos", "pedidos"),
        ("▤", "Orçamentos", "orcamentos"),
        ("◇", "Produtos", "produtos"),
        ("IMG", "Imagens", "imagens"),
        ("◫", "Financeiro", "financeiro"),
        ("⚙", "Configurações", "configuracoes"),
    )

    def __init__(self) -> None:
        init_db()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self.root = ctk.CTk()
        self.root.title(APP_NAME)
        self.root.geometry("1180x760")
        self.root.minsize(1000, 720)
        self.root.configure(fg_color=self.BG)
        try:
            self.root.iconbitmap(
                str(resource_path("assets", "studiomd.ico"))
            )
        except Exception:
            pass

        self.auth_service = AuthService()
        self.current_user: Optional[Usuario] = None
        self.controller = ClienteController(ClienteService())
        self.orcamento_controller = OrcamentoController(
            OrcamentoService()
        )

        self.views: dict[str, object] = {}
        self.menu_buttons: dict[str, ctk.CTkButton] = {}
        self.current_view_name: Optional[str] = None

        self._mostrar_login()

    def _mostrar_login(self) -> None:
        self._limpar_janela()
        self.current_user = None
        self.root.title(f"{APP_NAME} — Acesso")
        self.login_view = LoginView(
            parent=self.root,
            auth_service=self.auth_service,
            on_authenticated=self._abrir_sistema,
        )

    def _abrir_sistema(self, usuario: Usuario) -> None:
        self._limpar_janela()
        self.current_user = usuario
        self.views = {}
        self.menu_buttons = {}
        self.current_view_name = None
        self.root.title(APP_NAME)
        self.root.grid_columnconfigure(0, weight=0)
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

        self._criar_sidebar()
        self._criar_area_principal()
        self.show_view("dashboard")

    def _limpar_janela(self) -> None:
        for child in self.root.winfo_children():
            child.destroy()

    def sair(self) -> None:
        confirmar = messagebox.askyesno(
            "Sair do StudioMD Manager",
            "Deseja encerrar sua sessão e voltar para o login?",
            parent=self.root,
        )
        if confirmar:
            self._mostrar_login()

    def _abrir_minha_conta(self) -> None:
        if self.current_user is None:
            return
        ContaDialog(
            parent=self.root,
            auth_service=self.auth_service,
            usuario=self.current_user,
        )

    def _criar_sidebar(self) -> None:
        self.sidebar = ctk.CTkFrame(
            self.root,
            width=238,
            fg_color=self.SIDEBAR_BG,
            corner_radius=12,
        )
        self.sidebar.grid(
            row=0,
            column=0,
            sticky="nsw",
            padx=(12, 6),
            pady=12,
        )
        self.sidebar.grid_propagate(False)

        self._criar_marca()

        separator = ctk.CTkFrame(
            self.sidebar,
            height=1,
            fg_color="#243041",
        )
        separator.pack(fill="x", padx=18, pady=(0, 18))

        menu_frame = ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent",
        )
        menu_frame.pack(
            fill="both",
            expand=True,
            padx=12,
        )

        ctk.CTkLabel(
            menu_frame,
            text="MENU PRINCIPAL",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="#64748B",
        ).pack(
            anchor="w",
            padx=10,
            pady=(0, 8),
        )

        for icon, label, page in self.MENU_ITEMS:
            self._criar_botao_menu(
                parent=menu_frame,
                icon=icon,
                label=label,
                page=page,
            )

        self._criar_rodape_sidebar()

    def _criar_marca(self) -> None:
        header = ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent",
        )
        header.pack(
            fill="x",
            padx=18,
            pady=(20, 16),
        )
        header.grid_columnconfigure(1, weight=1)

        self.sidebar_logo = None
        logo_path = self._buscar_logo()

        if logo_path is not None:
            try:
                with Image.open(logo_path) as image:
                    logo_image = image.copy()

                self.sidebar_logo = ctk.CTkImage(
                    light_image=logo_image,
                    dark_image=logo_image,
                    size=(44, 44),
                )
            except (OSError, ValueError):
                self.sidebar_logo = None

        if self.sidebar_logo is not None:
            ctk.CTkLabel(
                header,
                image=self.sidebar_logo,
                text="",
            ).grid(
                row=0,
                column=0,
                rowspan=2,
                padx=(0, 12),
            )

        ctk.CTkLabel(
            header,
            text="StudioMD",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=self.TEXT,
        ).grid(
            row=0,
            column=1,
            sticky="sw",
        )

        ctk.CTkLabel(
            header,
            text="Manager",
            font=ctk.CTkFont(size=12),
            text_color=self.MUTED,
        ).grid(
            row=1,
            column=1,
            sticky="nw",
            pady=(1, 0),
        )

    def _criar_botao_menu(
        self,
        parent,
        icon: str,
        label: str,
        page: str,
    ) -> None:
        button = ctk.CTkButton(
            parent,
            text=f"{icon}   {label}",
            command=lambda page_name=page: self.show_view(
                page_name
            ),
            height=43,
            corner_radius=8,
            fg_color="transparent",
            hover_color=self.INACTIVE_HOVER,
            text_color="#CBD5E1",
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w",
            border_width=0,
        )
        button.pack(
            fill="x",
            pady=4,
        )
        self.menu_buttons[page] = button

    def _criar_rodape_sidebar(self) -> None:
        footer = ctk.CTkFrame(
            self.sidebar,
            fg_color="#111C2E",
            corner_radius=9,
        )
        footer.pack(
            fill="x",
            side="bottom",
            padx=12,
            pady=12,
        )

        ctk.CTkLabel(
            footer,
            text=(
                self.current_user.nome
                if self.current_user is not None
                else "Administrador"
            ),
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self.TEXT,
        ).pack(
            anchor="w",
            padx=12,
            pady=(10, 1),
        )

        ctk.CTkLabel(
            footer,
            text=(
                f"@{self.current_user.usuario}"
                if self.current_user is not None
                else "Acesso administrativo"
            ),
            font=ctk.CTkFont(size=10),
            text_color=self.MUTED,
        ).pack(
            anchor="w",
            padx=12,
            pady=(0, 8),
        )

        ctk.CTkButton(
            footer,
            text="Minha conta",
            command=self._abrir_minha_conta,
            height=30,
            corner_radius=6,
            fg_color="#1E293B",
            hover_color="#334155",
            text_color="#CBD5E1",
            font=ctk.CTkFont(size=11),
        ).pack(
            fill="x",
            padx=10,
            pady=(0, 6),
        )

        ctk.CTkButton(
            footer,
            text="Sair",
            command=self.sair,
            height=30,
            corner_radius=6,
            fg_color="transparent",
            hover_color="#3A1F2A",
            text_color="#FCA5A5",
            font=ctk.CTkFont(size=11),
        ).pack(
            fill="x",
            padx=10,
            pady=(0, 8),
        )

        ctk.CTkLabel(
            footer,
            text=f"Versão {VERSAO}",
            font=ctk.CTkFont(size=9),
            text_color="#64748B",
        ).pack(
            anchor="w",
            padx=12,
            pady=(0, 9),
        )

    def _criar_area_principal(self) -> None:
        self.content_frame = ctk.CTkFrame(
            self.root,
            fg_color=self.CONTENT_BG,
            corner_radius=12,
        )
        self.content_frame.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(6, 12),
            pady=12,
        )

    @staticmethod
    def _buscar_logo():
        assets_dir = resource_path("assets")

        if not assets_dir.exists():
            return None

        logo = next(
            assets_dir.glob("*logo*.png"),
            None,
        )

        if logo is None:
            logo = next(
                assets_dir.glob("*.png"),
                None,
            )

        return logo

    def _marcar_menu_ativo(self, active_page: str) -> None:
        for page, button in self.menu_buttons.items():
            is_active = page == active_page
            button.configure(
                fg_color=(
                    self.ACTIVE
                    if is_active
                    else "transparent"
                ),
                hover_color=(
                    self.ACTIVE_HOVER
                    if is_active
                    else self.INACTIVE_HOVER
                ),
                text_color=(
                    "#FFFFFF"
                    if is_active
                    else "#CBD5E1"
                ),
            )

    def show_view(
        self,
        name: str,
        initial_cliente_id: Optional[int] = None,
    ) -> None:
        for child in self.content_frame.winfo_children():
            child.destroy()

        self.current_view_name = name
        self._marcar_menu_ativo(name)

        if name == "dashboard":
            self.views["dashboard"] = DashboardView(
                parent=self.content_frame,
                controller=self.controller,
                on_novo_cliente=self._abrir_novo_cliente,
                on_novo_pedido=self._abrir_novo_pedido,
                on_novo_orcamento=self._abrir_novo_orcamento,
                on_ver_pedidos=lambda: self.show_view("pedidos"),
                on_ver_orcamentos=lambda: self.show_view(
                    "orcamentos"
                ),
            )

        elif name == "clientes":
            self.views["clientes"] = ClientesView(
                self.content_frame,
                self.controller,
                on_novo_orcamento=(
                    lambda cliente_id: self.show_view(
                        "orcamentos",
                        cliente_id,
                    )
                ),
            )

        elif name == "orcamentos":
            self.views["orcamentos"] = OrcamentosView(
                self.content_frame,
                self.orcamento_controller,
                self.controller,
                initial_cliente_id=initial_cliente_id,
            )

        elif name == "pedidos":
            self.views["pedidos"] = PedidosView(
                self.content_frame,
            )

        elif name == "produtos":
            self.views["produtos"] = ProdutosView(
                self.content_frame
            )

        elif name == "imagens":
            self.views["imagens"] = FerramentasImagemView(
                self.content_frame
            )

        elif name == "configuracoes":
            self.views["configuracoes"] = ConfiguracoesView(
                self.content_frame
            )

        else:
            self._mostrar_modulo_em_construcao(name)

    def _abrir_tela_e_executar(
        self,
        page: str,
        callback_name: str,
    ) -> None:
        self.show_view(page)
        view = self.views.get(page)
        callback: Optional[Callable] = getattr(
            view,
            callback_name,
            None,
        )

        if callable(callback):
            self.root.after(100, callback)

    def _abrir_novo_cliente(self) -> None:
        self._abrir_tela_e_executar(
            "clientes",
            "open_add_dialog",
        )

    def _abrir_novo_orcamento(self) -> None:
        self._abrir_tela_e_executar(
            "orcamentos",
            "open_add_dialog",
        )

    def _abrir_novo_pedido(self) -> None:
        self._abrir_tela_e_executar(
            "pedidos",
            "novo_pedido",
        )

    def _mostrar_modulo_em_construcao(
        self,
        name: str,
    ) -> None:
        frame = ctk.CTkFrame(
            self.content_frame,
            fg_color=self.CONTENT_BG,
        )
        frame.pack(
            fill="both",
            expand=True,
            padx=24,
            pady=24,
        )

        content = ctk.CTkFrame(
            frame,
            fg_color="#0F172A",
            corner_radius=12,
        )
        content.pack(
            fill="both",
            expand=True,
        )

        ctk.CTkLabel(
            content,
            text="Módulo em construção",
            font=ctk.CTkFont(size=23, weight="bold"),
            text_color=self.TEXT,
        ).pack(
            pady=(110, 8),
        )

        ctk.CTkLabel(
            content,
            text=(
                f"A área de {name.capitalize()} será "
                "adicionada em uma próxima etapa."
            ),
            font=ctk.CTkFont(size=13),
            text_color=self.MUTED,
        ).pack()

        ctk.CTkButton(
            content,
            text="Voltar ao Dashboard",
            command=lambda: self.show_view("dashboard"),
            width=180,
            height=40,
            fg_color=self.ACTIVE,
            hover_color=self.ACTIVE_HOVER,
        ).pack(
            pady=22,
        )

    def run(self) -> None:
        self.root.mainloop()
