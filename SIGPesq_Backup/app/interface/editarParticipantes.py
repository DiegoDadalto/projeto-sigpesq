import tkinter as tk
from tkinter import ttk, messagebox

from app.banco.actions import participante
from app.banco.conexao import conexaoMySQL
from app.interface.utilidadesTela import configurarEstiloCombobox
from app.validacoes import validar_dados_participante


class TelaEditarParticipantes(tk.Frame):
    def __init__(self, parent, controller=None):
        super().__init__(parent, bg="LavenderBlush2")

        self.controller = controller
        self.opcoesParticipantes = {}

        self.criarElementos()
        self.exibirElementos()
        self.recarregarParticipantes()

        # Atualiza a lista sempre que a tela voltar a ser exibida.
        self.bind("<Map>", self.atualizarTela)

    def criarElementos(self):
        configurarEstiloCombobox(self)
        self.fundo = tk.Frame(self, bg="Lavender")
        self.camposForm = tk.Frame(
            self.fundo,
            padx=30,
            pady=20,
            bg="Lavender"
        )

        self.tituloForm = tk.Label(
            self.camposForm,
            text="Editar Participante",
            font=("Montserrat", 24, "bold"),
            bg="Lavender",
            fg="black"
        )

        # Seleção do participante
        self.gradeSelecao = tk.Frame(self.camposForm, bg="Lavender")

        self.labelParticipante = tk.Label(
            self.gradeSelecao,
            text="Participante:",
            font=("Montserrat", 15),
            bg="Lavender",
            fg="black",
            anchor="w"
        )

        self.campoParticipante = ttk.Combobox(
            self.gradeSelecao,
            width=45,
            state="readonly",
            style="Categoria.TCombobox",
            font=("Montserrat", 15)
        )
        self.campoParticipante.bind(
            "<<ComboboxSelected>>",
            self.carregarDados
        )

        # Campos cadastrais
        self.gradeCampos = tk.Frame(self.camposForm, bg="Lavender")

        self.labelCPF = self.criarRotulo("CPF:")
        self.campoCPF = ttk.Entry(
            self.gradeCampos,
            font=("Montserrat", 15),
            state="readonly"
        )

        self.labelNome = self.criarRotulo("Nome:")
        self.campoNome = self.criarCampo()

        self.labelEmail = self.criarRotulo("E-mail institucional:")
        self.campoEmail = self.criarCampo()

        self.labelCategoria = self.criarRotulo("Categoria:")
        self.campoCategoria = ttk.Combobox(
            self.gradeCampos,
            values=("Docente", "Discente", "Técnico"),
            state="readonly",
            style="Categoria.TCombobox",
            font=("Montserrat", 15)
        )

        # Botões
        self.frameBotoes = tk.Frame(self.camposForm, bg="Lavender")

        self.btnSalvar = tk.Button(
            self.frameBotoes,
            text="Salvar alterações",
            font=("Montserrat", 13, "bold"),
            bg="LavenderBlush2",
            fg="black",
            bd=1,
            relief="solid",
            command=self.salvar
        )

        self.btnLimpar = tk.Button(
            self.frameBotoes,
            text="Limpar",
            font=("Montserrat", 13, "bold"),
            bg="LavenderBlush2",
            fg="black",
            bd=1,
            relief="solid",
            command=self.limparFormulario
        )

        self.labelOrientacao = tk.Label(
            self.camposForm,
            text="Selecione um participante para carregar seus dados cadastrais.",
            font=("Montserrat", 11),
            bg="Lavender",
            fg="black",
            anchor="w"
        )

    def criarRotulo(self, texto):
        return tk.Label(
            self.gradeCampos,
            text=texto,
            font=("Montserrat", 15),
            bg="Lavender",
            fg="black",
            anchor="w"
        )

    def criarCampo(self):
        return tk.Entry(
            self.gradeCampos,
            bg="LavenderBlush",
            fg="black",
            font=("Montserrat", 15),
            bd=2
        )

    # ==================== LÓGICA ====================
    def atualizarTela(self, event=None):
        self.recarregarParticipantes()

    def recarregarParticipantes(self, cpfSelecionado=None):
        try:
            registros = participante.consultar()
        except Exception as erro:
            messagebox.showerror(
                "Erro no banco de dados",
                str(erro),
                parent=self.winfo_toplevel()
            )
            return

        self.opcoesParticipantes = {}

        for cpf, nome, email, categoria in sorted(
            registros,
            key=lambda registro: str(registro[1]).casefold()
        ):
            opcao = f"{nome} — CPF {cpf}"
            self.opcoesParticipantes[opcao] = str(cpf)

        self.campoParticipante["values"] = tuple(self.opcoesParticipantes)

        if cpfSelecionado is not None:
            for opcao, cpf in self.opcoesParticipantes.items():
                if cpf == str(cpfSelecionado):
                    self.campoParticipante.set(opcao)
                    self.carregarDados()
                    return

        if not cpfSelecionado:
            self.campoParticipante.set("")
            self.limparCampos()

    def carregarDados(self, event=None):
        opcao = self.campoParticipante.get()
        cpf = self.opcoesParticipantes.get(opcao)

        if cpf is None:
            self.limparCampos()
            return

        try:
            dados = participante.consultarCPF(cpf)
        except Exception as erro:
            messagebox.showerror(
                "Erro no banco de dados",
                str(erro),
                parent=self.winfo_toplevel()
            )
            return

        if dados is None:
            messagebox.showwarning(
                "Participante não encontrado",
                "Não foi possível localizar esse participante.",
                parent=self.winfo_toplevel()
            )
            self.limparCampos()
            return

        cpf, nome, email, categoria = dados

        categorias = {
            "D": "Docente",
            "E": "Discente",
            "T": "Técnico"
        }
        categoriaExibida = categorias.get(
            str(categoria).strip().upper(),
            str(categoria)
        )

        self.definirValor(self.campoCPF, cpf, somenteLeitura=True)
        self.definirValor(self.campoNome, nome)
        self.definirValor(self.campoEmail, email)
        self.campoCategoria.set(categoriaExibida)

        self.labelOrientacao.config(
            text="Altere os campos desejados e clique em Salvar alterações."
        )

    def definirValor(self, campo, valor, somenteLeitura=False):
        if somenteLeitura:
            campo.configure(state="normal")

        campo.delete(0, tk.END)
        campo.insert(0, "" if valor is None else str(valor))

        if somenteLeitura:
            campo.configure(state="readonly")

    def limparCampos(self):
        self.definirValor(self.campoCPF, "", somenteLeitura=True)
        self.campoNome.delete(0, tk.END)
        self.campoEmail.delete(0, tk.END)
        self.campoCategoria.set("")
        self.labelOrientacao.config(
            text="Selecione um participante para carregar seus dados cadastrais."
        )

    def limparFormulario(self):
        self.campoParticipante.set("")
        self.limparCampos()

    def salvar(self):
        opcao = self.campoParticipante.get()
        cpf = self.opcoesParticipantes.get(opcao)

        if cpf is None:
            messagebox.showwarning(
                "Atenção",
                "Selecione um participante antes de salvar.",
                parent=self.winfo_toplevel()
            )
            return

        nome = self.campoNome.get().strip()
        email = self.campoEmail.get().strip()
        categoria = self.campoCategoria.get().strip()

        if not nome:
            messagebox.showwarning(
                "Atenção", "Informe o nome do participante.",
                parent=self.winfo_toplevel()
            )
            self.campoNome.focus_set()
            return

        if len(nome) > 120:
            messagebox.showwarning(
                "Atenção", "O nome pode ter no máximo 120 caracteres.",
                parent=self.winfo_toplevel()
            )
            self.campoNome.focus_set()
            return

        if not email:
            messagebox.showwarning(
                "Atenção", "Informe o e-mail institucional.",
                parent=self.winfo_toplevel()
            )
            self.campoEmail.focus_set()
            return

        if len(email) > 150:
            messagebox.showwarning(
                "Atenção", "O e-mail pode ter no máximo 150 caracteres.",
                parent=self.winfo_toplevel()
            )
            self.campoEmail.focus_set()
            return

        categoriasCodigo = {
            "Docente": "D",
            "Discente": "E",
            "Técnico": "T"
        }
        categoriaCodigo = categoriasCodigo.get(categoria)

        if categoriaCodigo is None:
            messagebox.showwarning(
                "Atenção", "Selecione uma categoria válida.",
                parent=self.winfo_toplevel()
            )
            self.campoCategoria.focus_set()
            return

        try:
            cpf, nome, email, categoria = validar_dados_participante(
                cpf, nome, email, categoria
            )
        except ValueError as erro:
            messagebox.showwarning(
                "Atenção",
                str(erro),
                parent=self.winfo_toplevel()
            )
            return

        conexao = None
        cursor = None

        try:
            conexao = conexaoMySQL()
            cursor = conexao.cursor()

            # Somente docentes podem coordenar projetos.
            if categoriaCodigo != "D":
                cursor.execute(
                    """
                    SELECT COUNT(*)
                    FROM Projeto
                    WHERE cpfCoordenador = %s
                    """,
                    (cpf,)
                )

                quantidadeCoordenacoes = cursor.fetchone()[0]

                if quantidadeCoordenacoes > 0:
                    raise ValueError(
                        "Não é possível alterar a categoria deste participante, "
                        "pois somente docentes podem coordenar projetos."
                    )

            # O CPF identifica o participante e não é alterado.
            cursor.execute(
                """
                UPDATE Participante
                SET nome = %s,
                    emailInstitucional = %s,
                    categoria = %s
                WHERE cpf = %s
                """,
                (nome, email, categoriaCodigo, cpf)
            )

            conexao.commit()

        except ValueError as erro:
            if conexao is not None:
                conexao.rollback()
            messagebox.showwarning(
                "Operação não permitida",
                str(erro),
                parent=self.winfo_toplevel()
            )
            return

        except Exception as erro:
            if conexao is not None:
                conexao.rollback()
            messagebox.showerror(
                "Erro ao atualizar participante",
                str(erro),
                parent=self.winfo_toplevel()
            )
            return

        finally:
            if cursor is not None:
                cursor.close()
            if conexao is not None:
                conexao.close()

        self.recarregarParticipantes(cpf)
        messagebox.showinfo(
            "Sucesso",
            "Os dados do participante foram atualizados.",
            parent=self.winfo_toplevel()
        )

    # ==================== EXIBIÇÃO ====================
    def exibirElementos(self):
        self.fundo.pack(fill="both", expand=True)
        self.camposForm.pack(fill="both", expand=True, padx=90, pady=(20, 30))

        self.camposForm.columnconfigure(0, weight=1)

        self.tituloForm.grid(row=0, column=0, pady=(0, 20))

        self.gradeSelecao.grid(row=1, column=0, sticky="ew", pady=(0, 24))
        self.gradeSelecao.columnconfigure(1, weight=1)
        self.labelParticipante.grid(row=0, column=0, sticky="w", padx=(0, 14))
        self.campoParticipante.grid(row=0, column=1, sticky="ew", ipady=8)

        self.gradeCampos.grid(row=2, column=0, sticky="ew")
        self.gradeCampos.columnconfigure(1, weight=1)

        self.labelCPF.grid(row=0, column=0, sticky="w", padx=(0, 14), pady=8)
        self.campoCPF.grid(row=0, column=1, sticky="ew", pady=8, ipady=6)

        self.labelNome.grid(row=1, column=0, sticky="w", padx=(0, 14), pady=8)
        self.campoNome.grid(row=1, column=1, sticky="ew", pady=8, ipady=6)

        self.labelEmail.grid(row=2, column=0, sticky="w", padx=(0, 14), pady=8)
        self.campoEmail.grid(row=2, column=1, sticky="ew", pady=8, ipady=6)

        self.labelCategoria.grid(row=3, column=0, sticky="w", padx=(0, 14), pady=8)
        self.campoCategoria.grid(row=3, column=1, sticky="ew", pady=8, ipady=6)

        self.frameBotoes.grid(row=3, column=0, sticky="ew", pady=(22, 0))
        self.frameBotoes.columnconfigure(0, weight=1)
        self.frameBotoes.columnconfigure(1, weight=1)
        self.btnSalvar.grid(row=0, column=0, sticky="ew", padx=(0, 6), ipady=6)
        self.btnLimpar.grid(row=0, column=1, sticky="ew", padx=(6, 0), ipady=6)

        self.labelOrientacao.grid(row=4, column=0, sticky="ew", pady=(12, 0))
