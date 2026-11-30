import tkinter as tk
from tkinter import ttk, messagebox

from app.banco.actions import (
    projeto,
    participante,
    participacao,
    projetoFinanciamento
)
from app.interface.utilidadesTela import (
    configurarEstiloCombobox, carregarOpcoes, chaveSelecionada,
    aplicarMascaraData
)
from datetime import datetime


class TelaConsultaProjetos(tk.Frame):
    def __init__(self, parent, controller=None):
        super().__init__(parent, bg="Lavender")
        self.controller = controller
        self.criarElementos()
        self.exibirElementos()
        self.recarregarDocentes()
        self.bind("<Map>", self.atualizarTela)
        self.janelaPrincipal = self.winfo_toplevel()
        self.idClique = self.janelaPrincipal.bind("<Button-1>", self.cliqueFora, add="+")
        self.bind("<Destroy>", self.encerrarSugestoes, add="+")
        self.detalhesProjetos = {}

    def criarElementos(self):
        self.camposForm = tk.Frame(self, bg="Lavender", padx=30, pady=20)
        self.gradeBotoes = tk.Frame(self.camposForm, bg="Lavender")
        self.tituloForm = tk.Label(
            self.camposForm, text="Consulta de Projetos por Docente",
            font=("Montserrat", 24, "bold"), bg="Lavender", fg="black"
        )
        self.grade = tk.Frame(self.camposForm, bg="Lavender")
        configurarEstiloCombobox(self.grade)
        self.labelDocente = tk.Label(
            self.grade, text="Docente:", font=("Montserrat", 15),
            bg="Lavender", fg="black"
        )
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

        self.btnConsultar = tk.Button(
            self.gradeBotoes, text="Consultar", command=self.consultar,
            font=("Montserrat", 13, "bold"), bg="LavenderBlush2",
            fg="black", bd=1, relief="solid"
        )
        self.btnLimpar = tk.Button(
            self.gradeBotoes, text="Limpar", command=self.limpar,
            font=("Montserrat", 13, "bold"), bg="LavenderBlush2",
            fg="black", bd=1, relief="solid"
        )
        self.btnLerMais = tk.Button(
            self.gradeBotoes,
            text="Ler mais",
            command=self.lerMais,
            font=("Montserrat", 13, "bold"),
            bg="LavenderBlush2",
            fg="black",
            bd=1,
            relief="solid"
        )
        self.btnEditar = tk.Button(
            self.gradeBotoes,
            text="Editar",
            command=self.editarProjeto,
            font=("Montserrat", 13, "bold"),
            bg="LavenderBlush2",
            fg="black",
            bd=1,
            relief="solid"
        )

        self.btnExcluir = tk.Button(
            self.gradeBotoes,
            text="Excluir",
            command=self.excluirProjeto,
            font=("Montserrat", 13, "bold"),
            bg="LavenderBlush2",
            fg="black",
            bd=1,
            relief="solid"
        )

        estilo = ttk.Style()
        estilo.configure("ConsultaProjetos.Treeview", font=("Montserrat", 13),
                         rowheight=32, background="LavenderBlush",
                         fieldbackground="LavenderBlush", foreground="black")
        estilo.configure("ConsultaProjetos.Treeview.Heading",
                         font=("Montserrat", 13, "bold"))
        estilo.map("ConsultaProjetos.Treeview",
                   background=[("selected", "lightsteelblue3")],
                   foreground=[("selected", "black")])
        self.containerTabela = tk.Frame(self.camposForm, bg="Lavender")
        self.tabela = ttk.Treeview(
            self.containerTabela,
            columns=("codigo", "titulo", "descricao", "bolsistas", "agencia"),
            show="headings",
            style="ConsultaProjetos.Treeview"
        )

        self.tabela.heading("codigo", text="Código")
        self.tabela.heading("titulo", text="Título")
        self.tabela.heading("descricao", text="Descrição")
        self.tabela.heading("bolsistas", text="Bolsistas")
        self.tabela.heading("agencia", text="Agência")

        self.tabela.column("codigo", width=90, minwidth=80, anchor="center")
        self.tabela.column("titulo", width=200, minwidth=150, anchor="w")
        self.tabela.column("descricao", width=300, minwidth=200, anchor="w")
        self.tabela.column("bolsistas", width=250, minwidth=180, anchor="w")
        self.tabela.column("agencia", width=200, minwidth=150, anchor="w")

        self.barraRolagem = ttk.Scrollbar(
            self.containerTabela, orient="vertical", command=self.tabela.yview
        )
        self.tabela.configure(yscrollcommand=self.barraRolagem.set)
        self.labelTotal = tk.Label(
            self.camposForm, text="Selecione um docente para consultar seus projetos.",
            font=("Montserrat", 12), bg="Lavender", fg="black", anchor="w"
        )

    
    def exibirElementos(self):
        self.camposForm.pack(fill="both", expand=True, padx=90, pady=(20, 30))

        self.camposForm.columnconfigure(0, weight=1)
        self.camposForm.rowconfigure(2, weight=1)

        self.tituloForm.grid(row=0, column=0, pady=(0, 20))

        self.grade.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        self.grade.columnconfigure(1, weight=1)

        # Campo de seleção do coordenador
        self.labelDocente.grid(row=0, column=0, padx=(0, 14), sticky="w")
        self.campoCoordenador.grid(row=0, column=1, sticky="ew", padx=(0, 12), ipady=8)

        # Listagem de projetos
        self.containerTabela.grid(row=2, column=0, sticky="nsew")
        self.barraRolagem.pack(side="right", fill="y")
        self.tabela.pack(side="top", fill="both", expand=True)

        # Botões abaixo da listagem
        self.gradeBotoes.grid(row=3, column=0, sticky="ew", pady=(12, 0))

        self.btnConsultar.grid(row=0, column=0, padx=5, ipadx=10, ipady=6)
        self.btnLimpar.grid(row=0, column=1, padx=5, ipadx=10, ipady=6)
        self.btnLerMais.grid(row=0, column=2, padx=5, ipadx=10, ipady=6)
        self.btnEditar.grid(row=0, column=3, padx=5, ipadx=10, ipady=6)
        self.btnExcluir.grid(row=0, column=4, padx=5, ipadx=10, ipady=6)

        # Contador de projetos
        self.labelTotal.grid(row=4, column=0, sticky="ew", pady=(8, 0))


    def limparTabela(self):
        self.tabela.delete(*self.tabela.get_children())

    def lerMais(self):
        selecionado = self.tabela.selection()

        if not selecionado:
            messagebox.showwarning(
                "Atenção",
                "Selecione um projeto para visualizar seus detalhes.",
                parent=self.winfo_toplevel()
            )
            return

        valores = self.tabela.item(selecionado[0], "values")
        codigo = str(valores[0])

        detalhes = self.detalhesProjetos.get(codigo)

        if detalhes is None:
            messagebox.showerror(
                "Erro",
                "Não foi possível localizar os detalhes do projeto.",
                parent=self.winfo_toplevel()
            )
            return

        dadosProjeto = detalhes["projeto"]
        participantes = detalhes["participantes"]
        financiamentos = detalhes["financiamentos"]

        janela = tk.Toplevel(self)
        janela.title("Detalhes do projeto")
        janela.geometry("750x650")
        janela.transient(self.winfo_toplevel())

        container = tk.Frame(janela)
        container.pack(fill="both", expand=True, padx=20, pady=20)

        barra = ttk.Scrollbar(container, orient="vertical")

        texto = tk.Text(
            container,
            wrap="word",
            font=("Montserrat", 11),
            padx=15,
            pady=15,
            yscrollcommand=barra.set
        )

        barra.config(command=texto.yview)
        barra.pack(side="right", fill="y")
        texto.pack(side="left", fill="both", expand=True)

        # PROJETO
        situacoes = {
            "E": "Em andamento",
            "C": "Concluído",
            "A": "Arquivado",
            "X": "Cancelado"
        }

        situacao = situacoes.get(
            str(dadosProjeto[5]).strip().upper(),
            dadosProjeto[5]
        )

        texto.insert("end", "INFORMAÇÕES DO PROJETO\n\n")
        texto.insert("end", f"Código: {dadosProjeto[0]}\n")
        texto.insert("end", f"Título: {dadosProjeto[1]}\n")
        texto.insert("end", f"Descrição: {dadosProjeto[2]}\n")
        texto.insert("end", f"Data de início: {dadosProjeto[3]}\n")
        texto.insert("end", f"Data de término: {dadosProjeto[4]}\n")
        texto.insert("end", f"Situação: {situacao}\n")
        texto.insert("end", f"CPF do coordenador: {dadosProjeto[6]}\n")

        # PARTICIPANTES
        texto.insert("end", "\nPARTICIPANTES\n\n")

        funcoes = {
            "C": "Coordenador",
            "B": "Bolsista",
            "L": "Colaborador"
        }

        todosParticipantes = participante.consultar()

        mapaCPFs = {
            nome: cpf
            for cpf, nome, email, categoria in todosParticipantes
        }

        if participantes:
            for nome, funcao, entrada, saida in participantes:
                cpf = mapaCPFs.get(nome, "Não encontrado")

                texto.insert("end", f"Nome: {nome}\n")
                texto.insert("end", f"CPF: {cpf}\n")
                texto.insert("end", f"Função: {funcoes.get(funcao, funcao)}\n")
                texto.insert("end", f"Data de entrada: {entrada}\n")
                texto.insert("end", f"Data de saída: {saida or 'Não informada'}\n")
                texto.insert("end", "-" * 45 + "\n")
        else:
            texto.insert("end", "Nenhum participante vinculado.\n")

        # FINANCIAMENTOS
        texto.insert("end", "\nFINANCIAMENTOS\n\n")

        if financiamentos:
            for financiamento in financiamentos:
                texto.insert("end", f"Identificador: {financiamento[0]}\n")
                texto.insert("end", f"Agência financiadora: {financiamento[1]}\n")
                texto.insert("end", f"Tipo de fomento: {financiamento[2]}\n")
                texto.insert("end", f"Valor total: {financiamento[3]}\n")
                texto.insert("end", f"Início da vigência: {financiamento[4]}\n")
                texto.insert("end", f"Fim da vigência: {financiamento[5]}\n")
                texto.insert("end", "-" * 45 + "\n")
        else:
            texto.insert("end", "Nenhum financiamento vinculado.\n")

        texto.config(state="disabled")

    def editarProjeto(self):
        selecionado = self.tabela.selection()

        if not selecionado:
            messagebox.showwarning(
                "Atenção",
                "Selecione um projeto para editar.",
                parent=self.winfo_toplevel()
            )
            return

        valores = self.tabela.item(selecionado[0], "values")
        codigo = valores[0]

        try:
            dados = projeto.consultarCodigo(codigo)

            if not dados:
                messagebox.showerror(
                    "Erro",
                    "Projeto não encontrado.",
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

        # JANELA DE EDIÇÃO
        janela = tk.Toplevel(self)
        janela.title("Editar projeto")
        janela.geometry("650x550")
        janela.transient(self.winfo_toplevel())
        janela.grab_set()
        janela.configure(bg="Lavender")

        titulo = tk.Label(
            janela,
            text="Editar projeto",
            font=("Montserrat", 20, "bold"),
            bg="Lavender"
        )
        titulo.pack(pady=(20, 15))

        formulario = tk.Frame(janela, bg="Lavender", padx=30)
        formulario.pack(fill="both", expand=True)

        # TÍTULO
        tk.Label(
            formulario,
            text="Título:",
            font=("Montserrat", 13),
            bg="Lavender"
        ).grid(row=0, column=0, sticky="w", pady=10)

        campoTitulo = tk.Entry(
            formulario,
            font=("Montserrat", 13),
            bg="LavenderBlush",
            width=40
        )
        campoTitulo.grid(row=0, column=1, sticky="ew", pady=10)
        campoTitulo.insert(0, dados[1])

        # DESCRIÇÃO
        tk.Label(
            formulario,
            text="Descrição:",
            font=("Montserrat", 13),
            bg="Lavender"
        ).grid(row=1, column=0, sticky="nw", pady=10)

        campoDescricao = tk.Text(
            formulario,
            font=("Montserrat", 12),
            bg="LavenderBlush",
            width=40,
            height=7,
            wrap="word"
        )
        campoDescricao.grid(row=1, column=1, sticky="ew", pady=10)
        campoDescricao.insert("1.0", dados[2] or "")

        # DATA DE INÍCIO
        tk.Label(
            formulario,
            text="Data de início:",
            font=("Montserrat", 13),
            bg="Lavender"
        ).grid(row=2, column=0, sticky="w", pady=10)

        campoDataInicio = tk.Entry(
            formulario,
            font=("Montserrat", 13),
            bg="LavenderBlush"
        )
        campoDataInicio.grid(row=2, column=1, sticky="ew", pady=10)

        if dados[3]:
            campoDataInicio.insert(0, dados[3].strftime("%d/%m/%Y"))
        aplicarMascaraData(campoDataInicio)

        # DATA DE TÉRMINO
        tk.Label(
            formulario,
            text="Data de término:",
            font=("Montserrat", 13),
            bg="Lavender"
        ).grid(row=3, column=0, sticky="w", pady=10)

        campoDataTermino = tk.Entry(
            formulario,
            font=("Montserrat", 13),
            bg="LavenderBlush"
        )
        campoDataTermino.grid(row=3, column=1, sticky="ew", pady=10)

        if dados[4]:
            campoDataTermino.insert(0, dados[4].strftime("%d/%m/%Y"))
        aplicarMascaraData(campoDataTermino)

        formulario.columnconfigure(1, weight=1)

        # SALVAR ALTERAÇÕES
        def salvarEdicao():
            tituloNovo = campoTitulo.get().strip()
            descricaoNova = campoDescricao.get("1.0", "end-1c").strip()

            if not tituloNovo:
                messagebox.showwarning(
                    "Atenção",
                    "O título é obrigatório.",
                    parent=janela
                )
                return

            if not descricaoNova:
                messagebox.showwarning(
                    "Atenção",
                    "A descrição é obrigatória.",
                    parent=janela
                )
                return

            try:
                inicio = datetime.strptime(
                    campoDataInicio.get().strip(),
                    "%d/%m/%Y"
                ).date()

                termino = datetime.strptime(
                    campoDataTermino.get().strip(),
                    "%d/%m/%Y"
                ).date()

                if termino < inicio:
                    raise ValueError(
                        "A data de término não pode ser anterior à data de início."
                    )

                projeto.atualizar(
                    codigo,
                    titulo=tituloNovo,
                    descricao=descricaoNova,
                    dataInicio=inicio,
                    dataTermino=termino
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
                "Projeto atualizado com sucesso!",
                parent=janela
            )

            janela.destroy()
            self.consultar()

        # BOTÕES
        frameBotoes = tk.Frame(janela, bg="Lavender")
        frameBotoes.pack(fill="x", padx=30, pady=20)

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

    def excluirProjeto(self):
        selecionado = self.tabela.selection()

        if not selecionado:
            messagebox.showwarning(
                "Atenção",
                "Selecione um projeto para excluir.",
                parent=self.winfo_toplevel()
            )
            return

        valores = self.tabela.item(selecionado[0], "values")
        codigo = valores[0]
        titulo = valores[1]

        confirmar = messagebox.askyesno(
            "Confirmar exclusão",
            f"Tem certeza de que deseja excluir o projeto '{titulo}'?",
            parent=self.winfo_toplevel()
        )

        if not confirmar:
            return

        try:
            projeto.excluir(codigo)

        except Exception as erro:
            messagebox.showerror(
                "Erro ao excluir",
                "Não foi possível excluir este projeto.\n\n"
                "Ele pode possuir participantes, financiamentos "
                "ou relatórios vinculados.\n\n"
                f"Detalhes: {erro}",
                parent=self.winfo_toplevel()
            )
            return

        messagebox.showinfo(
            "Sucesso",
            "Projeto excluído com sucesso!",
            parent=self.winfo_toplevel()
        )

        self.consultar()

    def consultar(self):
        cpf = chaveSelecionada(self.campoCoordenador)

        if not cpf:
            texto = self.campoCoordenador.get().strip()
            if texto in self.campoCoordenador._mapa:
                cpf = self.campoCoordenador._mapa[texto]

        if not cpf:
            messagebox.showwarning(
                "Atenção",
                "Selecione um coordenador.",
                parent=self.winfo_toplevel()
            )
            return

        try:
            projetos = projeto.consultarCPFcoordenador(cpf)

            for item in self.tabela.get_children():
                self.tabela.delete(item)

            self.detalhesProjetos = {}
            maxLinhasBolsistas = 1

            for codigo, titulo in projetos:
                dadosProjeto = projeto.consultarCodigo(codigo)
                descricao = dadosProjeto[2]

                participantes = participacao.consultarProjeto(codigo)

                bolsistas = [
                    nome
                    for nome, funcao, entrada, saida in participantes
                    if funcao == "B"
                ]

                # Atualiza a quantidade máxima de linhas necessárias
                maxLinhasBolsistas = max(
                    maxLinhasBolsistas,
                    len(bolsistas)
                )

                financiamentos = projetoFinanciamento.consultarProjeto(codigo)

                agencias = list(dict.fromkeys(
                    financiamento[1]
                    for financiamento in financiamentos
                ))

                self.detalhesProjetos[str(codigo)] = {
                    "projeto": dadosProjeto,
                    "participantes": participantes,
                    "financiamentos": financiamentos
                }

                descricaoExibida = descricao or ""

                if len(descricaoExibida) > 60:
                    descricaoExibida = descricaoExibida[:60] + "..."

                self.tabela.insert(
                    "",
                    "end",
                    values=(
                        codigo,
                        titulo,
                        descricaoExibida,
                        "\n".join(bolsistas) if bolsistas else "—",
                        ", ".join(agencias) if agencias else "—"
                    )
                )

            # Ajusta a altura das linhas depois de inserir todos os projetos
            estilo = ttk.Style()

            estilo.configure(
                "ConsultaProjetos.Treeview",
                rowheight=maxLinhasBolsistas * 32
            )

            self.tabela.configure(style="ConsultaProjetos.Treeview")

            self.labelTotal.config(
                text=f"Total de projetos: {len(projetos)}"
            )

        except Exception as erro:
            messagebox.showerror(
                "Erro",
                str(erro),
                parent=self.winfo_toplevel()
            )


    def limpar(self):
        self.ocultarSugestoes()
        self.campoCoordenador.set("")
        self.limparTabela()
        self.labelTotal.config(text="Selecione um docente para consultar seus projetos.")
        self.recarregarDocentes()

    def atualizarTela(self, event=None):
        self.recarregarDocentes()
        if chaveSelecionada(self.campoCoordenador) is not None:
            self.consultar()
        else:
            self.limparTabela()
            self.labelTotal.config(text="Selecione um docente para consultar seus projetos.")

    def recarregarDocentes(self):
        try:
            participantes = participante.consultar()

            opcoes = {
                f"{p[1]} - CPF {p[0]}": p[0]
                for p in participantes
                if str(p[3]).strip().upper() == "D"
            }

            self.campoCoordenador._mapa = opcoes

            carregarOpcoes(self.campoCoordenador, opcoes)

        except Exception as erro:
            messagebox.showerror(
                "Erro",
                str(erro),
                parent=self.winfo_toplevel()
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
            self.limparTabela()
            self.labelTotal.config(text="Selecione um docente para consultar seus projetos.")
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
        self.consultar()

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
        else:
            self.consultar()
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