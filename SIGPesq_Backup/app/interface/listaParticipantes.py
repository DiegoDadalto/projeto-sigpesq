import tkinter as tk
from tkinter import ttk, messagebox
from app.interface.utilidadesTela import (
    configurarEstiloCombobox, carregarOpcoes, ativarBusca,
    chaveSelecionada, formatarData, aplicarMascaraData
)
from app.banco.actions import participacao, participante, projeto
from datetime import datetime

# JANELA DA APLICAÇÃO
class TelaListaParticipantes(tk.Frame):
    def __init__(self, parent, controller=None):
        super().__init__(parent)

        self.detalhesVinculos = {}
        self.controller = controller

        self.configure(bg="LavenderBlush2")

        self.criarElementos()
        self.exibirElementos()

        self.recarregarProjetos()
        # toda vez que a tela aparecer, atualiza os projetos e a lista
        self.bind("<Map>", lambda e: (self.recarregarProjetos(), self.carregarLista()))

    def criarElementos(self):
        self.fundo = tk.Frame(self, bg="Lavender")

        self.camposForm = tk.Frame(
            self.fundo,
            padx=30,
            pady=20,
            bg=self.fundo.cget("bg")
        )

        # TÍTULO PRINCIPAL
        self.tituloForm = tk.Label(
            self.camposForm,
            text="Lista de Participantes",
            font=("Montserrat", 24, "bold"),
            bg=self.fundo.cget("bg"),
            fg="black"
        )

        # SELEÇÃO DO PROJETO
        self.gradeSuperior = tk.Frame(self.camposForm, bg=self.fundo.cget("bg"))

        configurarEstiloCombobox(self.gradeSuperior)

        self.labelProjeto = tk.Label(
            self.gradeSuperior,
            text="Projeto:",
            font=("Montserrat", 15),
            bg=self.fundo.cget("bg"),
            fg="black",
            anchor="w"
        )
        self.campoProjeto = ttk.Combobox(self.gradeSuperior, width=40, style="Categoria.TCombobox")
        ativarBusca(self.campoProjeto)
        self.campoProjeto.bind("<<ComboboxSelected>>", lambda e: self.carregarLista())
        self.campoProjeto.bind("<Return>", lambda e: self.carregarLista())

        self.btnAtualizar = tk.Button(
            self.gradeSuperior,
            text="Atualizar",
            font=("Montserrat", 13, "bold"),
            bg="LavenderBlush2",
            fg="black",
            bd=1,
            relief="solid",
            command=self.carregarLista
        )

        # TABELA (com barra de rolagem)
        estilo = ttk.Style()
        estilo.configure(
            "Participantes.Treeview",
            font=("Montserrat", 13),
            rowheight=32,
            background="LavenderBlush",
            fieldbackground="LavenderBlush",
            foreground="black"
        )
        estilo.configure("Participantes.Treeview.Heading", font=("Montserrat", 13, "bold"))
        estilo.map("Participantes.Treeview", background=[("selected", "lightsteelblue3")],
                   foreground=[("selected", "black")])

        self.containerTabela = tk.Frame(self.camposForm, bg=self.fundo.cget("bg"))

        self.tabela = ttk.Treeview(
            self.containerTabela,
            columns=("nome", "funcao", "entrada", "saida"),
            show="headings",
            style="Participantes.Treeview"
        )
        self.tabela.heading("nome", text="Nome")
        self.tabela.heading("funcao", text="Função")
        self.tabela.heading("entrada", text="Entrada")
        self.tabela.heading("saida", text="Saída")
        self.tabela.column("nome", width=420, anchor="w")
        self.tabela.column("funcao", width=180, anchor="w")
        self.tabela.column("entrada", width=140, anchor="center")
        self.tabela.column("saida", width=140, anchor="center")

        self.barraRolagem = ttk.Scrollbar(
            self.containerTabela, orient="vertical", command=self.tabela.yview
        )
        self.tabela.configure(yscrollcommand=self.barraRolagem.set)

        self.labelTotal = tk.Label(
            self.camposForm,
            text="Escolha um projeto para ver os participantes.",
            font=("Montserrat", 12),
            bg=self.fundo.cget("bg"),
            fg="black",
            anchor="w"
        )
        self.btnEditarVinculo = tk.Button(
            self.camposForm,
            text="Editar vínculo",
            font=("Montserrat", 13, "bold"),
            bg="LavenderBlush2",
            fg="black",
            bd=1,
            relief="solid",
            command=self.editarVinculo
        )

    # ==================== LÓGICA ====================
    def recarregarProjetos(self):
        try:
            projetos = projeto.consultar()
        except Exception as erro:
            messagebox.showerror(
                "Erro no banco de dados",
                str(erro),
                parent=self.winfo_toplevel()
            )
            return

        carregarOpcoes(
            self.campoProjeto,
            {f"{p[0]} - {p[1]}": p[0] for p in projetos}
        )

    def carregarLista(self):
        self.tabela.delete(*self.tabela.get_children())
        self.detalhesVinculos = {}

        codigo = chaveSelecionada(self.campoProjeto)

        if codigo is None:
            self.labelTotal.config(
                text="Escolha um projeto para ver os participantes."
            )
            return

        try:
            linhas = participacao.consultarProjeto(codigo)
            todosParticipantes = participante.consultar()

            # Relaciona cada nome aos seus CPFs
            cpfsPorNome = {}

            for cpf, nome, email, categoria in todosParticipantes:
                chave = nome.strip().casefold()
                cpfsPorNome.setdefault(chave, []).append(cpf)

        except Exception as erro:
            messagebox.showerror(
                "Erro no banco de dados",
                str(erro),
                parent=self.winfo_toplevel()
            )
            return

        funcoes = {
            "B": "Bolsista",
            "L": "Colaborador",
            "C": "Coordenador"
        }

        for indice, (nome, funcao, entrada, saida) in enumerate(linhas):

            cpfs = cpfsPorNome.get(nome.strip().casefold(), [])

            # Só identifica automaticamente quando o nome é único
            cpf = cpfs[0] if len(cpfs) == 1 else None

            identificador = f"vinculo_{indice}"

            self.detalhesVinculos[identificador] = {
                "cpf": cpf,
                "nome": nome,
                "funcao": funcao,
                "entrada": entrada,
                "saida": saida
            }

            self.tabela.insert(
                "",
                tk.END,
                iid=identificador,
                values=(
                    nome,
                    funcoes.get(funcao, funcao),
                    formatarData(entrada),
                    formatarData(saida) if saida else "—"
                )
            )

        self.labelTotal.config(
            text=f"{len(linhas)} participante(s) neste projeto."
        )

    def editarVinculo(self):
        selecionado = self.tabela.selection()

        if not selecionado:
            messagebox.showwarning(
                "Atenção",
                "Selecione um participante para editar seu vínculo.",
                parent=self.winfo_toplevel()
            )
            return

        codigo = chaveSelecionada(self.campoProjeto)
        identificador = selecionado[0]

        dados = self.detalhesVinculos.get(identificador)

        if dados is None:
            return

        cpf = dados["cpf"]

        if cpf is None:
            messagebox.showwarning(
                "Atenção",
                "Não foi possível identificar o CPF deste participante. "
                "Há mais de um participante com esse nome. "
                "A edição não pode ser feita com segurança.",
                parent=self.winfo_toplevel()
            )
            return

        # JANELA DE EDIÇÃO
        janela = tk.Toplevel(self)
        janela.title("Editar vínculo")
        janela.geometry("600x400")
        janela.transient(self.winfo_toplevel())
        janela.grab_set()
        janela.configure(bg="Lavender")

        tk.Label(
            janela,
            text="Editar vínculo com o projeto",
            font=("Montserrat", 20, "bold"),
            bg="Lavender"
        ).pack(pady=(20, 15))

        formulario = tk.Frame(
            janela,
            bg="Lavender",
            padx=30
        )
        formulario.pack(fill="both", expand=True)

        configurarEstiloCombobox(formulario)

        # FUNÇÃO
        tk.Label(
            formulario,
            text="Função:",
            font=("Montserrat", 13),
            bg="Lavender"
        ).grid(row=0, column=0, sticky="w", pady=10)

        campoFuncao = ttk.Combobox(
            formulario,
            values=["Bolsista", "Colaborador"],
            state="readonly",
            font=("Montserrat", 12)
        )

        campoFuncao.grid(row=0, column=1, sticky="ew", pady=10)

        funcoes = {
            "B": "Bolsista",
            "L": "Colaborador",
            "C": "Coordenador"
        }

        campoFuncao.set(funcoes.get(dados["funcao"], ""))

        if dados["funcao"] == "C":
            campoFuncao.configure(
                values=["Coordenador"],
                state="disabled"
            )

        # DATA DE ENTRADA
        tk.Label(
            formulario,
            text="Data de entrada:",
            font=("Montserrat", 13),
            bg="Lavender"
        ).grid(row=1, column=0, sticky="w", pady=10)

        campoEntrada = tk.Entry(
            formulario,
            font=("Montserrat", 12),
            bg="LavenderBlush"
        )
        campoEntrada.grid(row=1, column=1, sticky="ew", pady=10)
        campoEntrada.insert(0, formatarData(dados["entrada"]))
        aplicarMascaraData(campoEntrada)

        # DATA DE SAÍDA
        tk.Label(
            formulario,
            text="Data de saída:",
            font=("Montserrat", 13),
            bg="Lavender"
        ).grid(row=2, column=0, sticky="w", pady=10)

        campoSaida = tk.Entry(
            formulario,
            font=("Montserrat", 12),
            bg="LavenderBlush"
        )
        campoSaida.grid(row=2, column=1, sticky="ew", pady=10)

        if dados["saida"]:
            campoSaida.insert(0, formatarData(dados["saida"]))

        aplicarMascaraData(campoSaida)

        formulario.columnconfigure(1, weight=1)

        # SALVAR ALTERAÇÕES
        def salvarEdicao():
            funcao = campoFuncao.get()
            entradaTexto = campoEntrada.get().strip()
            saidaTexto = campoSaida.get().strip()

            if not funcao:
                messagebox.showwarning(
                    "Atenção",
                    "Selecione uma função.",
                    parent=janela
                )
                return

            try:
                if not entradaTexto:
                    raise ValueError("A data de entrada é obrigatória.")

                entrada = datetime.strptime(
                    entradaTexto, "%d/%m/%Y"
                ).date()

                saida = (
                    datetime.strptime(saidaTexto, "%d/%m/%Y").date()
                    if saidaTexto else None
                )

                if saida is not None and saida < entrada:
                    raise ValueError(
                        "A data de saída não pode ser anterior à entrada."
                    )

                # O CRUD atual não permite apagar uma data de saída existente.
                if dados["saida"] is not None and saida is None:
                    raise ValueError(
                        "O CRUD atual não permite remover uma data de saída "
                        "já cadastrada. Informe uma nova data ou mantenha a atual."
                    )

            except ValueError as erro:
                messagebox.showwarning(
                    "Atenção",
                    str(erro),
                    parent=janela
                )
                return

            try:
                participacao.atualizar(
                    codigo,
                    cpf,
                    funcao=funcao,
                    dataEntrada=entrada,
                    dataSaida=saida
                )

            except Exception as erro:
                messagebox.showerror(
                    "Erro ao atualizar",
                    str(erro),
                    parent=janela
                )
                return

            messagebox.showinfo(
                "Sucesso",
                "Vínculo atualizado com sucesso!",
                parent=janela
            )

            janela.destroy()
            self.carregarLista()

        # BOTÕES
        frameBotoes = tk.Frame(janela, bg="Lavender")
        frameBotoes.pack(fill="x", padx=30, pady=15)

        tk.Button(
            frameBotoes,
            text="Salvar alterações",
            command=salvarEdicao,
            font=("Montserrat", 13, "bold"),
            bg="LavenderBlush2",
            relief="solid"
        ).pack(side="left", expand=True, fill="x", padx=5, ipady=6)

        tk.Button(
            frameBotoes,
            text="Cancelar",
            command=janela.destroy,
            font=("Montserrat", 13, "bold"),
            bg="LavenderBlush2",
            relief="solid"
        ).pack(side="left", expand=True, fill="x", padx=5, ipady=6)

    # ==================== EXIBIÇÃO ====================
    def exibirElementos(self):
        self.fundo.pack(fill="both", expand=True)

        self.camposForm.pack(fill="both", expand=True, padx=90, pady=(20, 30))
        self.camposForm.columnconfigure(0, weight=1)
        self.camposForm.rowconfigure(2, weight=1)

        self.tituloForm.grid(row=0, column=0, pady=(0, 20))

        self.gradeSuperior.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        self.gradeSuperior.columnconfigure(1, weight=1)
        self.labelProjeto.grid(row=0, column=0, sticky="w", padx=(0, 14))
        self.campoProjeto.grid(row=0, column=1, sticky="ew", padx=(0, 20), ipady=8)
        self.btnAtualizar.grid(row=0, column=2, ipady=6, ipadx=10)

        self.containerTabela.grid(row=2, column=0, sticky="nsew")

        self.barraRolagem.pack(side="right", fill="y")
        self.tabela.pack(side="left", fill="both", expand=True)

        self.btnEditarVinculo.grid(
            row=3,
            column=0,
            pady=(12, 0),
            ipadx=10,
            ipady=6
        )

        self.labelTotal.grid(
            row=4,
            column=0,
            sticky="ew",
            pady=(8, 0)
        )
