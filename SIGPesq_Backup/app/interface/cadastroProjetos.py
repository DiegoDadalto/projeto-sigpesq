import tkinter as tk
import re
from tkinter import ttk, messagebox
from datetime import date
from calendar import monthrange

from app.banco.actions import projeto, participante
from app.interface.utilidadesTela import (
    configurarEstiloCombobox, criarPlaceholder, lerCampo, limparCampo,
    aplicarMascaraData, lerData, carregarOpcoes, chaveSelecionada
)


class TelaCadastroProjetos(tk.Frame):
    def __init__(self, parent, controller=None):
        super().__init__(parent, bg="Lavender")
        self.controller = controller
        self.criarElementos()
        self.exibirElementos()
        self.recarregarDocentes()
        self.recarregarParticipantes()
        self.bind("<Map>", lambda e: self.recarregarDocentes())
        self.bind("<Map>", lambda e: self.recarregarParticipantes(), add="+")
        self.janelaPrincipal = self.winfo_toplevel()
        self.idClique = self.janelaPrincipal.bind("<Button-1>", self.cliqueFora, add="+")
        self.bind("<Destroy>", self.encerrarSugestoes, add="+")

    def criarRotulo(self, texto):
        return tk.Label(self.grade, text=texto, font=("Montserrat", 15),
                        bg="Lavender", fg="black", justify="left")

    def criarCampo(self, placeholder):
        campo = tk.Entry(self.grade, width=26, bg="LavenderBlush",
                         font=("Montserrat", 15), bd=2)
        criarPlaceholder(campo, placeholder)
        return campo

    def criarElementos(self):
        self.camposForm = tk.Frame(self, bg="Lavender", padx=30, pady=20)
        self.tituloForm = tk.Label(self.camposForm, text="Cadastro de Projeto",
                                   font=("Montserrat", 24, "bold"), bg="Lavender")
        self.grade = tk.Frame(self.camposForm, bg="Lavender")
        configurarEstiloCombobox(self.grade)

        def validarCodigo(valor):
            if valor == "":
                return True
            if not valor.isascii() or not valor.isdecimal():
                return False
            if len(valor) > 10:
                return False
            return int(valor) <= 2147483647

        self.campoCodigo = tk.Entry(
            self.grade, width=26, bg="LavenderBlush",
            font=("Montserrat", 15), bd=2, validate="key",
            validatecommand=(self.register(validarCodigo), "%P")
        )
        self.campoTitulo = self.criarCampo("Inserir manualmente")
        self.campoDescricao = tk.Text(self.grade, width=26, height=5,
                                      bg="LavenderBlush", font=("Montserrat", 15),
                                      bd=2, wrap="word")
        self.campoDataInicio = self.criarCampo("DD/MM/AAAA")
        self.campoDataTermino = self.criarCampo("DD/MM/AAAA")
        aplicarMascaraData(self.campoDataInicio)
        aplicarMascaraData(self.campoDataTermino)

        self.campoSituacao = tk.Entry(
            self.grade,
            width=26,
            font=("Montserrat", 15),
            readonlybackground="LavenderBlush",
            fg="black",
            bd=2
        )

        self.campoSituacao.insert(0, "Em andamento")
        self.campoSituacao.configure(state="readonly")
        # Combobox editavel com um menu flutuante, sem captura do teclado.
        self.buscaCoordenador = tk.StringVar(master=self)
        self.campoCoordenador = ttk.Combobox(
            self.grade, width=26, textvariable=self.buscaCoordenador,
            style="Categoria.TCombobox", state="normal"
        )
        self.popupCoordenadores = None
        self.listaCoordenadores = None
        self.suspenderBusca = False
        self.campoCoordenador.bind("<FocusIn>", self.abrirSugestoesCoordenadores)
        self.campoCoordenador.bind("<Button-1>", self.clicarCampoCoordenador)
        self.campoCoordenador.bind("<KeyRelease>", self.filtrarCoordenadores)
        self.campoCoordenador.bind("<FocusOut>", self.verificarFoco)
        self.campoCoordenador.bind("<Escape>", self.cancelarSugestoes)
        self.campoCoordenador.bind("<Down>", self.navegarSugestoes)
        self.campoCoordenador.bind("<Up>", self.navegarSugestoes)
        self.campoCoordenador.bind("<Alt-Down>", self.navegarSugestoes)
        self.campoCoordenador.bind("<Return>", self.confirmarSugestao)

        # Segundo participante obrigatorio, distinto do coordenador.
        self.campoParticipante = ttk.Combobox(
            self.grade, width=26, state="readonly",
            style="Categoria.TCombobox",
            postcommand=self.recarregarParticipantes
        )
        self.campoFuncao = ttk.Combobox(
            self.grade, width=26, state="readonly",
            style="Categoria.TCombobox",
            values=("Bolsista", "Colaborador")
        )

        self.frameBotoes = tk.Frame(self.camposForm, bg="Lavender")
        self.btnCadastrar = self.criarBotao("Cadastrar", self.cadastrar)
        self.btnLimpar = self.criarBotao("Limpar", self.limparFormulario)

    def criarBotao(self, texto, comando):
        return tk.Button(self.frameBotoes, text=texto, command=comando,
                         font=("Montserrat", 13, "bold"), bg="LavenderBlush2",
                         fg="black", bd=1, relief="solid")

    def exibirElementos(self):
        self.camposForm.pack(fill="both", expand=True, padx=90, pady=(20, 30))
        self.camposForm.columnconfigure(0, weight=1)
        self.tituloForm.grid(row=0, column=0, pady=(0, 20))
        self.grade.grid(row=1, column=0, sticky="ew")
        self.grade.columnconfigure(1, weight=1)
        self.grade.columnconfigure(3, weight=1)

        campos = [
            ("Código:", self.campoCodigo, 0, 0),
            ("Título:", self.campoTitulo, 1, 0),
            ("Descrição:", self.campoDescricao, 2, 0),
            ("Data de\nInício:", self.campoDataInicio, 0, 2),
            ("Data de\nTérmino:", self.campoDataTermino, 1, 2),
            ("Situação:", self.campoSituacao, 2, 2),
            ("Coordenador:", self.campoCoordenador, 3, 2),
            ("Participante:", self.campoParticipante, 4, 2),
            ("Função:", self.campoFuncao, 5, 2),
        ]
        for texto, campo, linha, coluna in campos:
            self.criarRotulo(texto).grid(row=linha, column=coluna,
                                        sticky="nw" if campo is self.campoDescricao else "w",
                                        padx=(0, 14), pady=10)
            campo.grid(row=linha, column=coluna + 1, sticky="ew",
                       padx=(0, 40) if coluna == 0 else 0,
                       pady=10, ipady=0 if campo is self.campoDescricao else 8,
                       rowspan=2 if campo is self.campoDescricao else 1)

        self.frameBotoes.grid(row=2, column=0, sticky="ew", pady=(30, 0))
        for coluna, botao in enumerate((self.btnCadastrar, self.btnLimpar)):
            self.frameBotoes.columnconfigure(coluna, weight=1)
            botao.grid(row=0, column=coluna, sticky="ew", ipady=6,
                       padx=(0, 6) if coluna == 0 else (6, 0))

    def recarregarDocentes(self):
        participantes = participante.consultar()

        docentes = [
            p for p in participantes
            if p[3] == "D"
        ]

        self.opcoesDocentes = {
            f"{p[1]} - CPF {p[0]}": p[0]
            for p in docentes
        }

        self.campoCoordenador._mapa = self.opcoesDocentes
        self.campoCoordenador["values"] = list(self.opcoesDocentes.keys())

    def recarregarParticipantes(self):
        participantes = participante.consultar()

        participantes = [
            p for p in participantes
            if p[3] in ("D", "E", "T")
        ]

        self.opcoesParticipantes = {
            f"{p[1]} - CPF {p[0]}": p[0]
            for p in participantes
        }

        self.campoParticipante["values"] = list(
            self.opcoesParticipantes.keys()
        )

    def abrirSugestoesCoordenadores(self, event=None):
        if not self.suspenderBusca:
            self.recarregarDocentes()
            self.mostrarSugestoes()

    def clicarCampoCoordenador(self, event):
        elemento = self.campoCoordenador.identify(event.x, event.y)
        if "arrow" in elemento.lower():
            if self.popupCoordenadores is not None:
                self.ocultarSugestoes()
            else:
                self.suspenderBusca = True
                self.campoCoordenador.focus_set()
                self.after_idle(self.abrirPelaSeta)
            return "break"  # Nao abre o menu nativo que captura o foco.
        self.after_idle(self.abrirSugestoesCoordenadores)

    def abrirPelaSeta(self):
        self.suspenderBusca = False
        self.recarregarDocentes()
        self.mostrarSugestoes(todos=True)

    def filtrarCoordenadores(self, event):
        if event.keysym not in ("Up", "Down", "Left", "Right", "Return", "Escape", "Tab", "Shift_L", "Shift_R"):
            self.mostrarSugestoes()

    def mostrarSugestoes(self, todos=False):
        if self.suspenderBusca or self.focus_get() is not self.campoCoordenador:
            return
        texto = self.campoCoordenador.get().strip().casefold()
        opcoes = getattr(self.campoCoordenador, "_mapa", {})
        resultados = [opcao for opcao in opcoes if todos or texto in opcao.casefold()]
        if not resultados:
            self.ocultarSugestoes()
            return

        if self.popupCoordenadores is None:
            popup = tk.Toplevel(self)
            popup.withdraw()
            popup.overrideredirect(True)
            popup.transient(self.winfo_toplevel())
            popup.configure(bg="gray", padx=1, pady=1)
            self.popupCoordenadores = popup
            self.listaCoordenadores = tk.Listbox(
                popup, font=("Montserrat", 15), bg="white", fg="black",
                selectbackground="#0078D7", selectforeground="white",
                exportselection=False, takefocus=False, bd=0, highlightthickness=0,
                activestyle="none"
            )
            barra = ttk.Scrollbar(popup, orient="vertical", command=self.listaCoordenadores.yview)
            self.listaCoordenadores.configure(yscrollcommand=barra.set)
            barra.pack(side="right", fill="y")
            self.listaCoordenadores.pack(side="left", fill="both", expand=True)
            self.listaCoordenadores.bind("<Button-1>", self.selecionarCoordenador)
            self.listaCoordenadores.bind("<Motion>", self.destacarSugestao)

        lista = self.listaCoordenadores
        lista.delete(0, tk.END)
        for opcao in resultados:
            lista.insert(tk.END, opcao)
        lista.configure(height=min(6, len(resultados)))
        lista.selection_set(0)
        lista.activate(0)
        popup = self.popupCoordenadores
        popup.update_idletasks()
        largura = self.campoCoordenador.winfo_width()
        altura = popup.winfo_reqheight()
        x = self.campoCoordenador.winfo_rootx()
        y = self.campoCoordenador.winfo_rooty() + self.campoCoordenador.winfo_height()
        if y + altura > self.winfo_screenheight():
            y = self.campoCoordenador.winfo_rooty() - altura
        popup.geometry(f"{largura}x{altura}+{x}+{y}")
        popup.deiconify()
        popup.lift()

    def destacarSugestao(self, event):
        lista = self.listaCoordenadores
        if lista is not None:
            indice = lista.nearest(event.y)
            lista.selection_clear(0, tk.END)
            lista.selection_set(indice)
            lista.activate(indice)

    def selecionarCoordenador(self, event):
        lista = self.listaCoordenadores
        if lista is not None:
            indice = lista.nearest(event.y)
            caixa = lista.bbox(indice)
            if caixa and caixa[1] <= event.y < caixa[1] + caixa[3]:
                self.aplicarCoordenador(lista.get(indice))
        return "break"

    def aplicarCoordenador(self, opcao):
        self.campoCoordenador.set(opcao)
        self.campoCoordenador.icursor(tk.END)
        self.ocultarSugestoes()
        self.recarregarParticipantes()

    def navegarSugestoes(self, event):
        if self.popupCoordenadores is None:
            self.mostrarSugestoes(todos=True)
        else:
            lista = self.listaCoordenadores
            atual = lista.curselection()
            indice = atual[0] if atual else 0
            passo = -1 if event.keysym == "Up" else 1
            indice = max(0, min(lista.size() - 1, indice + passo))
            lista.selection_clear(0, tk.END)
            lista.selection_set(indice)
            lista.activate(indice)
            lista.see(indice)
        return "break"

    def confirmarSugestao(self, event):
        lista = self.listaCoordenadores
        if lista is not None and lista.curselection():
            self.aplicarCoordenador(lista.get(lista.curselection()[0]))
        return "break"

    def ocultarSugestoes(self, event=None):
        popup = self.popupCoordenadores
        self.popupCoordenadores = None
        self.listaCoordenadores = None
        if popup is not None:
            popup.destroy()

    def cancelarSugestoes(self, event=None):
        self.ocultarSugestoes()
        return "break"

    def verificarFoco(self, event=None):
        self.after_idle(self.fecharSemFoco)

    def fecharSemFoco(self):
        foco = self.focus_get()
        if foco is not self.campoCoordenador:
            if self.popupCoordenadores is None or foco is None or foco.winfo_toplevel() is not self.popupCoordenadores:
                self.ocultarSugestoes()

    def cliqueFora(self, event):
        if event.widget is self.campoCoordenador:
            return
        if self.popupCoordenadores is not None and event.widget.winfo_toplevel() is self.popupCoordenadores:
            return
        self.ocultarSugestoes()

    def encerrarSugestoes(self, event):
        if event.widget is self:
            self.ocultarSugestoes()
            self.janelaPrincipal.unbind("<Button-1>", self.idClique)

    def limparFormulario(self):
        self.ocultarSugestoes()
        self.campoCodigo.delete(0, tk.END)
        for campo in (self.campoTitulo,
                      self.campoDataInicio, self.campoDataTermino):
            limparCampo(campo)
        self.campoDescricao.delete("1.0", tk.END)        
        self.campoCoordenador.set("")
        self.campoParticipante.set("")
        self.campoFuncao.set("")
        self.recarregarDocentes()
        self.recarregarParticipantes()


    def lerDataProjeto(self, campo, nomeCampo):

        texto = lerCampo(campo)

        # Verifica se o campo esta vazio
        if not texto:
            raise ValueError(
                f"A {nomeCampo.lower()} é obrigatória."
            )

        # Verifica o formato da data
        if not re.fullmatch(r"[0-9]{2}/[0-9]{2}/[0-9]{4}", texto):
            raise ValueError(
                f"{nomeCampo}: informe a data completa "
                "no formato DD/MM/AAAA."
            )

        dia, mes, ano = map(int, texto.split("/"))

        # Valida o ano
        if not 1000 <= ano <= 9999:
            raise ValueError(
                f"{nomeCampo}: o ano deve estar entre 1000 e 9999."
            )

        # Valida o mes
        if not 1 <= mes <= 12:
            raise ValueError(
                f"{nomeCampo}: o mês deve estar entre 01 e 12."
            )

        # Valida o dia
        if dia < 1:
            raise ValueError(
                f"{nomeCampo}: o dia deve ser maior que zero."
            )

        meses = [
            "Janeiro", "Fevereiro", "Março", "Abril",
            "Maio", "Junho", "Julho", "Agosto",
            "Setembro", "Outubro", "Novembro", "Dezembro"
        ]

        # Verifica a quantidade de dias do mes
        maximo = monthrange(ano, mes)[1]

        if dia > maximo:
            raise ValueError(
                f"{nomeCampo}: {meses[mes - 1]} possui "
                f"apenas {maximo} dias em {ano}."
            )

        return date(ano, mes, dia)

    def cadastrar(self):
        janela = self.winfo_toplevel()

        try:
            codigo = lerCampo(self.campoCodigo)

            if not codigo.isascii() or not codigo.isdecimal():
                raise ValueError("Informe um código inteiro positivo.")

            codigo = int(codigo)

            titulo = lerCampo(self.campoTitulo)
            descricao = self.campoDescricao.get("1.0", "end-1c").strip()

            if not titulo:
                raise ValueError("Informe o título do projeto.")

            if not descricao:
                raise ValueError("Informe a descrição do projeto.")

            inicio = self.lerDataProjeto(
                self.campoDataInicio, "Data de início"
            )

            termino = self.lerDataProjeto(
                self.campoDataTermino, "Data de término"
            )

            if termino < inicio:
                raise ValueError(
                    "A data de término não pode ser anterior à data de início."
                )

            cpfCoordenador = self.opcoesDocentes.get(
                self.campoCoordenador.get().strip()
            )
            cpfAdicional = self.opcoesParticipantes.get(
                self.campoParticipante.get()
            )

            funcaoAdicional = self.campoFuncao.get()

            if not cpfCoordenador:
                raise ValueError("Selecione um coordenador.")

            if not cpfAdicional:
                raise ValueError("Selecione um participante.")

            if not funcaoAdicional:
                raise ValueError("Selecione a função do participante.")

            funcoes = {
                "Bolsista": "B",
                "Colaborador": "L"
            }

            funcaoAdicional = funcoes[funcaoAdicional]

            projeto.criar(
                codigo,
                titulo,
                descricao,
                inicio,
                termino,
                "E",
                cpfCoordenador,
                cpfAdicional,
                funcaoAdicional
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
                "Erro",
                str(erro),
                parent=janela
            )
            return

        messagebox.showinfo(
            "Sucesso",
            "Projeto cadastrado com sucesso!",
            parent=janela
        )

        self.limparFormulario()