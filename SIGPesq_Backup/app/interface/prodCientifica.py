import tkinter as tk
from tkinter import ttk, messagebox
from app.interface.adicionarAutor import TelaAdicionarAutor
from app.banco.actions import producaoCientifica, projeto, participante

#CORES
camp1 = "Lavender"
camp2 = "LavenderBlush"
camp3 = "LavenderBlush2"
# POP-UP DE ADICIONAR
camp4 = "lightsteelblue3"


# JANELA DA APLICAÇÃO
class TelaProducaoCientifica(tk.Frame):
    def __init__(self, parent, controller=None):
        super().__init__(parent)

        self.controller = controller
        self.lista_autores = []
        self.opcoesProjetos = {}

        self.configure(bg=camp3)

        self.criarElementos()
        self.exibirElementos()

    def criarElementos(self):
        self.fundoProdCient = tk.Frame(
            self,
            width=1280,
            height=720,
            bg=camp1
        )

        self.camposForm = tk.Frame(
            self.fundoProdCient,
            padx=30,
            pady=20,
            bg=self.fundoProdCient.cget("bg")
        )

        # TÍTULO PRINCIPAL
        self.tituloForm = tk.Label(
            self.camposForm,
            text="Produções Científicas",
            font=("Montserrat", 24, "bold"),
            bg=self.fundoProdCient.cget("bg"),
            fg="black"
        )

        # FRAME SUPERIOR
        self.gradeSuperior = tk.Frame(
            self.camposForm,
            bg=self.fundoProdCient.cget("bg")
        )

        # CAMPOS DE ENTRADA
        #TITULO
        self.labelTitulo = tk.Label(
            self.gradeSuperior,
            text="Título:",
            font=("Montserrat", 15),
            bg=self.fundoProdCient.cget("bg"),
            fg="black",
            anchor="w"
        )
        self.campoTitulo = self.criarCampo(parent=self.gradeSuperior, width=28)
        self.placeholder(self.campoTitulo, "Inserir manualmente")

        # ANO DE PUBLICAÇÃO
        self.labelAno = tk.Label(
            self.gradeSuperior,
            text="Ano de\nPublicação:",
            font=("Montserrat", 15),
            bg=self.fundoProdCient.cget("bg"),
            fg="black",
            anchor="w",
            justify="left"
        )
        self.campoAnoPublicacao = self.criarCampo(parent=self.gradeSuperior, width=28)
        self.placeholder(self.campoAnoPublicacao, "Inserir manualmente")
        vcmd_ano = (self.register(self.validarAno), "%P")
        self.campoAnoPublicacao.config(validate="key", validatecommand=vcmd_ano)

        
        estiloCategoria = ttk.Style()
        estiloCategoria.theme_use("clam")
        estiloCategoria.configure(
            "Categoria.TCombobox",
            font=("Montserrat", 15),
            foreground="black",
            background=camp2,
            fieldbackground=camp2,
            padding=5,
            border=2
        )
        estiloCategoria.map(
            "Categoria.TCombobox",
            fieldbackground=[("readonly", camp2), ("!disabled", camp2)],
            background=[("readonly", camp2), ("!disabled", camp2)]
        )

        self.gradeSuperior.option_add("*TCombobox*Listbox.background", "white")
        self.gradeSuperior.option_add("*TCombobox*Listbox.foreground", "black")
        self.gradeSuperior.option_add("*TCombobox*Listbox.font", ("Montserrat", 15))
        self.gradeSuperior.option_add("*TCombobox*font", ("Montserrat", 15))
        
        #TIPO DE PRODUÇÃO
        self.labelTipo = tk.Label(
            self.gradeSuperior,
            text="Tipo de\nProdução:",
            font=("Montserrat", 15),
            bg=self.fundoProdCient.cget("bg"),
            fg="black",
            anchor="w",
            justify="left"
        )
        self.campoTipoProducao = ttk.Combobox(
            self.gradeSuperior,
            width=26,
            values=[
                "Tipo",
                "Artigo",
                "Revista",
                "Livro",
                "Outro"
            ],
            state="readonly",
            style="Categoria.TCombobox"
        )
        self.campoTipoProducao.current(0)
        self.campoTipoProducao.bind("<<ComboboxSelected>>", self.aoSelecionarTipoProducao)

        # AUTORES
        self.labelAutores = tk.Label(
            self.gradeSuperior,
            text="Autores:",
            font=("Montserrat", 15),
            bg=self.fundoProdCient.cget("bg"),
            fg="black",
            anchor="w"
        )
        self.campoAutores = tk.Entry(
            self.gradeSuperior,
            width=28,
            bg="white",
            readonlybackground=camp2,
            fg="gray",
            font=("Montserrat", 15),
            bd=2
        )
        self.campoAutores.insert(0, "")
        self.campoAutores.config(state="readonly")

        # Dados obrigatorios para a persistencia no banco
        self.labelCodigo = tk.Label(self.gradeSuperior, text="Código:",
            font=("Montserrat", 15), bg=camp1, fg="black")
        self.campoCodigo = self.criarCampo(parent=self.gradeSuperior, width=28)
        self.labelProjeto = tk.Label(self.gradeSuperior, text="Projeto:",
            font=("Montserrat", 15), bg=camp1, fg="black")
        self.campoProjeto = ttk.Combobox(self.gradeSuperior, width=26,
            state="readonly", style="Categoria.TCombobox",
            postcommand=self.carregarProjetos)
        self.labelMeio = tk.Label(self.gradeSuperior, text="Meio de\ndivulgação:",
            font=("Montserrat", 15), bg=camp1, fg="black", justify="left")
        self.campoMeio = self.criarCampo(parent=self.gradeSuperior, width=28)

        # FRAME INFERIOR
        self.containerAutores = tk.Frame(
            self.camposForm,
            bg=self.fundoProdCient.cget("bg")
        )

        self.listboxAutores = tk.Listbox(
            self.containerAutores,
            font=("Montserrat", 13),
            bg=camp2,
            fg="black",
            selectbackground=camp4,
            selectforeground="black",
            height=7,
            bd=1,
            relief="solid",
            highlightthickness=0
        )

        self.frameBotoesAutores = tk.Frame(
            self.containerAutores,
            bg=self.fundoProdCient.cget("bg")
        )

        self.btnAdicionarAutor = tk.Button(
            self.frameBotoesAutores,
            text="Adicionar",
            font=("Montserrat", 13, "bold"),
            bg=camp3,
            fg="black",
            bd=1,
            relief="solid",
            command=self.abrirTelaAutores
        )

        self.btnExcluirAutor = tk.Button(
            self.frameBotoesAutores,
            text="Excluir",
            font=("Montserrat", 13, "bold"),
            bg=camp3,
            fg="black",
            bd=1,
            relief="solid",
            command=self.excluirAutorSelecionado
        )

    # CAMPOS DE ENTRADA DE INFORMAÇÕES
    def criarCampo(self, parent=None, width=30, hidden=""):
        destino = parent if parent is not None else self.camposForm
        if hidden == "hidden":
            return tk.Entry(
                destino,
                width=width,
                bg=camp2,
                fg="black",
                font=("Montserrat", 15),
                bd=2,
                show="●"
            )
        return tk.Entry(
            destino,
            width=width,
            bg=camp2,
            fg="black",
            font=("Montserrat", 15),
            bd=2
        )

    def placeholder(self, campo, texto):
        campo.insert(0, texto)
        campo.config(fg="gray")

        def remover(event):
            if campo.get() == texto:
                campo.delete(0, tk.END)
                campo.config(fg="black")

        def adicionar(event):
            if campo.get() == "":
                campo.insert(0, texto)
                campo.config(fg="gray")

        campo.bind("<FocusIn>", remover)
        campo.bind("<FocusOut>", adicionar)

    def validarAno(self, texto_proposto):
        if texto_proposto == "":
            return True

        if (self.campoAnoPublicacao.cget("fg") == "gray" and texto_proposto == "Inserir manualmente"):
            return True

        return texto_proposto.isdigit() and len(texto_proposto) <= 4

    def atualizarListaAutores(self):
        self.listboxAutores.delete(0, tk.END)

        for i, (cpf, nome) in enumerate(self.lista_autores, start=1):
            self.listboxAutores.insert(tk.END, f"Autor {i}: {nome} (CPF {cpf})")

        self.campoAutores.config(state="normal")
        self.campoAutores.delete(0, tk.END)
        if self.lista_autores:
            resumo = ", ".join(nome for _, nome in self.lista_autores)
            self.campoAutores.insert(0, resumo)
            self.campoAutores.config(fg="black")
        else:
            self.campoAutores.insert(0, "Inserir manualmente")
            self.campoAutores.config(fg="gray")
        self.campoAutores.config(state="readonly")

    def carregarProjetos(self):
        try:
            projetos = projeto.consultar()

            self.opcoesProjetos = {
                f"{p[0]} - {p[1]}": p[0]
                for p in projetos
            }

            self.campoProjeto["values"] = list(self.opcoesProjetos)

            if self.campoProjeto.get() not in self.opcoesProjetos:
                self.campoProjeto.set("")

        except Exception as erro:
            self.opcoesProjetos = {}
            self.campoProjeto["values"] = ()
            self.campoProjeto.set("")

            messagebox.showerror(
                "Erro",
                str(erro),
                parent=self.winfo_toplevel()
            )

    def abrirTelaAutores(self):
        try:
            registros = participante.consultar()

            participantes = [
                (p[0], p[1])
                for p in registros
            ]

        except Exception as erro:
            messagebox.showerror(
                "Erro",
                str(erro),
                parent=self.winfo_toplevel()
            )
            return

        def ao_confirmar_autores(autores_confirmados):
            self.lista_autores = list(autores_confirmados)
            self.atualizarListaAutores()

        TelaAdicionarAutor(
            self.winfo_toplevel(),
            autores_iniciais=self.lista_autores,
            ao_confirmar=ao_confirmar_autores,
            participantes=participantes
        )

    def cadastrar(self):
        try:
            codigo = self.campoCodigo.get().strip()

            if (
                not codigo.isascii()
                or not codigo.isdecimal()
                or len(codigo) > 10
                or not 1 <= int(codigo) <= 2147483647
            ):
                raise ValueError("Informe um código inteiro positivo válido.")

            titulo = self.campoTitulo.get().strip()

            if self.campoTitulo.cget("fg") == "gray" or not titulo or len(titulo) > 50:
                raise ValueError("Informe um título de até 50 caracteres.")

            ano = self.campoAnoPublicacao.get().strip()

            if (
                not ano.isascii()
                or not ano.isdecimal()
                or len(ano) != 4
                or not 1000 <= int(ano) <= 9999
            ):
                raise ValueError(
                    "Informe um ano de publicação válido, com quatro dígitos."
                )

            tipo = self.campoTipoProducao.get().strip()

            if (
                not tipo
                or tipo in ("Tipo", "Outro", "Digite o tipo...")
                or len(tipo) > 50
            ):
                raise ValueError("Informe um tipo de produção de até 50 caracteres.")

            meio = self.campoMeio.get().strip()

            if not meio or len(meio) > 50:
                raise ValueError(
                    "Informe um meio de divulgação de até 50 caracteres."
                )

            codigoProjeto = self.opcoesProjetos.get(
                self.campoProjeto.get()
            )

            if codigoProjeto is None:
                raise ValueError("Selecione um projeto cadastrado.")

            autores = [
                cpf for cpf, _ in self.lista_autores
            ]

            if not autores:
                raise ValueError(
                    "A produção científica deve possuir pelo menos um autor."
                )

            producaoCientifica.criar(
                int(codigo),
                titulo,
                tipo,
                int(ano),
                meio,
                codigoProjeto,
                autores
            )

        except ValueError as erro:
            messagebox.showwarning(
                "Atenção",
                str(erro),
                parent=self.winfo_toplevel()
            )
            return

        except Exception as erro:
            messagebox.showerror(
                "Erro",
                str(erro),
                parent=self.winfo_toplevel()
            )
            return

        messagebox.showinfo(
            "Sucesso",
            "Produção científica cadastrada.",
            parent=self.winfo_toplevel()
        )

    def excluirAutorSelecionado(self):
        selecao = self.listboxAutores.curselection()
        if not selecao:
            messagebox.showwarning(
                "Atenção",
                "Selecione um autor na lista abaixo para excluir.",
                parent=self.winfo_toplevel()
            )
            return

        indice = selecao[0]
        self.lista_autores.pop(indice)
        self.atualizarListaAutores()

    def aoSelecionarTipoProducao(self, event=None):
        tipo_escolhido = self.campoTipoProducao.get()

        if tipo_escolhido == "Outro":
            self.campoTipoProducao.config(state="normal")
            self.campoTipoProducao.delete(0, tk.END)
            self.campoTipoProducao.insert(0, "Digite o tipo...")
            self.campoTipoProducao.config(foreground="gray")

            def ao_focar(e):
                if (
                    self.campoTipoProducao.cget("foreground") == "gray"
                    or self.campoTipoProducao.get() == "Digite o tipo..."
                ):
                    self.campoTipoProducao.delete(0, tk.END)
                    self.campoTipoProducao.config(foreground="black")

            def ao_sair(e):
                if self.campoTipoProducao.get().strip() == "":
                    self.campoTipoProducao.delete(0, tk.END)
                    self.campoTipoProducao.insert(0, "Digite o tipo...")
                    self.campoTipoProducao.config(foreground="gray")

            self.campoTipoProducao.bind("<FocusIn>", ao_focar)
            self.campoTipoProducao.bind("<FocusOut>", ao_sair)
            self.campoTipoProducao.focus_set()
        else:
            self.campoTipoProducao.unbind("<FocusIn>")
            self.campoTipoProducao.unbind("<FocusOut>")
            self.campoTipoProducao.config(foreground="black", state="readonly")

    # ==================== EXIBIÇÃO ====================
    def exibirElementos(self):
        self.fundoProdCient.pack_propagate(False)
        self.fundoProdCient.pack(fill="both", expand=True)

        self.camposForm.pack(fill="both", expand=True, padx=90, pady=(20, 30))
        self.camposForm.columnconfigure(0, weight=1)
        self.tituloForm.grid(row=0, column=0, pady=(0, 12))

        self.gradeSuperior.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        self.gradeSuperior.columnconfigure(1, weight=1)
        self.gradeSuperior.columnconfigure(3, weight=1)

        self.labelTitulo.grid(row=0, column=0, sticky="w", padx=(0, 14), pady=6)
        self.campoTitulo.grid(row=0, column=1, sticky="ew", padx=(0, 40), pady=6, ipady=8)

        self.labelAno.grid(row=1, column=0, sticky="w", padx=(0, 14), pady=6)
        self.campoAnoPublicacao.grid(row=1, column=1, sticky="ew", padx=(0, 40), pady=6, ipady=8)

        self.labelTipo.grid(row=0, column=2, sticky="w", padx=(0, 14), pady=6)
        self.campoTipoProducao.grid(row=0, column=3, sticky="ew", pady=6, ipady=8)

        self.labelAutores.grid(row=1, column=2, sticky="w", padx=(0, 14), pady=6)
        self.campoAutores.grid(row=1, column=3, sticky="ew", pady=6, ipady=8)

        self.labelCodigo.grid(row=2, column=0, sticky="w", padx=(0, 14), pady=6)
        self.campoCodigo.grid(row=2, column=1, sticky="ew", padx=(0, 40), pady=6, ipady=8)
        self.labelProjeto.grid(row=2, column=2, sticky="w", padx=(0, 14), pady=6)
        self.campoProjeto.grid(row=2, column=3, sticky="ew", pady=6, ipady=8)
        self.labelMeio.grid(row=3, column=0, sticky="w", padx=(0, 14), pady=6)
        self.campoMeio.grid(row=3, column=1, columnspan=3, sticky="ew", pady=6, ipady=8)

        self.camposForm.rowconfigure(2, weight=1)
        self.containerAutores.grid(row=2, column=0, sticky="nsew", pady=(8, 0))
        self.listboxAutores.pack(fill="both", expand=True)

        self.frameBotoesAutores.pack(fill="x")
        self.frameBotoesAutores.columnconfigure(0, weight=1)
        self.frameBotoesAutores.columnconfigure(1, weight=1)

        self.btnAdicionarAutor.grid(row=0, column=0, sticky="ew", ipady=6)
        self.btnExcluirAutor.grid(row=0, column=1, sticky="ew", ipady=6)
        tk.Button(self.camposForm, text="Cadastrar", font=("Montserrat", 13, "bold"),
                  bg=camp3, fg="black", command=self.cadastrar).grid(
                      row=3, column=0, sticky="ew", pady=(8, 0), ipady=6)