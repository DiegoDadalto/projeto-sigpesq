import tkinter as tk
from tkinter import ttk, messagebox
from app.banco.actions import participante

#CORES
camp1 = "lightsteelblue3"
camp2 = "gainsboro"

class TelaAdicionarAutor(tk.Toplevel):

    def __init__(self, parent, autores_iniciais=None, ao_confirmar=None, participantes=()):
        super().__init__(parent)
        self.title("Adicionar Autor")
        self.geometry("650x420")
        self.resizable(False, False)
        self.configure(bg=camp1)

        self.transient(parent)
        self.grab_set()

        if not participantes:
            participantes = participante.consultar()

        self.opcoes = {
            f"{p[1]} - CPF {p[0]}": (p[0], p[1])
            for p in participantes
        }
        self.ao_confirmar = ao_confirmar
        self.autores = list(autores_iniciais) if autores_iniciais else []

        self._criar_widgets()
        self._atualizar_lista()

    def _criar_widgets(self):
        tk.Label(
            self,
            text="Adicionar Autor",
            font=("Montserrat", 14, "bold"),
            bg=camp1,
            fg="black"
        ).pack(pady=(12, 10))

        frame_entrada = tk.Frame(self, bg=camp1)
        frame_entrada.pack(fill="x", padx=15, pady=(0, 12))

        self.entrada_nome = ttk.Combobox(
            frame_entrada, values=list(self.opcoes), state="readonly",
            font=("Montserrat", 11), width=43
        )
        self.entrada_nome.pack(side="left", padx=(0, 8), ipady=4)

        tk.Button(
            frame_entrada,
            text="+ Adicionar",
            font=("Montserrat", 10, "bold"),
            bg="white",
            fg="black",
            command=self._adicionar_autor
        ).pack(side="left", ipady=3)

        # Cabeçalho
        frame_header = tk.Frame(self, bg=camp1)
        frame_header.pack(fill="x", padx=15)
        frame_header.columnconfigure(0, weight=2, uniform="col")
        frame_header.columnconfigure(1, weight=1, uniform="col")

        tk.Label(
            frame_header,
            text="Nome",
            font=("Montserrat", 11, "bold"),
            bg="darkgray",
            fg="black",
            relief="solid",
            bd=1,
            pady=5
        ).grid(row=0, column=0, sticky="ew")

        tk.Label(
            frame_header,
            text="CPF",
            font=("Montserrat", 11, "bold"),
            bg="darkgray",
            fg="black",
            relief="solid",
            bd=1,
            pady=5
        ).grid(row=0, column=1, sticky="ew")

        # Área rolável
        frame_tabela = tk.Frame(self, bg=camp1)
        frame_tabela.pack(fill="x", padx=15, pady=(2, 14))

        self.canvas = tk.Canvas(
            frame_tabela,
            bg=camp1,
            highlightthickness=0,
            height=215
        )
        scrollbar = ttk.Scrollbar(
            frame_tabela,
            orient="vertical",
            command=self.canvas.yview
        )

        self.frame_linhas = tk.Frame(self.canvas, bg=camp1)

        def _ajustar_canvas(event):
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))
            self.canvas.itemconfig(janela_linhas, width=event.width)

        janela_linhas = self.canvas.create_window((0, 0), window=self.frame_linhas, anchor="nw")
        self.canvas.bind("<Configure>", lambda e: (
            self.canvas.configure(scrollregion=self.canvas.bbox("all")),
            self.canvas.itemconfig(janela_linhas, width=e.width)
        ))
        self.frame_linhas.bind("<Configure>", lambda e: (
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        ))
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Rodapé visível com botões Cancelar e Confirmar
        frame_botoes = tk.Frame(self, bg=camp1)
        frame_botoes.pack(side="bottom", pady=(0, 14))

        tk.Button(
            frame_botoes,
            text="Cancelar",
            font=("Montserrat", 11, "bold"),
            bg="white",
            fg="black",
            width=12,
            command=self._cancelar
        ).pack(side="left", padx=10, ipady=4)

        tk.Button(
            frame_botoes,
            text="Confirmar",
            font=("Montserrat", 11, "bold"),
            bg="white",
            fg="black",
            width=12,
            command=self._confirmar
        ).pack(side="left", padx=10, ipady=4)

    def _adicionar_autor(self):
        autor = self.opcoes.get(self.entrada_nome.get())
        if autor is None:
            messagebox.showwarning("Atenção", "Selecione um participante cadastrado.", parent=self)
            return

        cpf, nome = autor
        if any(cpf == cpf_existente for cpf_existente, _ in self.autores):
            messagebox.showwarning("Atenção", "Este autor já foi adicionado.", parent=self)
            return

        self.autores.append((cpf, nome))
        self.entrada_nome.set("")
        self._atualizar_lista()

    def _atualizar_lista(self):
        for widget in self.frame_linhas.winfo_children():
            widget.destroy()

        total_linhas = max(len(self.autores), 6)

        for i in range(total_linhas):
            nome_txt = self.autores[i][1] if i < len(self.autores) else ""
            cpf_txt = self.autores[i][0] if i < len(self.autores) else ""

            linha = tk.Frame(self.frame_linhas, bg=camp1)
            linha.pack(fill="x", pady=2)
            linha.columnconfigure(0, weight=2, uniform="col")
            linha.columnconfigure(1, weight=1, uniform="col")

            tk.Label(
                linha,
                text=nome_txt,
                font=("Montserrat", 10),
                bg=camp2,
                fg="black",
                anchor="w",
                padx=8,
                pady=6,
                relief="solid",
                bd=1
            ).grid(row=0, column=0, sticky="ew", padx=(0, 2))

            tk.Label(
                linha,
                text=cpf_txt,
                font=("Montserrat", 10),
                bg=camp2,
                fg="black",
                anchor="w",
                padx=8,
                pady=6,
                relief="solid",
                bd=1
            ).grid(row=0, column=1, sticky="ew")

    def _confirmar(self):
        if self.ao_confirmar:
            self.ao_confirmar(self.autores)
        self.destroy()

    def _cancelar(self):
        self.destroy()