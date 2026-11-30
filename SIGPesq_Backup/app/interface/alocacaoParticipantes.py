import tkinter as tk
from tkinter import ttk, messagebox
from app.banco.actions import projeto, participante, participacao
from app.interface.utilidadesTela import (
    configurarEstiloCombobox, criarPlaceholder, lerCampo, limparCampo,
    aplicarMascaraData, lerData, carregarOpcoes, ativarBusca, chaveSelecionada
)
FUNCOES = ["Bolsista", "Colaborador"]

# JANELA DA APLICAÇÃO
class TelaAlocacaoParticipantes(tk.Frame):
    PLACEHOLDER_DATA = "DD/MM/AAAA"

    def __init__(self, parent, controller=None, aoAlocar=None):
        super().__init__(parent)

        self.controller = controller
        self.aoAlocar = aoAlocar
        self.configure(bg="LavenderBlush2")

        self.criarElementos()
        self.exibirElementos()

        self.recarregarOpcoes()
        # toda vez que a tela aparecer, recarrega projetos/participantes do banco
        self.bind("<Map>", lambda e: self.recarregarOpcoes())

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
            text="Alocação de Participante",
            font=("Montserrat", 24, "bold"),
            bg=self.fundo.cget("bg"),
            fg="black"
        )

        self.grade = tk.Frame(self.camposForm, bg=self.fundo.cget("bg"))

        configurarEstiloCombobox(self.grade)

        # PROJETO
        self.labelProjeto = self.criarRotulo("Projeto:")
        self.campoProjeto = ttk.Combobox(self.grade, width=26, style="Categoria.TCombobox")
        ativarBusca(self.campoProjeto)

        # PARTICIPANTE
        self.labelParticipante = self.criarRotulo("Participante:")
        self.campoParticipante = ttk.Combobox(self.grade, width=26, style="Categoria.TCombobox")
        ativarBusca(self.campoParticipante)

        # FUNÇÃO
        self.labelFuncao = self.criarRotulo("Função:")
        self.campoFuncao = ttk.Combobox(
            self.grade,
            width=26,
            values=FUNCOES,
            state="readonly",
            style="Categoria.TCombobox"
        )

        # DATA DE INÍCIO
        self.labelDataInicio = self.criarRotulo("Data de\nInício:")
        self.campoDataInicio = self.criarCampo(width=28)
        criarPlaceholder(self.campoDataInicio, self.PLACEHOLDER_DATA)
        aplicarMascaraData(self.campoDataInicio)

        # DATA DE TÉRMINO (opcional)
        self.labelDataTermino = self.criarRotulo("Data de\nTérmino:")
        self.campoDataTermino = self.criarCampo(width=28)
        criarPlaceholder(self.campoDataTermino, "DD/MM/AAAA (opcional)")
        aplicarMascaraData(self.campoDataTermino)

        # BOTÕES
        self.frameBotoes = tk.Frame(self.camposForm, bg=self.fundo.cget("bg"))

        self.btnAlocar = tk.Button(
            self.frameBotoes,
            text="Alocar",
            font=("Montserrat", 13, "bold"),
            bg="LavenderBlush2",
            fg="black",
            bd=1,
            relief="solid",
            command=self.alocar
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

    def criarRotulo(self, texto):
        return tk.Label(
            self.grade,
            text=texto,
            font=("Montserrat", 15),
            bg=self.fundo.cget("bg"),
            fg="black",
            anchor="w",
            justify="left"
        )

    def criarCampo(self, width=30):
        return tk.Entry(
            self.grade,
            width=width,
            bg="LavenderBlush",
            fg="black",
            font=("Montserrat", 15),
            bd=2
        )

    # ==================== LÓGICA ====================
    def recarregarOpcoes(self):
        try:
            projetos = projeto.consultar()
            participantes = participante.consultar()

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

        carregarOpcoes(
            self.campoParticipante,
            {
                f"{p[1]} ({p[3]}) - CPF {p[0]}": p[0]
                for p in participantes
            }
        )

    def alocar(self):
        janela = self.winfo_toplevel()

        codigoProjeto = chaveSelecionada(self.campoProjeto)
        if codigoProjeto is None:
            messagebox.showwarning("Atenção", "Escolha um projeto da lista.", parent=janela)
            return

        cpf = chaveSelecionada(self.campoParticipante)
        if cpf is None:
            messagebox.showwarning(
                "Atenção",
                "Escolha um participante da lista.\n"
                "Ele precisa estar cadastrado no sistema (RN06).",
                parent=janela
            )
            return

        funcao = self.campoFuncao.get()
        if not funcao:
            messagebox.showwarning("Atenção", "Escolha a função do participante no projeto (RN09).", parent=janela)
            return

        try:
            dataEntrada = lerData(self.campoDataInicio, "Data de início")
            dataSaida = lerData(self.campoDataTermino, "Data de término")
        except ValueError as erro:
            messagebox.showwarning("Atenção", str(erro), parent=janela)
            return

        if dataEntrada is None:
            messagebox.showwarning("Atenção", "Informe a data de início.", parent=janela)
            return

        try:
            participacao.vincular(
                codigoProjeto,
                cpf,
                funcao,
                dataEntrada,
                dataSaida
            )

        except ValueError as erro:
            messagebox.showwarning(
                "Atenção",
                str(erro),
                parent=janela
            )
            return

        except Exception as erro:
            messagebox.showerror(
                "Erro no banco de dados",
                str(erro),
                parent=janela
            )
            return

        messagebox.showinfo("Sucesso", "Participante alocado ao projeto!", parent=janela)

        # mantém o projeto escolhido (facilita alocar várias pessoas seguidas)
        self.campoParticipante.set("")
        self.campoFuncao.set("")
        limparCampo(self.campoDataInicio)
        limparCampo(self.campoDataTermino)

        if self.aoAlocar:
            self.aoAlocar()

    def limparFormulario(self):
        self.campoProjeto.set("")
        self.campoParticipante.set("")
        self.campoFuncao.set("")
        limparCampo(self.campoDataInicio)
        limparCampo(self.campoDataTermino)

    # ==================== EXIBIÇÃO ====================
    def exibirElementos(self):
        self.fundo.pack(fill="both", expand=True)

        self.camposForm.pack(fill="both", expand=True, padx=90, pady=(20, 30))
        self.camposForm.columnconfigure(0, weight=1)
        self.tituloForm.grid(row=0, column=0, pady=(0, 20))

        self.grade.grid(row=1, column=0, sticky="ew")
        self.grade.columnconfigure(1, weight=1)
        self.grade.columnconfigure(3, weight=1)

        self.labelProjeto.grid(row=0, column=0, sticky="w", padx=(0, 14), pady=10)
        self.campoProjeto.grid(row=0, column=1, sticky="ew", padx=(0, 40), pady=10, ipady=8)

        self.labelParticipante.grid(row=1, column=0, sticky="w", padx=(0, 14), pady=10)
        self.campoParticipante.grid(row=1, column=1, sticky="ew", padx=(0, 40), pady=10, ipady=8)

        self.labelFuncao.grid(row=2, column=0, sticky="w", padx=(0, 14), pady=10)
        self.campoFuncao.grid(row=2, column=1, sticky="ew", padx=(0, 40), pady=10, ipady=8)

        self.labelDataInicio.grid(row=0, column=2, sticky="w", padx=(0, 14), pady=10)
        self.campoDataInicio.grid(row=0, column=3, sticky="ew", pady=10, ipady=8)

        self.labelDataTermino.grid(row=1, column=2, sticky="w", padx=(0, 14), pady=10)
        self.campoDataTermino.grid(row=1, column=3, sticky="ew", pady=10, ipady=8)

        self.frameBotoes.grid(row=2, column=0, sticky="ew", pady=(30, 0))
        self.frameBotoes.columnconfigure(0, weight=1)
        self.frameBotoes.columnconfigure(1, weight=1)

        self.btnAlocar.grid(row=0, column=0, sticky="ew", ipady=6, padx=(0, 6))
        self.btnLimpar.grid(row=0, column=1, sticky="ew", ipady=6, padx=(6, 0))
