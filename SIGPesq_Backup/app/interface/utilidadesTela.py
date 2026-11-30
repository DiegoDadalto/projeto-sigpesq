"""
Funções pequenas que as três telas reutilizam (placeholder, máscara de data,
leitura de valores e menus com busca).

Colocar em: app/interface/utilidadesTela.py
"""
import re
import tkinter as tk
from tkinter import ttk
from datetime import datetime
from decimal import Decimal


# ---------- estilo dos menus suspensos (igual ao da tela de Produções) ----------
def configurarEstiloCombobox(widget, cor_campo="LavenderBlush"):
    estilo = ttk.Style()
    estilo.theme_use("clam")
    estilo.configure(
        "Categoria.TCombobox",
        font=("Montserrat", 15),
        foreground="black",
        background=cor_campo,
        fieldbackground=cor_campo,
        padding=5,
        border=2
    )
    estilo.map(
        "Categoria.TCombobox",
        fieldbackground=[("readonly", cor_campo), ("!disabled", cor_campo)],
        background=[("readonly", cor_campo), ("!disabled", cor_campo)]
    )
    widget.option_add("*TCombobox*Listbox.background", "white")
    widget.option_add("*TCombobox*Listbox.foreground", "black")
    widget.option_add("*TCombobox*Listbox.font", ("Montserrat", 15))
    widget.option_add("*TCombobox*font", ("Montserrat", 15))


# ---------- placeholder (texto cinza que some ao clicar) ----------
def criarPlaceholder(campo, texto):
    campo._placeholder = texto
    campo.insert(0, texto)
    campo.config(fg="gray")

    def remover(event):
        if campo.get() == texto:
            campo.delete(0, tk.END)
            campo.config(fg="black")

    def adicionar(event):
        if campo.get() == "":
            campo.insert(0, texto)
            campo.config(fg="gray")

    campo.bind("<FocusIn>", remover, add="+")
    campo.bind("<FocusOut>", adicionar, add="+")


def lerCampo(campo):
    """Texto digitado, ou '' se ainda estiver só o placeholder."""
    texto = campo.get().strip()
    return "" if texto == getattr(campo, "_placeholder", None) else texto


def limparCampo(campo):
    """Volta o campo ao estado inicial (placeholder cinza)."""
    try:
        if campo.focus_get() is campo:
            campo.master.focus_set()
    except KeyError:
        pass
    campo.delete(0, tk.END)
    campo.insert(0, campo._placeholder)
    campo.config(fg="gray")


# ---------- datas ----------
def aplicarMascaraData(campo):
    """Vai formatando o que o usuário digita como DD/MM/AAAA."""
    def mascara(event):
        texto = campo.get()
        if texto == getattr(campo, "_placeholder", None):
            return
        d = re.sub(r"\D", "", texto)[:8]
        if len(d) > 4:
            d = f"{d[:2]}/{d[2:4]}/{d[4:]}"
        elif len(d) > 2:
            d = f"{d[:2]}/{d[2:]}"
        campo.delete(0, tk.END)
        campo.insert(0, d)
        campo.icursor(tk.END)

    campo.bind("<KeyRelease>", mascara, add="+")


def lerData(campo, nomeCampo):
    """Devolve um date, ou None se o campo estiver vazio. ValueError se for inválida."""
    texto = lerCampo(campo)
    if not texto:
        return None
    try:
        return datetime.strptime(texto, "%d/%m/%Y").date()
    except ValueError:
        raise ValueError(f"{nomeCampo} inválida. Use o formato DD/MM/AAAA.")


def formatarData(d):
    return d.strftime("%d/%m/%Y") if d else ""


# ---------- dinheiro ----------
def lerValor(texto):
    """Converte '15.000,50' (ou '15000,50', '1500') em Decimal. ValueError se inválido."""
    t = texto.upper().replace("R$", "").replace(" ", "")
    if not re.fullmatch(r"(\d{1,3}(\.\d{3})+|\d+)(,\d{1,2})?", t):
        raise ValueError("Valor total inválido. Exemplo: 15000,00 ou 15.000,00")
    valor = Decimal(t.replace(".", "").replace(",", "."))
    if valor <= 0:
        raise ValueError("O valor total deve ser maior que zero.")
    if valor >= Decimal(10) ** 10:
        raise ValueError("Valor total grande demais.")
    return valor


# ---------- menu suspenso com busca ----------
def carregarOpcoes(combo, mapa):
    """mapa = {texto mostrado: chave}. Guarda no combo e mostra todas as opções."""
    combo._mapa = dict(mapa)
    combo["values"] = list(combo._mapa)


def ativarBusca(combo):
    """Ao digitar no menu, filtra as opções que contêm o texto digitado."""
    def filtrar(event):
        if event.keysym in ("Up", "Down", "Left", "Right", "Return", "Escape", "Tab"):
            return
        texto = combo.get().lower()
        todos = list(getattr(combo, "_mapa", {}))
        combo["values"] = [o for o in todos if texto in o.lower()] if texto else todos

    combo.bind("<KeyRelease>", filtrar, add="+")


def chaveSelecionada(combo):
    """Chave da opção escolhida, ou None se o texto não for uma opção da lista."""
    return getattr(combo, "_mapa", {}).get(combo.get())
