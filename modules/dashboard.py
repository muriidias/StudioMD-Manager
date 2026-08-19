import tkinter as tk
from tkinter import messagebox, ttk

import customtkinter as ctk
from modules.cliente_controller import ClienteController
from modules.cliente_service import ClienteService


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


class Dashboard:
    def __init__(self, root: ctk.CTk) -> None:
        self.root = root
        self.root.title("StudioMD Manager")
        self.root.geometry("960x620")
        self.root.minsize(920, 560)
        self.root.configure(fg_color="#0f1726")

        self.controller = ClienteController(ClienteService())
        self.selected_cliente_id = None

        # Layout: sidebar (left), header (top), main content (center)
        self.create_layout()
        # Start with dashboard module
        self.show_dashboard()

    def create_layout(self) -> None:
        # root grid: column 0 = sidebar, column 1 = main
        self.root.grid_columnconfigure(0, weight=0)
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(1, weight=1)

        # Sidebar
        self.sidebar = ctk.CTkFrame(self.root, width=200, fg_color="#0b1220", corner_radius=8)
        self.sidebar.grid(row=0, column=0, rowspan=2, sticky="nsw", padx=(12, 6), pady=12)
        self.sidebar.grid_propagate(False)

        # Header
        self.header = ctk.CTkFrame(self.root, fg_color="#111827", height=64, corner_radius=8)
        self.header.grid(row=0, column=1, sticky="new", padx=(6, 12), pady=(12, 6))
        self.header.grid_propagate(False)

        title_label = ctk.CTkLabel(
            self.header,
            text="StudioMD Manager",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#ffffff",
        )
        title_label.place(x=16, y=16)

        self.total_label = ctk.CTkLabel(
            self.header,
            text="Total de clientes: 0",
            font=ctk.CTkFont(size=12),
            text_color="#9ca3af",
        )
        self.total_label.place(relx=0.95, rely=0.5, anchor="e")

        # Main content area
        self.main = ctk.CTkFrame(self.root, fg_color="#0f1726", corner_radius=8)
        self.main.grid(row=1, column=1, sticky="nsew", padx=(6, 12), pady=(6, 12))
        self.main.grid_columnconfigure(0, weight=1)
        self.main.grid_rowconfigure(0, weight=1)

        # Navigation buttons in sidebar
        ctk.CTkButton(self.sidebar, text="🏠  Dashboard", command=self.show_dashboard, fg_color="#2563eb", corner_radius=6).pack(fill="x", padx=12, pady=(20, 6))
        ctk.CTkButton(self.sidebar, text="👥  Clientes", command=self.show_clientes, fg_color="#0ea5e9", corner_radius=6).pack(fill="x", padx=12, pady=6)
        ctk.CTkButton(self.sidebar, text="📋  Pedidos", command=self.show_pedidos, fg_color="#10b981", corner_radius=6).pack(fill="x", padx=12, pady=6)
        ctk.CTkButton(self.sidebar, text="💰  Orçamentos", command=lambda: None, fg_color="#f59e0b", corner_radius=6).pack(fill="x", padx=12, pady=6)
        ctk.CTkButton(self.sidebar, text="📊  Financeiro", command=lambda: None, fg_color="#8b5cf6", corner_radius=6).pack(fill="x", padx=12, pady=6)
        ctk.CTkButton(self.sidebar, text="📅  Agenda", command=lambda: None, fg_color="#06b6d4", corner_radius=6).pack(fill="x", padx=12, pady=6)
        ctk.CTkButton(self.sidebar, text="⚙  Configurações", command=lambda: None, fg_color="#6b7280", corner_radius=6).pack(fill="x", padx=12, pady=6)

        # Area where module frames will be stacked
        self.module_container = ctk.CTkFrame(self.main, fg_color="#0f1726", corner_radius=6)
        self.module_container.grid(row=0, column=0, sticky="nsew")

        # Variables used by dashboard view
        self.nome_var = ctk.StringVar()
        self.telefone_var = ctk.StringVar()
        self.email_var = ctk.StringVar()
        self.instagram_var = ctk.StringVar()
        self.observacao_var = ctk.StringVar()
        self.search_var = ctk.StringVar()

        # Keep references to created widgets for later use
        self.tree = None

    def _clear_module(self) -> None:
        for child in list(self.module_container.winfo_children()):
            child.destroy()

    def show_dashboard(self) -> None:
        self._clear_module()
        self.create_dashboard_view()
        self.load_clientes()

    def show_clientes(self) -> None:
        self._clear_module()
        frame = ctk.CTkFrame(self.module_container, fg_color="#0f1726")
        frame.pack(fill="both", expand=True, padx=16, pady=16)
        ctk.CTkLabel(frame, text="Módulo Clientes (em construção)", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=20)

    def show_pedidos(self) -> None:
        self._clear_module()
        frame = ctk.CTkFrame(self.module_container, fg_color="#0f1726")
        frame.pack(fill="both", expand=True, padx=16, pady=16)
        ctk.CTkLabel(frame, text="Módulo Pedidos (em construção)", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=20)

    def create_dashboard_view(self) -> None:
        content_frame = ctk.CTkFrame(self.module_container, fg_color="#111827")
        content_frame.pack(fill="both", expand=True, padx=16, pady=12)
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_columnconfigure(1, weight=2)

        form_frame = ctk.CTkFrame(content_frame, fg_color="#0f1726")
        form_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=10)
        form_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            form_frame,
            text="Cadastro de cliente",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#ffffff",
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))

        ctk.CTkLabel(form_frame, text="Nome", text_color="#d1d5db").grid(
            row=1, column=0, sticky="w", padx=16, pady=(8, 4)
        )
        ctk.CTkEntry(form_frame, textvariable=self.nome_var, width=280, fg_color="#1f2937").grid(
            row=2, column=0, sticky="ew", padx=16
        )

        ctk.CTkLabel(form_frame, text="Telefone", text_color="#d1d5db").grid(
            row=3, column=0, sticky="w", padx=16, pady=(12, 4)
        )
        ctk.CTkEntry(form_frame, textvariable=self.telefone_var, width=280, fg_color="#1f2937").grid(
            row=4, column=0, sticky="ew", padx=16
        )

        ctk.CTkLabel(form_frame, text="Email", text_color="#d1d5db").grid(
            row=5, column=0, sticky="w", padx=16, pady=(12, 4)
        )
        ctk.CTkEntry(form_frame, textvariable=self.email_var, width=280, fg_color="#1f2937").grid(
            row=6, column=0, sticky="ew", padx=16
        )

        ctk.CTkLabel(form_frame, text="Instagram", text_color="#d1d5db").grid(
            row=7, column=0, sticky="w", padx=16, pady=(12, 4)
        )
        ctk.CTkEntry(form_frame, textvariable=self.instagram_var, width=280, fg_color="#1f2937").grid(
            row=8, column=0, sticky="ew", padx=16
        )

        ctk.CTkLabel(form_frame, text="Observação", text_color="#d1d5db").grid(
            row=9, column=0, sticky="w", padx=16, pady=(12, 4)
        )
        ctk.CTkEntry(form_frame, textvariable=self.observacao_var, width=280, fg_color="#1f2937").grid(
            row=10, column=0, sticky="ew", padx=16
        )

        button_frame = ctk.CTkFrame(form_frame, fg_color="#111827")
        button_frame.grid(row=11, column=0, sticky="ew", padx=16, pady=16)
        button_frame.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkButton(
            button_frame,
            text="Salvar",
            command=self.on_save,
            fg_color="#2563eb",
        ).grid(row=0, column=0, padx=4, pady=8, sticky="ew")
        ctk.CTkButton(
            button_frame,
            text="Atualizar",
            command=self.on_update,
            fg_color="#0ea5e9",
        ).grid(row=0, column=1, padx=4, pady=8, sticky="ew")
        ctk.CTkButton(
            button_frame,
            text="Limpar",
            command=self.clear_form,
            fg_color="#6b7280",
        ).grid(row=0, column=2, padx=4, pady=8, sticky="ew")

        table_frame = ctk.CTkFrame(content_frame, fg_color="#0f1726")
        table_frame.grid(row=0, column=1, sticky="nsew", pady=10)
        table_frame.grid_rowconfigure(1, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        search_bar = ctk.CTkFrame(table_frame, fg_color="#111827")
        search_bar.grid(row=0, column=0, sticky="ew", padx=16, pady=16)
        search_bar.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(search_bar, text="Buscar", text_color="#d1d5db").grid(
            row=0, column=0, sticky="w", padx=(0, 10)
        )
        ctk.CTkEntry(search_bar, textvariable=self.search_var, fg_color="#1f2937").grid(
            row=0, column=1, sticky="ew", padx=(0, 10)
        )
        ctk.CTkButton(
            search_bar,
            text="Pesquisar",
            command=self.on_search,
            fg_color="#2563eb",
        ).grid(row=0, column=2, padx=4)
        ctk.CTkButton(
            search_bar,
            text="Limpar",
            command=self.on_clear_search,
            fg_color="#6b7280",
        ).grid(row=0, column=3, padx=4)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background="#0f1726",
            foreground="#e2e8f0",
            fieldbackground="#0f1726",
            rowheight=28,
            bordercolor="#1f2937",
            borderwidth=0,
        )
        style.configure("Treeview.Heading", background="#111827", foreground="#f8fafc", relief="flat")
        style.map("Treeview.Heading", background=[("active", "#2563eb")])

        columns = ("id", "nome", "telefone", "email", "instagram", "observacao", "criado_em")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        self.tree.heading("id", text="ID")
        self.tree.heading("nome", text="Nome")
        self.tree.heading("telefone", text="Telefone")
        self.tree.heading("email", text="Email")
        self.tree.heading("instagram", text="Instagram")
        self.tree.heading("observacao", text="Observação")
        self.tree.heading("criado_em", text="Criado em")
        self.tree.column("id", width=50, anchor="center")
        self.tree.column("nome", width=220)
        self.tree.column("telefone", width=140)
        self.tree.column("email", width=180)
        self.tree.column("instagram", width=120)
        self.tree.column("observacao", width=260)
        self.tree.column("criado_em", width=160, anchor="center")
        self.tree.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))
        self.tree.bind("<<TreeviewSelect>>", self.on_select_cliente)

        action_frame = ctk.CTkFrame(table_frame, fg_color="#111827")
        action_frame.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 16))
        action_frame.grid_columnconfigure(0, weight=1)
        ctk.CTkButton(
            action_frame,
            text="Excluir cliente",
            command=self.on_delete,
            fg_color="#ef4444",
        ).grid(row=0, column=0, sticky="w")

    def on_save(self) -> None:
        error = self.controller.validar_cliente(self.nome_var.get(), self.telefone_var.get(), self.email_var.get(), self.instagram_var.get())
        if error:
            messagebox.showwarning("Aviso", error)
            return

        self.controller.salvar_cliente(
            self.nome_var.get(),
            self.telefone_var.get(),
            self.observacao_var.get(),
            None,
            self.email_var.get(),
            self.instagram_var.get(),
        )
        messagebox.showinfo("Sucesso", "Cliente salvo com sucesso.")
        self.clear_form()
        self.load_clientes()

    def on_update(self) -> None:
        if self.selected_cliente_id is None:
            messagebox.showwarning("Aviso", "Selecione um cliente para atualizar.")
            return

        error = self.controller.validar_cliente(self.nome_var.get(), self.telefone_var.get(), self.email_var.get(), self.instagram_var.get(), self.selected_cliente_id)
        if error:
            messagebox.showwarning("Aviso", error)
            return

        self.controller.salvar_cliente(
            self.nome_var.get(),
            self.telefone_var.get(),
            self.observacao_var.get(),
            self.selected_cliente_id,
            self.email_var.get(),
            self.instagram_var.get(),
        )
        messagebox.showinfo("Sucesso", "Cliente atualizado com sucesso.")
        self.clear_form()
        self.load_clientes()

    def on_search(self) -> None:
        self.load_clientes(self.search_var.get())

    def on_clear_search(self) -> None:
        self.search_var.set("")
        self.load_clientes()

    def on_delete(self) -> None:
        if self.selected_cliente_id is None:
            messagebox.showwarning("Aviso", "Selecione um cliente para excluir.")
            return

        confirmation = messagebox.askyesno(
            "Confirmar exclusão",
            "Tem certeza de que deseja excluir o cliente selecionado?",
        )
        if not confirmation:
            return

        self.controller.excluir_cliente(self.selected_cliente_id)
        messagebox.showinfo("Sucesso", "Cliente excluído com sucesso.")
        self.clear_form()
        self.load_clientes()

    def on_select_cliente(self, event: tk.Event) -> None:
        selected = self.tree.selection()
        if not selected:
            return

        values = self.tree.item(selected[0], "values")
        if not values:
            return

        self.selected_cliente_id = int(values[0])
        self.nome_var.set(values[1])
        self.telefone_var.set(values[2])
        # email index 3, instagram 4, observacao 5
        self.email_var.set(values[3] or "")
        self.instagram_var.set(values[4] or "")
        self.observacao_var.set(values[5] or "")

    def clear_form(self) -> None:
        self.selected_cliente_id = None
        self.nome_var.set("")
        self.telefone_var.set("")
        self.email_var.set("")
        self.instagram_var.set("")
        self.observacao_var.set("")

    def load_clientes(self, termo: str | None = None) -> None:
        if self.tree is None:
            return
        for row in self.tree.get_children():
            self.tree.delete(row)

        clientes = self.controller.buscar_clientes(termo)
        self.total_label.configure(text=f"Total de clientes: {len(clientes)}")

        for cliente in clientes:
            # cliente: (id, nome, telefone, email, instagram, observacao, criado_em)
            self.tree.insert("", "end", values=cliente)
