import tkinter as tk
from tkinter import ttk, messagebox
from mysql.connector import Error

from app.banco.actions import projeto, relatorioProjeto, relatorioAutor
from app.banco.conexao import conexaoMySQL
from app.interface.utilidadesTela import (
    aplicarMascaraData, lerData, carregarOpcoes, chaveSelecionada, formatarData
)


class TelaRelatorios(tk.Frame):
    def __init__(self, parent, controller=None):
        super().__init__(parent, bg="LavenderBlush2")
        self.controller = controller
        self.cpfs = []

        form = tk.Frame(self, bg="Lavender", padx=30, pady=20)
        form.pack(fill="both", expand=True, padx=30, pady=20)
        form.grid_columnconfigure(1, weight=1)

        tk.Label(form, text="Relatórios de Projeto", bg="Lavender",
                 font=("Montserrat", 24, "bold")).grid(
                     row=0, column=0, columnspan=2, pady=(0, 20))

        def rotulo(texto, linha):
            tk.Label(form, text=texto, bg="Lavender",
                     font=("Montserrat", 12)).grid(
                         row=linha, column=0, sticky="nw", padx=(0, 12), pady=6)

        rotulo("Código do relatório", 1)
        self.campoCodigo = tk.Entry(form, font=("Montserrat", 12))
        self.campoCodigo.grid(row=1, column=1, sticky="ew", pady=6)

        rotulo("Projeto", 2)
        self.campoProjeto = ttk.Combobox(form, state="readonly",
                                         font=("Montserrat", 12))
        self.campoProjeto.grid(row=2, column=1, sticky="ew", pady=6)
        self.campoProjeto.bind("<<ComboboxSelected>>", self.carregarResponsaveis)

        rotulo("Data de submissão (DD/MM/AAAA)", 3)
        self.campoData = tk.Entry(form, font=("Montserrat", 12))
        self.campoData.grid(row=3, column=1, sticky="ew", pady=6)
        aplicarMascaraData(self.campoData)

        rotulo("Conteúdo", 4)
        self.campoConteudo = tk.Text(form, height=6, wrap="word",
                                      font=("Montserrat", 12))
        self.campoConteudo.grid(row=4, column=1, sticky="ew", pady=6)

        rotulo("Responsáveis (selecione um ou mais)", 5)
        lista = tk.Frame(form, bg="Lavender")
        lista.grid(row=5, column=1, sticky="ew", pady=6)
        self.listaResponsaveis = tk.Listbox(lista, selectmode=tk.MULTIPLE,
                                            exportselection=False, height=6,
                                            font=("Montserrat", 11))
        barra = ttk.Scrollbar(lista, orient="vertical",
                              command=self.listaResponsaveis.yview)
        self.listaResponsaveis.configure(yscrollcommand=barra.set)
        barra.pack(side="right", fill="y")
        self.listaResponsaveis.pack(side="left", fill="both", expand=True)

        botoes = tk.Frame(form, bg="Lavender")
        botoes.grid(row=6, column=0, columnspan=2, pady=15)
        tk.Button(botoes, text="Cadastrar", command=self.cadastrar,
                  bg="LavenderBlush2", font=("Montserrat", 12, "bold"),
                  width=14).pack(side="left", padx=8)
        tk.Button(botoes, text="Limpar", command=self.limpar,
                  bg="LavenderBlush2", font=("Montserrat", 12),
                  width=14).pack(side="left", padx=8)
        tk.Button(botoes, text="Consultar Relatórios", command=self.consultarRelatorios,
                  bg="LavenderBlush2", font=("Montserrat", 12),
                  width=20).pack(side="left", padx=8)

    def recarregarProjetos(self):
        codigoAnterior = chaveSelecionada(self.campoProjeto)
        selecionados = {self.cpfs[i] for i in self.listaResponsaveis.curselection()}
        try:
            opcoes = {f"{p[0]} - {p[1]}": p[0]
                      for p in projeto.consultar()}
            carregarOpcoes(self.campoProjeto, opcoes)
            self.campoProjeto.set(next((texto for texto, codigo in opcoes.items()
                                        if codigo == codigoAnterior), ""))
            self.carregarResponsaveis()
            for i, cpf in enumerate(self.cpfs):
                if cpf in selecionados:
                    self.listaResponsaveis.selection_set(i)
        except Error:
            self.campoProjeto.set("")
            carregarOpcoes(self.campoProjeto, {})
            self.listaResponsaveis.delete(0, tk.END)
            self.cpfs = []
            messagebox.showerror("Erro", "Não foi possível carregar os projetos.", parent=self)

    def carregarResponsaveis(self, event=None):
        self.listaResponsaveis.delete(0, tk.END)
        self.cpfs = []
        codigo = chaveSelecionada(self.campoProjeto)
        if codigo is None:
            return

        conexao = None
        cursor = None
        try:
            conexao = conexaoMySQL()
            cursor = conexao.cursor()
            cursor.execute("""
                SELECT p.cpf, p.nome, v.funcao
                FROM Participacao v
                JOIN Participante p ON p.cpf = v.cpfParticipante
                WHERE v.codigoProjeto = %s AND v.funcao IN ('B', 'L')
                ORDER BY p.nome, p.cpf
            """, (codigo,))
            for cpf, nome, funcao in cursor.fetchall():
                self.cpfs.append(cpf)
                papel = "Bolsista" if funcao == "B" else "Colaborador"
                self.listaResponsaveis.insert(tk.END, f"{nome} - {cpf} ({papel})")
        except Error:
            messagebox.showerror("Erro", "Não foi possível carregar os responsáveis.", parent=self)
        finally:
            if cursor is not None:
                cursor.close()
            if conexao is not None:
                conexao.close()

    def cadastrar(self):
        try:
            textoCodigo = self.campoCodigo.get().strip()
            if not textoCodigo.isdecimal():
                raise ValueError("Informe um código inteiro positivo.")
            codigo = int(textoCodigo)
            if not 1 <= codigo <= 2147483647:
                raise ValueError("Informe um código inteiro positivo válido.")

            codigoProjeto = chaveSelecionada(self.campoProjeto)
            if codigoProjeto is None:
                raise ValueError("Selecione um projeto.")

            data = lerData(self.campoData, "Data de submissão")
            if data is None or data.year < 1000:
                raise ValueError("Informe uma data de submissão válida.")

            conteudo = self.campoConteudo.get("1.0", "end-1c").strip()
            if not conteudo:
                raise ValueError("Informe o conteúdo do relatório.")

            autores = [self.cpfs[i] for i in self.listaResponsaveis.curselection()]
            if not autores:
                raise ValueError("Selecione pelo menos um responsável.")

            relatorioProjeto.criar(codigo, data, conteudo, codigoProjeto, autores)

        except ValueError as erro:
            messagebox.showwarning("Atenção", str(erro), parent=self)
            return
        except Error as erro:
            mensagem = ("Este código de relatório já está cadastrado."
                        if erro.errno == 1062 else "Não foi possível cadastrar o relatório.")
            messagebox.showerror("Erro", mensagem, parent=self)
            return

        messagebox.showinfo("Sucesso", "Relatório cadastrado com sucesso!", parent=self)
        self.limpar()

    def limpar(self):
        self.campoCodigo.delete(0, tk.END)
        self.campoProjeto.set("")
        self.campoData.delete(0, tk.END)
        self.campoConteudo.delete("1.0", tk.END)
        self.listaResponsaveis.delete(0, tk.END)
        self.cpfs = []


    def consultarRelatorios(self):
        # A consulta é independente do formulário de cadastro.
        try:
            projetos = {p[0]: p[1] for p in projeto.consultar()}
        except Error:
            messagebox.showerror("Erro", "Não foi possível carregar os projetos.",
                                 parent=self)
            return

        janela = tk.Toplevel(self)
        janela.title("Consulta de Relatórios")
        janela.geometry("1000x620")
        janela.minsize(700, 500)
        janela.configure(bg="Lavender")
        janela.transient(self.winfo_toplevel())
        janela.grab_set()

        filtro = tk.Frame(janela, bg="Lavender")
        filtro.pack(fill="x", padx=18, pady=(16, 8))
        tk.Label(filtro, text="Projeto:", bg="Lavender",
                 font=("Montserrat", 12)).pack(side="left", padx=(0, 10))
        campoFiltro = ttk.Combobox(filtro, state="readonly", font=("Montserrat", 11))
        campoFiltro.pack(side="left", fill="x", expand=True)
        opcoes = {"Todos os projetos": None}
        opcoes.update({f"{codigo} - {titulo}": codigo
                       for codigo, titulo in sorted(projetos.items())})
        carregarOpcoes(campoFiltro, opcoes)
        codigoAtual = chaveSelecionada(self.campoProjeto)
        campoFiltro.set(next((texto for texto, codigo in opcoes.items()
                               if codigo == codigoAtual), "Todos os projetos"))

        quadroTabela = tk.Frame(janela, bg="Lavender")
        quadroTabela.pack(fill="both", expand=True, padx=18, pady=8)
        tabela = ttk.Treeview(quadroTabela, columns=("codigo", "projeto", "data"),
                               show="headings", selectmode="browse", height=7)
        tabela.heading("codigo", text="Código")
        tabela.heading("projeto", text="Projeto")
        tabela.heading("data", text="Data de submissão")
        tabela.column("codigo", width=85, minwidth=65, stretch=False, anchor="center")
        tabela.column("projeto", width=500, minwidth=150)
        tabela.column("data", width=170, minwidth=130, stretch=False, anchor="center")
        barraTabela = ttk.Scrollbar(quadroTabela, orient="vertical", command=tabela.yview)
        tabela.configure(yscrollcommand=barraTabela.set)
        barraTabela.pack(side="right", fill="y")
        tabela.pack(side="left", fill="both", expand=True)

        contador = tk.Label(janela, bg="Lavender", font=("Montserrat", 10))
        contador.pack(anchor="w", padx=18)
        tk.Label(janela, text="Detalhes do relatório", bg="Lavender",
                 font=("Montserrat", 13, "bold")).pack(anchor="w", padx=18, pady=(8, 4))
        quadroDetalhes = tk.Frame(janela, bg="Lavender")
        quadroDetalhes.pack(fill="both", expand=True, padx=18, pady=(0, 8))
        detalhes = tk.Text(quadroDetalhes, height=9, wrap="word", state="disabled",
                           font=("Montserrat", 11))
        barraDetalhes = ttk.Scrollbar(quadroDetalhes, orient="vertical", command=detalhes.yview)
        detalhes.configure(yscrollcommand=barraDetalhes.set)
        barraDetalhes.pack(side="right", fill="y")
        detalhes.pack(side="left", fill="both", expand=True)

        relatorios = {}

        def escreverDetalhes(texto):
            detalhes.configure(state="normal")
            detalhes.delete("1.0", tk.END)
            detalhes.insert("1.0", texto)
            detalhes.configure(state="disabled")

        def mostrarDetalhes(event=None):
            selecao = tabela.selection()
            if not selecao or selecao[0] not in relatorios:
                escreverDetalhes("Selecione um relatório para visualizar seu conteúdo.")
                return
            codigo, data, conteudo, codigoProjeto = relatorios[selecao[0]]
            try:
                autores = relatorioAutor.consultarRelatorio(codigo)
            except Error:
                escreverDetalhes("Não foi possível carregar os responsáveis.")
                messagebox.showerror("Erro", "Não foi possível consultar os responsáveis.",
                                     parent=janela)
                return
            nomes = "\n".join(f"- {nome} ({cpf})" for cpf, nome, *_ in sorted(
                autores, key=lambda autor: (autor[1].casefold(), autor[0])))
            escreverDetalhes(
                f"Código: {codigo}\n"
                f"Projeto: {codigoProjeto} - {projetos.get(codigoProjeto, '')}\n"
                f"Data de submissão: {formatarData(data)}\n\n"
                f"Responsáveis:\n{nomes or 'Nenhum responsável vinculado.'}\n\n"
                f"Conteúdo:\n{conteudo}"
            )

        def carregarRelatorios(event=None):
            for item in tabela.get_children():
                tabela.delete(item)
            relatorios.clear()
            escreverDetalhes("Selecione um relatório para visualizar seu conteúdo.")
            contador.config(text="")
            codigoProjeto = chaveSelecionada(campoFiltro)
            try:
                registros = (relatorioProjeto.consultar() if codigoProjeto is None
                             else relatorioProjeto.consultarProjeto(codigoProjeto))
            except Error:
                contador.config(text="Não foi possível carregar os relatórios.")
                messagebox.showerror("Erro", "Não foi possível consultar os relatórios.",
                                     parent=janela)
                return
            for codigo, data, conteudo, codigoProj in sorted(registros, key=lambda r: r[0]):
                item = str(codigo)
                relatorios[item] = (codigo, data, conteudo, codigoProj)
                tabela.insert("", "end", iid=item, values=(codigo,
                    f"{codigoProj} - {projetos.get(codigoProj, '')}", formatarData(data)))
            contador.config(text=f"Relatórios encontrados: {len(registros)}")
            if not registros:
                escreverDetalhes("Nenhum relatório encontrado para este filtro.")

        tabela.bind("<<TreeviewSelect>>", mostrarDetalhes)
        campoFiltro.bind("<<ComboboxSelected>>", carregarRelatorios)
        tk.Button(filtro, text="Consultar", command=carregarRelatorios,
                  bg="LavenderBlush2", font=("Montserrat", 11)).pack(side="left", padx=(10, 0))
        tk.Button(janela, text="Fechar", command=janela.destroy, width=14,
                  bg="LavenderBlush2", font=("Montserrat", 11)).pack(pady=(0, 12))
        carregarRelatorios()
