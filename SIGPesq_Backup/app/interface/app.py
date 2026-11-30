
import tkinter as tk

from app.interface.login import TelaCadastroParticipantes
from app.interface.prodCientifica import TelaProducaoCientifica
from app.interface.alocacaoParticipantes import TelaAlocacaoParticipantes
from app.interface.cadastroProjetos import TelaCadastroProjetos
from app.interface.consultaProjetos import TelaConsultaProjetos
from app.interface.financiamentos import TelaFinanciamentos
from app.interface.listaParticipantes import TelaListaParticipantes
from app.interface.editarParticipantes import TelaEditarParticipantes
from app.interface.relatorios import TelaRelatorios


class SigPesq(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("SigPesq")
        self.geometry("1280x770")

        # BARRA DE NAVEGAÇÃO
        self.menu = tk.Frame(self, bg="Lavender")
        self.menu.pack(side="top", fill="x")

        # CONTAINER DAS TELAS
        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True)

        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        # TELAS DA APLICAÇÃO
        telas = [
            ("Participantes", TelaCadastroParticipantes),
            ("Produção Científica", TelaProducaoCientifica),
            ("Alocação", TelaAlocacaoParticipantes),
            ("Cadastro de Projetos", TelaCadastroProjetos),
            ("Consulta de Projetos", TelaConsultaProjetos),
            ("Financiamentos", TelaFinanciamentos),
            ("Lista de Participantes", TelaListaParticipantes),
            ("Editar Participantes", TelaEditarParticipantes),
            ("Relatórios", TelaRelatorios)
        ]

        self.telas = {}

        for nome, ClasseTela in telas:

            # Instancia a tela e passa o gerenciador como controller
            tela = ClasseTela(self.container, self)

            # Todas ocupam a mesma posição
            tela.grid(row=0, column=0, sticky="nsew")

            self.telas[ClasseTela] = tela

            # Botão para navegar até a tela
            botao = tk.Button(
                self.menu,
                text=nome,
                font=("Montserrat", 10, "bold"),
                bg="LavenderBlush2",
                relief="solid",
                bd=1,
                command=lambda classe=ClasseTela: self.mostrarTela(classe)
            )

            botao.pack(side="left", fill="x", expand=True, padx=2, pady=4)

        # TELA INICIAL
        self.mostrarTela(TelaCadastroParticipantes)

    def mostrarTela(self, ClasseTela):

        tela = self.telas[ClasseTela]

        # Coloca a tela escolhida na frente das demais
        tela.tkraise()

        # Atualiza os dados ao entrar em determinadas telas
        if ClasseTela is TelaProducaoCientifica:
            tela.carregarProjetos()

        elif ClasseTela is TelaAlocacaoParticipantes:
            tela.recarregarOpcoes()

        elif ClasseTela is TelaCadastroProjetos:
            tela.recarregarDocentes()
            tela.recarregarParticipantes()

        elif ClasseTela is TelaConsultaProjetos:
            tela.atualizarTela()

        elif ClasseTela is TelaFinanciamentos:
            tela.recarregarProjetos()

        elif ClasseTela is TelaListaParticipantes:
            tela.recarregarProjetos()
            tela.carregarLista()

        elif ClasseTela is TelaEditarParticipantes:
            tela.recarregarParticipantes()

        elif ClasseTela is TelaRelatorios:
            tela.recarregarProjetos()