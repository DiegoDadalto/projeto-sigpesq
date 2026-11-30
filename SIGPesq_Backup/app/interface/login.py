import re
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

from app.repositorio import ErroRegra
from app.validacoes import validar_cpf
from app.interface.utilidadesTela import criarPlaceholder, lerCampo, limparCampo
from app.banco.actions import participante
from mysql.connector import Error

PASTA_IMAGENS = Path(__file__).resolve().parent.parent / "imagens"



class TelaCadastroParticipantes(tk.Frame):
    def __init__(self, parent, controller=None):
        super().__init__(parent, bg="misty rose")
        self.controller = controller
        self.categorias = ("Docente", "Discente", "Técnico")
        self._cpf_job = None
        self.criarImagens()
        self.criarElementos()
        self.exibirElementos()

    def criarImagens(self):
        self.imagemFundo = tk.PhotoImage(file=PASTA_IMAGENS / "fundoTag.png")
        self.imagemUsuario = tk.PhotoImage(file=PASTA_IMAGENS / "user.png").zoom(2, 2)
        self.imagemEmail = tk.PhotoImage(file=PASTA_IMAGENS / "mail.png").zoom(2, 2)
        self.imagemCPF = tk.PhotoImage(file=PASTA_IMAGENS / "id-card.png").zoom(2, 2)
        self.imagemCategoria = tk.PhotoImage(file=PASTA_IMAGENS / "user-shield.png").zoom(2, 2)

    def criarElementos(self):
        # Mantém a composição visual da tela original.
        self.fundoTagline = tk.Canvas(self, width=600, height=720, highlightthickness=0)
        self.fundoTagline.create_image(0, 0, image=self.imagemFundo, anchor="nw")
        self.fundoTagline.create_text(300, 280, text="BEM-VINDE!",
                                      font=("Montserrat", 48, "bold"), fill="white")
        self.fundoTagline.create_line(100, 330, 500, 330, fill="white", width=2)
        self.fundoTagline.create_text(300, 370, text="Cadastre um participante",
                                      font=("Montserrat", 24), fill="white")
        self.fundoCampos = tk.Frame(self, width=680, height=720, bg="misty rose")
        self.camposForm = tk.Frame(self.fundoCampos, padx=10, pady=10, bg="misty rose")
        self.tituloForm = tk.Label(self.camposForm, text="Cadastro de Participante",
                                   bg="misty rose", font=("Montserrat", 28), pady=10)

        self.campoNome = self.criarCampo()
        criarPlaceholder(self.campoNome, "Nome")

        # Estilo específico para não sobrescrever o estilo das outras telas.
        estilo = ttk.Style(self)
        estilo.configure("CadastroParticipante.TCombobox", font=("Montserrat", 16),
                         foreground="black", background="white", fieldbackground="white", padding=5)
        estilo.map("CadastroParticipante.TCombobox", fieldbackground=[("readonly", "white")],
                   background=[("readonly", "white")])
        self.campoCategoria = ttk.Combobox(self.camposForm, width=29,
                                           values=self.categorias, state="readonly",
                                           font=("Montserrat", 16), style="CadastroParticipante.TCombobox")
        self.campoCategoria.set("Categoria")

        self.campoEmail = self.criarCampo()
        criarPlaceholder(self.campoEmail, "E-mail institucional")
        self.campoEmail.configure(validate="key", validatecommand=(
            self.register(self.validarDigitacaoEmail), "%P"))

        self.cpfVar = tk.StringVar(master=self)
        self.campoCPF = self.criarCampo(textvariable=self.cpfVar)
        criarPlaceholder(self.campoCPF, "CPF")
        self.cpfVar.trace_add("write", self.agendarMascaraCPF)

        self.iconeUsuario = self.criarIcone(self.imagemUsuario)
        self.iconeCategoria = self.criarIcone(self.imagemCategoria)
        self.iconeEmail = self.criarIcone(self.imagemEmail)
        self.iconeCPF = self.criarIcone(self.imagemCPF)
        self.botoes = tk.Frame(self.camposForm, bg="misty rose")
        self.botaoCadastrar = self.criarBotao("Cadastrar", self.cadastrar)
        self.botaoLimpar = self.criarBotao("Limpar", self.limpar)

    def criarCampo(self, **opcoes):
        return tk.Entry(self.camposForm, width=30, bg="white", fg="black",
                        font=("Montserrat", 16), bd=2, **opcoes)

    def criarIcone(self, imagem):
        return tk.Label(self.camposForm, image=imagem, bg="misty rose")

    def criarBotao(self, texto, comando):
        return tk.Button(self.botoes, text=texto, command=comando,
                         font=("Montserrat", 13, "bold"), bg="LavenderBlush2",
                         relief="solid", bd=1, cursor="hand2")

    def agendarMascaraCPF(self, *args):
        # Aguarda a edição terminar antes de consultar a posição do cursor.
        if self._cpf_job is None:
            self._cpf_job = self.after_idle(self.mascaraCPF)

    def mascaraCPF(self):
        self._cpf_job = None
        texto = self.cpfVar.get()
        if texto == "CPF" and self.campoCPF.cget("fg") == "gray":
            return

        posicao = self.campoCPF.index(tk.INSERT)
        numerosAntes = len(re.sub(r"[^0-9]", "", texto[:posicao]))
        cpf = re.sub(r"[^0-9]", "", texto)[:11]
        if len(cpf) > 9:
            cpf = f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"
        elif len(cpf) > 6:
            cpf = f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:]}"
        elif len(cpf) > 3:
            cpf = f"{cpf[:3]}.{cpf[3:]}"

        if texto != cpf:
            self.cpfVar.set(cpf)
            novaPosicao = contador = 0
            while novaPosicao < len(cpf) and contador < numerosAntes:
                if cpf[novaPosicao].isdigit():
                    contador += 1
                novaPosicao += 1
            self.campoCPF.icursor(novaPosicao)

    def validarDigitacaoEmail(self, valor):
        # O texto de orientação também precisa ser aceito pelo Entry.
        if valor == "E-mail institucional":
            return True
        return len(valor) <= 150 and bool(re.fullmatch(
            r"[a-zA-Z0-9._+-]*(@[a-zA-Z0-9.-]*)?", valor))

    def limpar(self):
        for campo in (self.campoNome, self.campoEmail, self.campoCPF):
            limparCampo(campo)
        self.campoCategoria.set("Categoria")

    def cadastrar(self):
        nome = lerCampo(self.campoNome)
        cpf = re.sub(r"[.\-]", "", lerCampo(self.campoCPF))
        email = lerCampo(self.campoEmail)
        categoria = self.campoCategoria.get()

        padraoEmail = (r"[a-zA-Z0-9_+-]+(\.[a-zA-Z0-9_+-]+)*@"
                       r"([a-zA-Z0-9]([a-zA-Z0-9-]*[a-zA-Z0-9])?\.)+"
                       r"[a-zA-Z]{2,}")
        try:
            if not all((nome, cpf, email)) or categoria not in self.categorias:
                raise ValueError("Preencha todos os campos e selecione uma categoria.")
            if len(nome) > 120 or len(email) > 150:
                raise ValueError("Limite de caracteres excedido.")
            if not re.fullmatch(r"[0-9]{11}", cpf):
                raise ValueError("O CPF deve conter 11 dígitos.")
            if not validar_cpf(cpf):
                raise ValueError("CPF inválido. Verifique os dígitos informados.")
            if not re.fullmatch(padraoEmail, email) or len(email.split("@")[0]) > 64:
                raise ValueError("Informe um e-mail válido. Exemplo: usuario@universidade.br")
            participante.criar(cpf, nome, email, categoria)

        except (ErroRegra, ValueError) as erro:
            messagebox.showerror("Erro", str(erro), parent=self)
            return

        except Error as erro:
            if erro.errno == 1062:
                if "PRIMARY" in str(erro):
                    mensagem = "Este CPF já está cadastrado."
                else:
                    mensagem = "Este e-mail já está cadastrado."
            else:
                mensagem = "Não foi possível cadastrar o participante."

            messagebox.showerror("Erro", mensagem, parent=self)
            return

        messagebox.showinfo("Sucesso", "Participante cadastrado com sucesso!", parent=self)
        self.limpar()

    def exibirElementos(self):
        self.fundoTagline.pack(side="left")
        self.fundoCampos.pack_propagate(False)
        self.fundoCampos.pack(side="right", fill="both", expand=True)
        self.camposForm.pack(expand=True, anchor="center")
        self.tituloForm.grid(row=0, column=0, columnspan=2, pady=(0, 15))
        for linha, (icone, campo) in enumerate((
            (self.iconeUsuario, self.campoNome),
            (self.iconeCategoria, self.campoCategoria),
            (self.iconeEmail, self.campoEmail),
            (self.iconeCPF, self.campoCPF),
        ), start=1):
            icone.grid(row=linha, column=0, sticky="w", padx=(0, 15), pady=10)
            campo.grid(row=linha, column=1, sticky="ew", pady=5, ipady=7)
        botoes = self.botoes
        botoes.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(20, 0))
        botoes.columnconfigure((0, 1), weight=1)
        self.botaoCadastrar.grid(row=0, column=0, sticky="ew", padx=(0, 5), ipady=6)
        self.botaoLimpar.grid(row=0, column=1, sticky="ew", padx=(5, 0), ipady=6)

# Mantém válido o import antigo de app.py, sem criar outra tela.
TelaLogin = TelaCadastroParticipantes
