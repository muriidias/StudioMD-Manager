import customtkinter as ctk
from tkinter import messagebox, ttk


class ClientesView:
    COLUNAS = (
        "id",
        "nome",
        "empresa",
        "telefone",
        "whatsapp",
        "email",
        "instagram",
        "cidade",
        "observacao",
        "criado_em",
    )

    def __init__(
            self,
            parent,
            controller,
            on_novo_orcamento=None,
        ) -> None:
            self.parent = parent
            self.controller = controller
            self.on_novo_orcamento = on_novo_orcamento

            self.search_var = ctk.StringVar()
            self.total_var = ctk.StringVar(
                value="0 clientes encontrados"
            )

            self.frame = ctk.CTkFrame(
                self.parent,
                fg_color="#111827",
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
                "Clientes.Treeview",
                background="#0F172A",
                foreground="#E2E8F0",
                fieldbackground="#0F172A",
                borderwidth=0,
                rowheight=30,
                font=("Segoe UI", 10),
            )

            style.configure(
                "Clientes.Treeview.Heading",
                background="#1E293B",
                foreground="#F8FAFC",
                borderwidth=0,
                relief="flat",
                font=("Segoe UI", 10, "bold"),
            )

            style.map(
                "Clientes.Treeview",
                background=[("selected", "#2563EB")],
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
                padx=18,
                pady=(18, 8),
            )

            header.grid_columnconfigure(0, weight=1)

            titulo_frame = ctk.CTkFrame(
                header,
                fg_color="transparent",
            )
            titulo_frame.grid(
                row=0,
                column=0,
                sticky="w",
            )

            ctk.CTkLabel(
                titulo_frame,
                text="Clientes",
                font=ctk.CTkFont(
                    size=24,
                    weight="bold",
                ),
                text_color="#F8FAFC",
            ).pack(anchor="w")

            ctk.CTkLabel(
                titulo_frame,
                text="Gerencie os clientes do Studio MD.",
                font=ctk.CTkFont(size=13),
                text_color="#94A3B8",
            ).pack(anchor="w", pady=(3, 0))

            ctk.CTkButton(
                header,
                text="+ Novo cliente",
                command=self.open_add_dialog,
                width=145,
                height=40,
                fg_color="#2563EB",
                hover_color="#1D4ED8",
            ).grid(
                row=0,
                column=1,
                sticky="e",
            )

    def _criar_pesquisa(self) -> None:
            search_frame = ctk.CTkFrame(
                self.frame,
                fg_color="#0F172A",
                corner_radius=8,
            )
            search_frame.grid(
                row=1,
                column=0,
                sticky="ew",
                padx=18,
                pady=10,
            )

            search_frame.grid_columnconfigure(0, weight=1)

            search_entry = ctk.CTkEntry(
                search_frame,
                textvariable=self.search_var,
                placeholder_text=(
                    "Pesquisar por nome, empresa, telefone ou e-mail"
                ),
                height=38,
                fg_color="#1F2937",
                border_color="#334155",
            )
            search_entry.grid(
                row=0,
                column=0,
                sticky="ew",
                padx=(12, 8),
                pady=12,
            )

            search_entry.bind(
                "<Return>",
                lambda _event: self.pesquisar(),
            )

            ctk.CTkButton(
                search_frame,
                text="Pesquisar",
                command=self.pesquisar,
                width=120,
                height=38,
                fg_color="#0EA5E9",
                hover_color="#0284C7",
            ).grid(
                row=0,
                column=1,
                padx=6,
                pady=12,
            )

            ctk.CTkButton(
                search_frame,
                text="Limpar",
                command=self.limpar_pesquisa,
                width=100,
                height=38,
                fg_color="#64748B",
                hover_color="#475569",
            ).grid(
                row=0,
                column=2,
                padx=(6, 12),
                pady=12,
            )

            ctk.CTkLabel(
                search_frame,
                textvariable=self.total_var,
                text_color="#94A3B8",
            ).grid(
                row=1,
                column=0,
                columnspan=3,
                sticky="w",
                padx=12,
                pady=(0, 10),
            )

    def _criar_tabela(self) -> None:
            table_frame = ctk.CTkFrame(
                self.frame,
                fg_color="#0F172A",
                corner_radius=8,
            )
            table_frame.grid(
                row=2,
                column=0,
                sticky="nsew",
                padx=18,
                pady=8,
            )

            table_frame.grid_columnconfigure(0, weight=1)
            table_frame.grid_rowconfigure(0, weight=1)

            self.tree = ttk.Treeview(
                table_frame,
                columns=self.COLUNAS,
                show="headings",
                selectmode="browse",
                style="Clientes.Treeview",
            )

            titulos = {
                "id": "ID",
                "nome": "Nome",
                "empresa": "Empresa",
                "telefone": "Telefone",
                "whatsapp": "WhatsApp",
                "email": "E-mail",
                "instagram": "Instagram",
                "cidade": "Cidade",
                "observacao": "Observações",
                "criado_em": "Criado em",
            }

            larguras = {
                "id": 50,
                "nome": 180,
                "empresa": 150,
                "telefone": 130,
                "whatsapp": 130,
                "email": 190,
                "instagram": 130,
                "cidade": 130,
                "observacao": 240,
                "criado_em": 150,
            }

            for coluna in self.COLUNAS:
                self.tree.heading(
                    coluna,
                    text=titulos[coluna],
                )

                self.tree.column(
                    coluna,
                    width=larguras[coluna],
                    minwidth=50,
                    anchor="center" if coluna == "id" else "w",
                )

            scrollbar_y = ttk.Scrollbar(
                table_frame,
                orient="vertical",
                command=self.tree.yview,
            )

            scrollbar_x = ttk.Scrollbar(
                table_frame,
                orient="horizontal",
                command=self.tree.xview,
            )

            self.tree.configure(
                yscrollcommand=scrollbar_y.set,
                xscrollcommand=scrollbar_x.set,
            )

            self.tree.grid(
                row=0,
                column=0,
                sticky="nsew",
                padx=(12, 0),
                pady=(12, 0),
            )

            scrollbar_y.grid(
                row=0,
                column=1,
                sticky="ns",
                padx=(0, 12),
                pady=(12, 0),
            )

            scrollbar_x.grid(
                row=1,
                column=0,
                sticky="ew",
                padx=(12, 0),
                pady=(0, 12),
            )

            self.tree.bind(
                "<Double-1>",
                lambda _event: self.editar_cliente(),
            )

    def _criar_acoes(self) -> None:
            action_frame = ctk.CTkFrame(
                self.frame,
                fg_color="transparent",
            )
            action_frame.grid(
                row=3,
                column=0,
                sticky="ew",
                padx=18,
                pady=(8, 18),
            )

            ctk.CTkButton(
                action_frame,
                text="Visualizar detalhes",
                command=self.visualizar_detalhes,
                width=150,
                fg_color="#2563EB",
                hover_color="#1D4ED8",
            ).pack(side="left", padx=(0, 8))

            ctk.CTkButton(
                action_frame,
                text="Editar cliente",
                command=self.editar_cliente,
                width=140,
                fg_color="#F59E0B",
                hover_color="#D97706",
            ).pack(side="left", padx=8)

            ctk.CTkButton(
                action_frame,
                text="Novo orçamento",
                command=self.criar_orcamento,
                width=145,
                fg_color="#10B981",
                hover_color="#059669",
            ).pack(side="left", padx=8)

            ctk.CTkButton(
                action_frame,
                text="Excluir cliente",
                command=self.excluir_cliente,
                width=140,
                fg_color="#EF4444",
                hover_color="#DC2626",
            ).pack(side="left", padx=8)

            ctk.CTkButton(
                action_frame,
                text="Atualizar lista",
                command=self.refresh,
                width=130,
                fg_color="#475569",
                hover_color="#334155",
            ).pack(side="right")

    @staticmethod
    def _cliente_para_valores(cliente) -> tuple:
            if isinstance(cliente, (tuple, list)):
                return tuple(cliente)

            return (
                getattr(cliente, "id", ""),
                getattr(cliente, "nome", ""),
                getattr(cliente, "empresa", ""),
                getattr(cliente, "telefone", ""),
                getattr(cliente, "whatsapp", ""),
                getattr(cliente, "email", ""),
                getattr(cliente, "instagram", ""),
                getattr(cliente, "cidade", ""),
                getattr(cliente, "observacao", ""),
                getattr(cliente, "criado_em", ""),
            )

    def refresh(self, termo: str | None = None) -> None:
            for item in self.tree.get_children():
                self.tree.delete(item)

            try:
                clientes = list(
                    self.controller.buscar_clientes(
                        termo=termo,
                    )
                )

                for cliente in clientes:
                    self.tree.insert(
                        "",
                        "end",
                        values=self._cliente_para_valores(cliente),
                    )

                quantidade = len(clientes)

                texto = (
                    "cliente encontrado"
                    if quantidade == 1
                    else "clientes encontrados"
                )

                self.total_var.set(
                    f"{quantidade} {texto}"
                )

            except Exception as erro:
                self.total_var.set(
                    "Erro ao carregar clientes"
                )

                messagebox.showerror(
                    "Erro",
                    (
                        "Não foi possível carregar os clientes."
                        f"\n\n{erro}"
                    ),
                    parent=self.frame.winfo_toplevel(),
                )

    def pesquisar(self) -> None:
            termo = self.search_var.get().strip()
            self.refresh(termo=termo or None)

    def limpar_pesquisa(self) -> None:
            self.search_var.set("")
            self.refresh()

    def _obter_id_selecionado(self) -> int | None:
            selecionados = self.tree.selection()

            if not selecionados:
                messagebox.showwarning(
                    "Nenhum cliente selecionado",
                    "Selecione um cliente na tabela.",
                    parent=self.frame.winfo_toplevel(),
                )
                return None

            valores = self.tree.item(
                selecionados[0],
                "values",
            )

            if not valores:
                return None

            return int(valores[0])

    def _obter_cliente_selecionado(self):
            cliente_id = self._obter_id_selecionado()

            if cliente_id is None:
                return None

            try:
                cliente = self.controller.get_cliente_por_id(
                    cliente_id=cliente_id,
                )

                if cliente is None:
                    messagebox.showwarning(
                        "Cliente não encontrado",
                        (
                            "O cliente selecionado não foi "
                            "encontrado no banco de dados."
                        ),
                        parent=self.frame.winfo_toplevel(),
                    )

                return cliente

            except Exception as erro:
                messagebox.showerror(
                    "Erro",
                    (
                        "Não foi possível carregar o cliente."
                        f"\n\n{erro}"
                    ),
                    parent=self.frame.winfo_toplevel(),
                )
                return None
    def criar_orcamento(self) -> None:
        cliente_id = self._obter_id_selecionado()

        if cliente_id is None:
            return

        if self.on_novo_orcamento is None:
            messagebox.showinfo(
                "Orçamentos",
                "O módulo de orçamentos ainda não está disponível.",
                parent=self.frame.winfo_toplevel(),
            )
            return

        self.on_novo_orcamento(cliente_id)
    def open_add_dialog(self) -> None:
        self._open_cliente_dialog(
            titulo="Adicionar cliente",
            cliente=None,
        )

    def editar_cliente(self) -> None:
        cliente = self._obter_cliente_selecionado()

        if cliente is None:
            return

        self._open_cliente_dialog(
            titulo="Editar cliente",
            cliente=cliente,
        )

    def visualizar_detalhes(self) -> None:
        cliente = self._obter_cliente_selecionado()

        if cliente is None:
            return

        def valor(atributo: str) -> str:
            return str(
                getattr(cliente, atributo, "") or "-"
            )

        texto = (
            f"Nome: {valor('nome')}\n\n"
            f"Empresa: {valor('empresa')}\n\n"
            f"Telefone: {valor('telefone')}\n\n"
            f"WhatsApp: {valor('whatsapp')}\n\n"
            f"E-mail: {valor('email')}\n\n"
            f"Instagram: {valor('instagram')}\n\n"
            f"Cidade: {valor('cidade')}\n\n"
            f"Observações: {valor('observacao')}\n\n"
            f"Criado em: {valor('criado_em')}"
        )

        messagebox.showinfo(
            "Detalhes do cliente",
            texto,
            parent=self.frame.winfo_toplevel(),
        )

    def excluir_cliente(self) -> None:
        cliente = self._obter_cliente_selecionado()

        if cliente is None:
            return

        cliente_id = getattr(cliente, "id", None)
        cliente_nome = getattr(
            cliente,
            "nome",
            "Cliente",
        )

        if cliente_id is None:
            messagebox.showerror(
                "Erro",
                "O cliente selecionado não possui ID.",
                parent=self.frame.winfo_toplevel(),
            )
            return

        confirmar = messagebox.askyesno(
            "Excluir cliente",
            (
                f"Tem certeza de que deseja excluir "
                f"“{cliente_nome}”?\n\n"
                "Essa ação não poderá ser desfeita."
            ),
            parent=self.frame.winfo_toplevel(),
        )

        if not confirmar:
            return

        try:
            self.controller.excluir_cliente(
                cliente_id=cliente_id,
            )

            self.refresh(
                termo=self.search_var.get().strip()
                or None
            )

            messagebox.showinfo(
                "Cliente excluído",
                "O cliente foi excluído com sucesso.",
                parent=self.frame.winfo_toplevel(),
            )

        except Exception as erro:
            messagebox.showerror(
                "Erro",
                (
                    "Não foi possível excluir o cliente."
                    f"\n\n{erro}"
                ),
                parent=self.frame.winfo_toplevel(),
            )

    def _open_cliente_dialog(
        self,
        titulo: str,
        cliente=None,
    ) -> None:
        editando = cliente is not None
        janela_principal = self.frame.winfo_toplevel()

        def obter_valor(atributo: str) -> str:
            if cliente is None:
                return ""

            return str(
                getattr(cliente, atributo, "") or ""
            )

        cliente_id = (
            getattr(cliente, "id", None)
            if editando
            else None
        )

        dialog = ctk.CTkToplevel(
            janela_principal
        )
        dialog.title(titulo)
        dialog.geometry("720x640")
        dialog.minsize(650, 580)
        dialog.configure(fg_color="#0B1120")
        dialog.transient(janela_principal)

        dialog.grid_columnconfigure(0, weight=1)
        dialog.grid_rowconfigure(0, weight=1)

        container = ctk.CTkScrollableFrame(
            dialog,
            fg_color="#111827",
            corner_radius=12,
        )
        container.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=20,
            pady=20,
        )

        container.grid_columnconfigure(0, weight=1)
        container.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            container,
            text=titulo,
            font=ctk.CTkFont(
                size=24,
                weight="bold",
            ),
            text_color="#F8FAFC",
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            padx=20,
            pady=(18, 4),
        )

        ctk.CTkLabel(
            container,
            text=(
                "Altere as informações do cliente."
                if editando
                else "Preencha as informações do cliente."
            ),
            text_color="#94A3B8",
        ).grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="w",
            padx=20,
            pady=(0, 16),
        )

        def criar_campo(
            titulo_campo: str,
            linha: int,
            coluna: int,
            placeholder: str,
            valor_inicial: str,
        ) -> ctk.CTkEntry:
            campo_frame = ctk.CTkFrame(
                container,
                fg_color="transparent",
            )
            campo_frame.grid(
                row=linha,
                column=coluna,
                sticky="ew",
                padx=(
                    20 if coluna == 0 else 8,
                    8 if coluna == 0 else 20,
                ),
                pady=7,
            )

            campo_frame.grid_columnconfigure(
                0,
                weight=1,
            )

            ctk.CTkLabel(
                campo_frame,
                text=titulo_campo,
                text_color="#CBD5E1",
                anchor="w",
            ).grid(
                row=0,
                column=0,
                sticky="ew",
                pady=(0, 5),
            )

            entry = ctk.CTkEntry(
                campo_frame,
                placeholder_text=placeholder,
                height=38,
                fg_color="#1F2937",
                border_color="#334155",
                text_color="#F8FAFC",
            )
            entry.grid(
                row=1,
                column=0,
                sticky="ew",
            )

            if valor_inicial:
                entry.insert(0, valor_inicial)

            return entry

        nome_entry = criar_campo(
            "Nome *",
            2,
            0,
            "Nome do cliente",
            obter_valor("nome"),
        )

        empresa_entry = criar_campo(
            "Empresa",
            2,
            1,
            "Empresa ou marca",
            obter_valor("empresa"),
        )

        telefone_entry = criar_campo(
            "Telefone",
            3,
            0,
            "(00) 0000-0000",
            obter_valor("telefone"),
        )

        whatsapp_entry = criar_campo(
            "WhatsApp",
            3,
            1,
            "(00) 00000-0000",
            obter_valor("whatsapp"),
        )

        email_entry = criar_campo(
            "E-mail",
            4,
            0,
            "cliente@email.com",
            obter_valor("email"),
        )

        instagram_entry = criar_campo(
            "Instagram",
            4,
            1,
            "@usuario",
            obter_valor("instagram"),
        )

        cidade_entry = criar_campo(
            "Cidade",
            5,
            0,
            "Cidade do cliente",
            obter_valor("cidade"),
        )

        observacao_frame = ctk.CTkFrame(
            container,
            fg_color="transparent",
        )
        observacao_frame.grid(
            row=6,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=20,
            pady=7,
        )

        observacao_frame.grid_columnconfigure(
            0,
            weight=1,
        )

        ctk.CTkLabel(
            observacao_frame,
            text="Observações",
            text_color="#CBD5E1",
            anchor="w",
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(0, 5),
        )

        observacao_text = ctk.CTkTextbox(
            observacao_frame,
            height=95,
            fg_color="#1F2937",
            border_color="#334155",
            border_width=1,
            text_color="#F8FAFC",
        )
        observacao_text.grid(
            row=1,
            column=0,
            sticky="ew",
        )

        observacao_inicial = obter_valor(
            "observacao"
        )

        if observacao_inicial:
            observacao_text.insert(
                "1.0",
                observacao_inicial,
            )

        botoes_frame = ctk.CTkFrame(
            container,
            fg_color="transparent",
        )
        botoes_frame.grid(
            row=7,
            column=0,
            columnspan=2,
            sticky="e",
            padx=20,
            pady=(18, 22),
        )

        def salvar() -> None:
            nome = nome_entry.get().strip()
            empresa = empresa_entry.get().strip()
            telefone = telefone_entry.get().strip()
            whatsapp = whatsapp_entry.get().strip()
            email = email_entry.get().strip()
            instagram = instagram_entry.get().strip()
            cidade = cidade_entry.get().strip()
            observacao = observacao_text.get(
                "1.0",
                "end",
            ).strip()

            erro = self.controller.validar_cliente(
                nome=nome,
                telefone=telefone,
                email=email,
                instagram=instagram,
                empresa=empresa,
                cidade=cidade,
                whatsapp=whatsapp,
                cliente_id=cliente_id,
            )

            if erro:
                messagebox.showwarning(
                    "Dados inválidos",
                    erro,
                    parent=dialog,
                )
                return

            try:
                salvar_button.configure(
                    state="disabled",
                    text="Salvando...",
                )

                self.controller.salvar_cliente(
                    nome=nome,
                    telefone=telefone,
                    observacao=observacao,
                    cliente_id=cliente_id,
                    email=email,
                    instagram=instagram,
                    empresa=empresa,
                    cidade=cidade,
                    whatsapp=whatsapp,
                )

                self.refresh(
                    termo=self.search_var.get().strip()
                    or None
                )

                messagebox.showinfo(
                    "Sucesso",
                    (
                        "Cliente atualizado com sucesso."
                        if editando
                        else "Cliente cadastrado com sucesso."
                    ),
                    parent=dialog,
                )

                dialog.destroy()

            except Exception as erro_salvar:
                salvar_button.configure(
                    state="normal",
                    text=(
                        "Atualizar cliente"
                        if editando
                        else "Salvar cliente"
                    ),
                )

                messagebox.showerror(
                    "Erro",
                    (
                        "Não foi possível salvar o cliente."
                        f"\n\n{erro_salvar}"
                    ),
                    parent=dialog,
                )

        ctk.CTkButton(
            botoes_frame,
            text="Cancelar",
            command=dialog.destroy,
            width=120,
            height=40,
            fg_color="#475569",
            hover_color="#334155",
        ).pack(
            side="left",
            padx=(0, 10),
        )

        salvar_button = ctk.CTkButton(
            botoes_frame,
            text=(
                "Atualizar cliente"
                if editando
                else "Salvar cliente"
            ),
            command=salvar,
            width=155,
            height=40,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
        )
        salvar_button.pack(side="left")

        dialog.bind(
            "<Escape>",
            lambda _event: dialog.destroy(),
        )

        dialog.bind(
            "<Control-Return>",
            lambda _event: salvar(),
        )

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

        nome_entry.focus_set()
        dialog.after(100, dialog.grab_set)


__all__ = ["ClientesView"]