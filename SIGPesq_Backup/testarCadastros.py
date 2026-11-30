
import tkinter as tk

from app.interface.prodCientifica import TelaProducaoCientifica

if __name__ == "__main__":
    janela = tk.Tk()
    janela.title("SIGPesq - Produções Científicas")
    janela.geometry("1280x720")

    tela = TelaProducaoCientifica(janela)
    tela.pack(fill="both", expand=True)

    janela.mainloop()
