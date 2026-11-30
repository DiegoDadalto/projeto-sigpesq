import tkinter as tk
from tkinter import ttk, messagebox
from app.interface.utilidadesTela import (
    criarPlaceholder, lerCampo, limparCampo, aplicarMascaraData, lerData, lerValor
)
from app.banco.actions import financiamento, projeto

# JANELA DA APLICAÇÃO
class TelaFinanciamentos(tk.Frame):
    def __init__(self, parent, controller=None):
        super().__init__(parent)

        self.controller = controller
        self.variaveis = {}     # codigoProjeto -> BooleanVar (checkbox marcado ou não)

        self.configure(bg="LavenderBlush2")

        self.criarElementos()
        self.exibirElementos()

        self.recarregarProjetos()
        # toda vez que a tela aparecer, recarrega a lista de projetos
        self.bind("<Map>", lambda e: self.recarregarProjetos())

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
            text="Financiamentos",
            font=("Montserrat", 24, "bold"),
            bg=self.fundo.cget("bg"),
            fg="black"
        )

        self.grade = tk.Frame(self.camposForm, bg=self.fundo.cget("bg"))

        # AGÊNCIA FINANCIADORA
        self.labelAgencia = self.criarRotulo("Agência\nFinanciadora:")
        self.campoAgencia = self.criarCampo(width=28)
        criarPlaceholder(self.campoAgencia, "Inserir manualmente")

        # TIPO DE FOMENTO
        self.labelTipo = self.criarRotulo("Tipo de\nFomento:")
        self.campoTipo = self.criarCampo(width=28)
        criarPlaceholder(self.campoTipo, "Inserir manualmente")

        # VALOR TOTAL
        self.labelValor = self.criarRotulo("Valor total\n(R$):")
        self.campoValor = self.criarCampo(width=28)
        criarPlaceholder(self.campoValor, "Ex.: 15000,00")

        # PERÍODO DE VIGÊNCIA
        self.labelVigencia = self.criarRotulo("Período de\nVigência:")
        self.frameVigencia = tk.Frame(self.grade, bg=self.fundo.cget("bg"))
        self.campoInicio = tk.Entry(
            self.frameVigencia, width=12, bg="LavenderBlush", fg="black",
            font=("Montserrat", 15), bd=2
        )
        criarPlaceholder(self.campoInicio, "DD/MM/AAAA")
        aplicarMascaraData(self.campoInicio)
        self.labelAte = tk.Label(
            self.frameVigencia, text="até", font=("Montserrat", 15),
            bg=self.fundo.cget("bg"), fg="black"
        )
        self.campoFim = tk.Entry(
            self.frameVigencia, width=12, bg="LavenderBlush", fg="black",
            font=("Montserrat", 15), bd=2
        )
        criarPlaceholder(self.campoFim, "DD/MM/AAAA")
        aplicarMascaraData(self.campoFim)

        # PROJETOS A SEREM FINANCIADOS (checkboxes com rolagem)
        self.labelProjetos = tk.Label(
            self.camposForm,
            text="Projetos a serem financiados:",
            font=("Montserrat", 15),
            bg=self.fundo.cget("bg"),
            fg="black",
            anchor="w"
        )

        self.containerProjetos = tk.Frame(
            self.camposForm, bg="LavenderBlush", bd=1, relief="solid"
        )
        self.canvasProjetos = tk.Canvas(
            self.containerProjetos, bg="LavenderBlush", highlightthickness=0, height=170
        )
        self.barraRolagem = ttk.Scrollbar(
            self.containerProjetos, orient="vertical", command=self.canvasProjetos.yview
        )
        self.frameProjetos = tk.Frame(self.canvasProjetos, bg="LavenderBlush")

        janela = self.canvasProjetos.create_window((0, 0), window=self.frameProjetos, anchor="nw")
        self.canvasProjetos.bind(
            "<Configure>", lambda e: self.canvasProjetos.itemconfig(janela, width=e.width)
        )
        self.frameProjetos.bind(
            "<Configure>",
            lambda e: self.canvasProjetos.configure(scrollregion=self.canvasProjetos.bbox("all"))
        )
        self.canvasProjetos.configure(yscrollcommand=self.barraRolagem.set)

        # BOTÕES
        self.frameBotoes = tk.Frame(self.camposForm, bg=self.fundo.cget("bg"))

        self.btnSalvar = tk.Button(
            self.frameBotoes,
            text="Salvar financiamento",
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

        marcados = {
            cod for cod, var in self.variaveis.items()
            if var.get()
        }

        for widget in self.frameProjetos.winfo_children():
            widget.destroy()

        self.variaveis = {}

        for registro in projetos:
            codigo = registro[0]
            titulo = registro[1]

            var = tk.BooleanVar(value=codigo in marcados)
            self.variaveis[codigo] = var

            tk.Checkbutton(
                self.frameProjetos,
                text=f"{codigo} - {titulo}",
                variable=var,
                font=("Montserrat", 13),
                bg="LavenderBlush",
                activebackground="LavenderBlush",
                selectcolor="white",
                anchor="w"
            ).pack(fill="x", padx=8, pady=2)

    def salvar(self):
        janela = self.winfo_toplevel()

        agencia = lerCampo(self.campoAgencia)
        tipo = lerCampo(self.campoTipo)

        if not agencia:
            messagebox.showwarning(
                "Atenção",
                "Informe a agência financiadora.",
                parent=janela
            )
            return

        if len(agencia) > 100:
            messagebox.showwarning(
                "Atenção",
                "O nome da agência pode ter no máximo 100 caracteres.",
                parent=janela
            )
            return

        if not tipo:
            messagebox.showwarning(
                "Atenção",
                "Informe o tipo de fomento.",
                parent=janela
            )
            return

        if len(tipo) > 50:
            messagebox.showwarning(
                "Atenção",
                "O tipo de fomento pode ter no máximo 50 caracteres.",
                parent=janela
            )
            return

        try:
            valor = lerValor(lerCampo(self.campoValor))
            inicio = lerData(self.campoInicio, "Data de início da vigência")
            fim = lerData(self.campoFim, "Data de fim da vigência")

        except ValueError as erro:
            messagebox.showwarning(
                "Atenção",
                str(erro),
                parent=janela
            )
            return

        if inicio is None or fim is None:
            messagebox.showwarning(
                "Atenção",
                "Informe o período de vigência (início e fim).",
                parent=janela
            )
            return

        codigos = [
            cod for cod, var in self.variaveis.items()
            if var.get()
        ]

        if not codigos:
            messagebox.showwarning(
                "Atenção",
                "Marque ao menos um projeto para receber este financiamento.",
                parent=janela
            )
            return

        try:
            idFinanciamento = financiamento.criar(
                agencia,
                tipo,
                valor,
                inicio,
                fim,
                codigos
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

        messagebox.showinfo(
            "Sucesso",
            f"Financiamento nº {idFinanciamento} cadastrado e associado a {len(codigos)} projeto(s).",
            parent=janela
        )

        self.limparFormulario()

    def limparFormulario(self):
        for campo in (self.campoAgencia, self.campoTipo, self.campoValor,
                      self.campoInicio, self.campoFim):
            limparCampo(campo)
        for var in self.variaveis.values():
            var.set(False)

    # ==================== EXIBIÇÃO ====================
    def exibirElementos(self):
        self.fundo.pack(fill="both", expand=True)

        self.camposForm.pack(fill="both", expand=True, padx=90, pady=(20, 30))
        self.camposForm.columnconfigure(0, weight=1)
        self.camposForm.rowconfigure(3, weight=1)

        self.tituloForm.grid(row=0, column=0, pady=(0, 12))

        self.grade.grid(row=1, column=0, sticky="ew")
        self.grade.columnconfigure(1, weight=1)
        self.grade.columnconfigure(3, weight=1)

        self.labelAgencia.grid(row=0, column=0, sticky="w", padx=(0, 14), pady=6)
        self.campoAgencia.grid(row=0, column=1, sticky="ew", padx=(0, 40), pady=6, ipady=8)

        self.labelTipo.grid(row=1, column=0, sticky="w", padx=(0, 14), pady=6)
        self.campoTipo.grid(row=1, column=1, sticky="ew", padx=(0, 40), pady=6, ipady=8)

        self.labelValor.grid(row=0, column=2, sticky="w", padx=(0, 14), pady=6)
        self.campoValor.grid(row=0, column=3, sticky="ew", pady=6, ipady=8)

        self.labelVigencia.grid(row=1, column=2, sticky="w", padx=(0, 14), pady=6)
        self.frameVigencia.grid(row=1, column=3, sticky="ew", pady=6)
        self.campoInicio.pack(side="left", ipady=8)
        self.labelAte.pack(side="left", padx=10)
        self.campoFim.pack(side="left", ipady=8)

        self.labelProjetos.grid(row=2, column=0, sticky="w", pady=(14, 4))

        self.containerProjetos.grid(row=3, column=0, sticky="nsew")
        self.canvasProjetos.pack(side="left", fill="both", expand=True)
        self.barraRolagem.pack(side="right", fill="y")

        self.frameBotoes.grid(row=4, column=0, sticky="ew", pady=(14, 0))
        self.frameBotoes.columnconfigure(0, weight=1)
        self.frameBotoes.columnconfigure(1, weight=1)
        self.btnSalvar.grid(row=0, column=0, sticky="ew", ipady=6, padx=(0, 6))
        self.btnLimpar.grid(row=0, column=1, sticky="ew", ipady=6, padx=(6, 0))
