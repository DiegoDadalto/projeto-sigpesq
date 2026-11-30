from app.interface.app import SigPesq
from app.banco.iniciarBanco import iniciaBanco

if __name__ == "__main__":
    iniciaBanco()
    janela = SigPesq()
    janela.mainloop()