"""
Abre as 3 telas da sua parte em abas, usando dados de exemplo (sem MySQL).
Rodar na raiz do projeto (a pasta onde está o main.py):  python testarTelas.py
"""
import tkinter as tk
from tkinter import ttk
from app.repositorio import RepositorioMemoria
from app.interface.alocacaoParticipantes import TelaAlocacaoParticipantes
from app.interface.listaParticipantes import TelaListaParticipantes
from app.interface.financiamentos import TelaFinanciamentos

janela = tk.Tk()
janela.title("SigPesq - teste das telas de Alocação e Financiamentos")
janela.geometry("1280x720")

repo = RepositorioMemoria()
abas = ttk.Notebook(janela)
abas.pack(fill="both", expand=True)

lista = TelaListaParticipantes(abas, repo)
alocacao = TelaAlocacaoParticipantes(abas, repo, aoAlocar=lista.carregarLista)
financiamentos = TelaFinanciamentos(abas, repo)

abas.add(alocacao, text="Alocação")
abas.add(lista, text="Lista de participantes")
abas.add(financiamentos, text="Financiamentos")

janela.mainloop()
