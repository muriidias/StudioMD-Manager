import time
from pathlib import Path
from tkinter import messagebox
from typing import Callable, Optional

import customtkinter as ctk
from PIL import Image

from config import APP_NAME, resource_path
from database.db import Usuario
from modules.auth_service import AuthError, AuthService


class LoginView:
    BG = "#0B1120"
    PANEL = "#0F172A"
    PANEL_ALT = "#111C2E"
    BORDER = "#243041"
    TEXT = "#F8FAFC"
    MUTED = "#94A3B8"
    BLUE = "#2563EB"
    BLUE_HOVER = "#1D4ED8"
    RED = "#EF4444"
    GREEN = "#10B981"

    def __init__(
        self,
        parent,
        auth_service: AuthService,
        on_authenticated: Callable[[Usuario], None],
    ) -> None:
        self.parent = parent
        self.auth_service = auth_service
        self.on_authenticated = on_authenticated
        self.primeiro_acesso = not auth_service.possui_usuario()
        self.tentativas = 0
        self.bloqueado_ate = 0.0
        self._enter_binding: Optional[str] = None
        self.logo_image = None

        self.nome_var = ctk.StringVar()
        self.usuario_var = ctk.StringVar(
            value=auth_service.carregar_ultimo_usuario()
        )
        self.senha_var = ctk.StringVar()
        self.confirmar_var = ctk.StringVar()
        self.mostrar_senha_var = ctk.BooleanVar(value=False)
        self.status_var = ctk.StringVar(value="")

        self.frame = ctk.CTkFrame(
            parent,
            fg_color=self.BG,
            corner_radius=0,
        )
        self.frame.pack(fill="both", expand=True)
        self.frame.grid_rowconfigure(0, weight=1)
        self.frame.grid_columnconfigure(0, weight=5)
        self.frame.grid_columnconfigure(1, weight=6)

        self._criar_painel_marca()
        self._criar_formulario()
        self._vincular_enter()

    def _criar_painel_marca(self) -> None:
        brand = ctk.CTkFrame(
            self.frame,
            fg_color="#0E1A31",
            corner_radius=0,
        )
        brand.grid(row=0, column=0, sticky="nsew")
        brand.grid_columnconfigure(0, weight=1)
        brand.grid_rowconfigure(0, weight=1)

        content = ctk.CTkFrame(
            brand,
            fg_color="transparent",
        )
        content.grid(
            row=0,
            column=0,
            padx=64,
            pady=64,
        )

        logo_path = self._buscar_logo()
        if logo_path is not None:
            try:
                with Image.open(logo_path) as image:
                    logo = image.copy()
                self.logo_image = ctk.CTkImage(
                    light_image=logo,
                    dark_image=logo,
                    size=(92, 92),
                )
            except (OSError, ValueError):
                self.logo_image = None

        if self.logo_image is not None:
            ctk.CTkLabel(
                content,
                text="",
                image=self.logo_image,
            ).pack(anchor="w", pady=(0, 24))
        else:
            ctk.CTkLabel(
                content,
                text="MD",
                width=82,
                height=82,
                corner_radius=18,
                fg_color=self.BLUE,
                font=ctk.CTkFont(size=28, weight="bold"),
                text_color="#FFFFFF",
            ).pack(anchor="w", pady=(0, 24))

        ctk.CTkLabel(
            content,
            text="StudioMD Manager",
            font=ctk.CTkFont(size=31, weight="bold"),
            text_color=self.TEXT,
        ).pack(anchor="w")
        ctk.CTkLabel(
            content,
            text=(
                "Clientes, orçamentos, pedidos e produção "
                "organizados em um só lugar."
            ),
            font=ctk.CTkFont(size=15),
            text_color="#B6C6E3",
            justify="left",
            wraplength=390,
        ).pack(anchor="w", pady=(12, 36))

        for texto in (
            "✓  Seus dados permanecem neste computador",
            "✓  Senha protegida e código de recuperação",
            "✓  Acesso administrativo ao Studio MD",
        ):
            ctk.CTkLabel(
                content,
                text=texto,
                font=ctk.CTkFont(size=13),
                text_color="#A7B8D5",
            ).pack(anchor="w", pady=6)

    def _criar_formulario(self) -> None:
        area = ctk.CTkFrame(
            self.frame,
            fg_color=self.BG,
            corner_radius=0,
        )
        area.grid(row=0, column=1, sticky="nsew")
        area.grid_rowconfigure(0, weight=1)
        area.grid_columnconfigure(0, weight=1)

        card = ctk.CTkFrame(
            area,
            width=430,
            fg_color=self.PANEL,
            corner_radius=16,
            border_width=1,
            border_color=self.BORDER,
        )
        card.grid(
            row=0,
            column=0,
            padx=52,
            pady=42,
        )
        card.grid_propagate(True)
        card.grid_columnconfigure(0, weight=1)
        self.card = card

        titulo = (
            "Crie seu acesso"
            if self.primeiro_acesso
            else "Bem-vindo de volta"
        )
        subtitulo = (
            "Este será o administrador do StudioMD Manager."
            if self.primeiro_acesso
            else "Entre para acessar o painel administrativo."
        )

        ctk.CTkLabel(
            card,
            text=titulo,
            font=ctk.CTkFont(size=25, weight="bold"),
            text_color=self.TEXT,
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=32,
            pady=(30, 6),
        )
        ctk.CTkLabel(
            card,
            text=subtitulo,
            font=ctk.CTkFont(size=12),
            text_color=self.MUTED,
            justify="left",
            wraplength=350,
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=32,
            pady=(0, 22),
        )

        row = 2
        if self.primeiro_acesso:
            self.nome_entry = self._criar_campo(
                card,
                row,
                "Seu nome",
                self.nome_var,
                "Ex.: Murillo Dias",
            )
            row += 2

        self.usuario_entry = self._criar_campo(
            card,
            row,
            "Usuário",
            self.usuario_var,
            "Ex.: administrador",
        )
        row += 2

        self.senha_entry = self._criar_campo(
            card,
            row,
            "Senha",
            self.senha_var,
            "Digite sua senha",
            password=True,
        )
        row += 2

        if self.primeiro_acesso:
            self.confirmar_entry = self._criar_campo(
                card,
                row,
                "Confirme a senha",
                self.confirmar_var,
                "Digite a senha novamente",
                password=True,
            )
            row += 2

        ctk.CTkCheckBox(
            card,
            text="Mostrar senha",
            variable=self.mostrar_senha_var,
            command=self._alternar_senha,
            width=20,
            height=20,
            checkbox_width=19,
            checkbox_height=19,
            border_color="#475569",
            fg_color=self.BLUE,
            hover_color=self.BLUE_HOVER,
            text_color=self.MUTED,
            font=ctk.CTkFont(size=12),
        ).grid(
            row=row,
            column=0,
            sticky="w",
            padx=32,
            pady=(2, 12),
        )
        row += 1

        self.status_label = ctk.CTkLabel(
            card,
            textvariable=self.status_var,
            text_color=self.RED,
            font=ctk.CTkFont(size=12),
            justify="left",
            wraplength=350,
        )
        self.status_label.grid(
            row=row,
            column=0,
            sticky="w",
            padx=32,
            pady=(0, 8),
        )
        row += 1

        self.submit_button = ctk.CTkButton(
            card,
            text=(
                "Criar acesso e entrar"
                if self.primeiro_acesso
                else "Entrar"
            ),
            command=self._enviar,
            height=43,
            corner_radius=8,
            fg_color=self.BLUE,
            hover_color=self.BLUE_HOVER,
            font=ctk.CTkFont(size=13, weight="bold"),
        )
        self.submit_button.grid(
            row=row,
            column=0,
            sticky="ew",
            padx=32,
            pady=(0, 12),
        )
        row += 1

        if not self.primeiro_acesso:
            ctk.CTkButton(
                card,
                text="Esqueci minha senha",
                command=self._abrir_recuperacao,
                height=28,
                fg_color="transparent",
                hover_color=self.PANEL_ALT,
                text_color="#7FB3FF",
                font=ctk.CTkFont(size=12),
            ).grid(
                row=row,
                column=0,
                padx=32,
                pady=(0, 22),
            )
        else:
            ctk.CTkLabel(
                card,
                text=(
                    "Use pelo menos 8 caracteres, uma letra "
                    "e um número."
                ),
                text_color="#64748B",
                font=ctk.CTkFont(size=11),
                wraplength=350,
            ).grid(
                row=row,
                column=0,
                padx=32,
                pady=(0, 24),
            )

        primeiro_campo = (
            self.nome_entry
            if self.primeiro_acesso
            else self.usuario_entry
        )
        primeiro_campo.after(150, primeiro_campo.focus_set)

    def _criar_campo(
        self,
        parent,
        row: int,
        label: str,
        variable,
        placeholder: str,
        password: bool = False,
    ):
        ctk.CTkLabel(
            parent,
            text=label,
            text_color="#CBD5E1",
            font=ctk.CTkFont(size=12, weight="bold"),
        ).grid(
            row=row,
            column=0,
            sticky="w",
            padx=32,
            pady=(0, 6),
        )
        entry = ctk.CTkEntry(
            parent,
            textvariable=variable,
            placeholder_text=placeholder,
            height=40,
            corner_radius=7,
            fg_color="#172033",
            border_color="#334155",
            text_color=self.TEXT,
            placeholder_text_color="#64748B",
            show="●" if password else "",
        )
        entry.grid(
            row=row + 1,
            column=0,
            sticky="ew",
            padx=32,
            pady=(0, 16),
        )
        return entry

    def _enviar(self) -> None:
        if time.monotonic() < self.bloqueado_ate:
            return

        self.status_var.set("")
        try:
            if self.primeiro_acesso:
                usuario, codigo = (
                    self.auth_service.criar_administrador(
                        nome=self.nome_var.get(),
                        usuario=self.usuario_var.get(),
                        senha=self.senha_var.get(),
                        confirmar_senha=self.confirmar_var.get(),
                    )
                )
                self._copiar_codigo(codigo)
                messagebox.showinfo(
                    "Guarde seu código de recuperação",
                    (
                        "Seu acesso foi criado com sucesso.\n\n"
                        f"Código: {codigo}\n\n"
                        "O código foi copiado para a área de "
                        "transferência. Guarde-o em um lugar seguro; "
                        "ele será necessário se você esquecer a senha."
                    ),
                    parent=self.parent.winfo_toplevel(),
                )
            else:
                usuario = self.auth_service.autenticar(
                    usuario=self.usuario_var.get(),
                    senha=self.senha_var.get(),
                )
        except AuthError as error:
            self._registrar_falha(str(error))
            return
        except Exception:
            self.status_var.set(
                "Não foi possível concluir o acesso. "
                "Consulte o arquivo de log."
            )
            raise

        self._desvincular_enter()
        self.on_authenticated(usuario)

    def _registrar_falha(self, mensagem: str) -> None:
        if self.primeiro_acesso:
            self.status_var.set(mensagem)
            return

        self.tentativas += 1
        restantes = max(0, 5 - self.tentativas)
        if restantes > 0:
            self.status_var.set(
                f"{mensagem} Restam {restantes} tentativa(s)."
            )
            self.senha_var.set("")
            self.senha_entry.focus_set()
            return

        self.bloqueado_ate = time.monotonic() + 30
        self.tentativas = 0
        self.submit_button.configure(state="disabled")
        self._atualizar_bloqueio()

    def _atualizar_bloqueio(self) -> None:
        restante = max(
            0,
            int(self.bloqueado_ate - time.monotonic()) + 1,
        )
        if restante > 0 and self.frame.winfo_exists():
            self.status_var.set(
                "Muitas tentativas incorretas. "
                f"Tente novamente em {restante}s."
            )
            self.frame.after(500, self._atualizar_bloqueio)
            return

        self.status_var.set("")
        self.submit_button.configure(state="normal")

    def _alternar_senha(self) -> None:
        show = "" if self.mostrar_senha_var.get() else "●"
        self.senha_entry.configure(show=show)
        if self.primeiro_acesso:
            self.confirmar_entry.configure(show=show)

    def _abrir_recuperacao(self) -> None:
        RecuperarSenhaDialog(
            parent=self.parent.winfo_toplevel(),
            auth_service=self.auth_service,
            usuario_inicial=self.usuario_var.get(),
        )

    def _copiar_codigo(self, codigo: str) -> None:
        root = self.parent.winfo_toplevel()
        root.clipboard_clear()
        root.clipboard_append(codigo)
        root.update()

    def _vincular_enter(self) -> None:
        root = self.parent.winfo_toplevel()
        self._enter_binding = root.bind(
            "<Return>",
            lambda _event: self._enviar(),
            add="+",
        )

    def _desvincular_enter(self) -> None:
        if not self._enter_binding:
            return
        try:
            self.parent.winfo_toplevel().unbind(
                "<Return>",
                self._enter_binding,
            )
        except Exception:
            pass
        self._enter_binding = None

    @staticmethod
    def _buscar_logo() -> Optional[Path]:
        assets_dir = resource_path("assets")
        if not assets_dir.exists():
            return None
        return (
            next(assets_dir.glob("*logo*.png"), None)
            or next(assets_dir.glob("*.png"), None)
        )


class RecuperarSenhaDialog:
    BG = "#0B1120"
    PANEL = "#0F172A"
    BORDER = "#334155"
    TEXT = "#F8FAFC"
    MUTED = "#94A3B8"
    BLUE = "#2563EB"

    def __init__(
        self,
        parent,
        auth_service: AuthService,
        usuario_inicial: str = "",
    ) -> None:
        self.auth_service = auth_service
        self.usuario_var = ctk.StringVar(value=usuario_inicial)
        self.codigo_var = ctk.StringVar()
        self.senha_var = ctk.StringVar()
        self.confirmar_var = ctk.StringVar()
        self.status_var = ctk.StringVar()

        self.dialog = ctk.CTkToplevel(parent)
        self.dialog.title("Recuperar acesso")
        self.dialog.geometry("500x600")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.configure(fg_color=self.BG)
        self.dialog.grid_columnconfigure(0, weight=1)

        card = ctk.CTkFrame(
            self.dialog,
            fg_color=self.PANEL,
            corner_radius=14,
            border_width=1,
            border_color=self.BORDER,
        )
        card.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=24,
            pady=24,
        )
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text="Recuperar acesso",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=self.TEXT,
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=24,
            pady=(24, 6),
        )
        ctk.CTkLabel(
            card,
            text=(
                "Informe o código recebido quando o administrador "
                "foi criado."
            ),
            text_color=self.MUTED,
            wraplength=390,
            justify="left",
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=24,
            pady=(0, 18),
        )

        campos = (
            ("Usuário", self.usuario_var, False),
            ("Código de recuperação", self.codigo_var, False),
            ("Nova senha", self.senha_var, True),
            ("Confirme a nova senha", self.confirmar_var, True),
        )
        self.password_entries = []
        row = 2
        for label, variable, password in campos:
            ctk.CTkLabel(
                card,
                text=label,
                text_color="#CBD5E1",
                font=ctk.CTkFont(size=12, weight="bold"),
            ).grid(
                row=row,
                column=0,
                sticky="w",
                padx=24,
                pady=(0, 5),
            )
            entry = ctk.CTkEntry(
                card,
                textvariable=variable,
                height=38,
                fg_color="#172033",
                border_color=self.BORDER,
                show="●" if password else "",
            )
            entry.grid(
                row=row + 1,
                column=0,
                sticky="ew",
                padx=24,
                pady=(0, 14),
            )
            if password:
                self.password_entries.append(entry)
            row += 2

        ctk.CTkLabel(
            card,
            textvariable=self.status_var,
            text_color="#EF4444",
            wraplength=390,
        ).grid(
            row=row,
            column=0,
            sticky="w",
            padx=24,
            pady=(0, 8),
        )
        row += 1

        ctk.CTkButton(
            card,
            text="Redefinir senha",
            command=self._salvar,
            height=40,
            fg_color=self.BLUE,
            hover_color="#1D4ED8",
            font=ctk.CTkFont(size=12, weight="bold"),
        ).grid(
            row=row,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 24),
        )

        self.dialog.after(100, self.dialog.grab_set)

    def _salvar(self) -> None:
        try:
            self.auth_service.recuperar_senha(
                usuario=self.usuario_var.get(),
                codigo=self.codigo_var.get(),
                nova_senha=self.senha_var.get(),
                confirmar_senha=self.confirmar_var.get(),
            )
        except AuthError as error:
            self.status_var.set(str(error))
            return

        messagebox.showinfo(
            "Senha redefinida",
            "Sua senha foi alterada. Você já pode entrar.",
            parent=self.dialog,
        )
        self.dialog.destroy()


class ContaDialog:
    BG = "#0B1120"
    PANEL = "#0F172A"
    BORDER = "#334155"
    TEXT = "#F8FAFC"
    MUTED = "#94A3B8"
    BLUE = "#2563EB"

    def __init__(
        self,
        parent,
        auth_service: AuthService,
        usuario: Usuario,
    ) -> None:
        self.auth_service = auth_service
        self.usuario = usuario
        self.atual_var = ctk.StringVar()
        self.nova_var = ctk.StringVar()
        self.confirmar_var = ctk.StringVar()
        self.status_var = ctk.StringVar()

        self.dialog = ctk.CTkToplevel(parent)
        self.dialog.title("Minha conta")
        self.dialog.geometry("500x600")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.configure(fg_color=self.BG)
        self.dialog.grid_columnconfigure(0, weight=1)

        card = ctk.CTkFrame(
            self.dialog,
            fg_color=self.PANEL,
            corner_radius=14,
            border_width=1,
            border_color=self.BORDER,
        )
        card.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=24,
            pady=24,
        )
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text="Minha conta",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=self.TEXT,
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=24,
            pady=(24, 4),
        )
        ctk.CTkLabel(
            card,
            text=(
                f"{usuario.nome}  •  {usuario.usuario}\n"
                f"Perfil: {usuario.perfil}"
            ),
            text_color=self.MUTED,
            justify="left",
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=24,
            pady=(0, 18),
        )

        campos = (
            ("Senha atual", self.atual_var),
            ("Nova senha", self.nova_var),
            ("Confirme a nova senha", self.confirmar_var),
        )
        row = 2
        for label, variable in campos:
            ctk.CTkLabel(
                card,
                text=label,
                text_color="#CBD5E1",
                font=ctk.CTkFont(size=12, weight="bold"),
            ).grid(
                row=row,
                column=0,
                sticky="w",
                padx=24,
                pady=(0, 5),
            )
            ctk.CTkEntry(
                card,
                textvariable=variable,
                height=38,
                fg_color="#172033",
                border_color=self.BORDER,
                show="●",
            ).grid(
                row=row + 1,
                column=0,
                sticky="ew",
                padx=24,
                pady=(0, 14),
            )
            row += 2

        ctk.CTkLabel(
            card,
            textvariable=self.status_var,
            text_color="#EF4444",
            wraplength=390,
        ).grid(
            row=row,
            column=0,
            sticky="w",
            padx=24,
            pady=(0, 8),
        )
        row += 1

        ctk.CTkButton(
            card,
            text="Alterar senha",
            command=self._alterar_senha,
            height=40,
            fg_color=self.BLUE,
            hover_color="#1D4ED8",
            font=ctk.CTkFont(size=12, weight="bold"),
        ).grid(
            row=row,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 10),
        )
        row += 1

        ctk.CTkButton(
            card,
            text="Gerar novo código de recuperação",
            command=self._novo_codigo,
            height=38,
            fg_color="#1E293B",
            hover_color="#334155",
        ).grid(
            row=row,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 24),
        )

        self.dialog.after(100, self.dialog.grab_set)

    def _alterar_senha(self) -> None:
        try:
            self.auth_service.alterar_senha(
                usuario_id=self.usuario.id,
                senha_atual=self.atual_var.get(),
                nova_senha=self.nova_var.get(),
                confirmar_senha=self.confirmar_var.get(),
            )
        except AuthError as error:
            self.status_var.set(str(error))
            return

        self.atual_var.set("")
        self.nova_var.set("")
        self.confirmar_var.set("")
        self.status_var.set("")
        messagebox.showinfo(
            "Senha alterada",
            "Sua senha foi alterada com sucesso.",
            parent=self.dialog,
        )

    def _novo_codigo(self) -> None:
        try:
            codigo = self.auth_service.gerar_novo_codigo(
                usuario_id=self.usuario.id,
                senha_atual=self.atual_var.get(),
            )
        except AuthError as error:
            self.status_var.set(str(error))
            return

        self.dialog.clipboard_clear()
        self.dialog.clipboard_append(codigo)
        self.dialog.update()
        messagebox.showinfo(
            "Novo código de recuperação",
            (
                f"Código: {codigo}\n\n"
                "O código foi copiado. Guarde-o em um lugar seguro; "
                "o código anterior deixou de funcionar."
            ),
            parent=self.dialog,
        )


__all__ = [
    "ContaDialog",
    "LoginView",
    "RecuperarSenhaDialog",
]
