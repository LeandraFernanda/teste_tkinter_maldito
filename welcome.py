import tkinter as tk
import main

TEXT = "Bem-vindo à POTTERS Assistência Técnica de Informática"


def abrir_welcome(root):
    janela = tk.Toplevel(root)
    janela.title("Welcome - POTTERS")
    janela.geometry("500x600")
    janela.configure(bg="black")

    janela.lift()
    janela.focus_force()

    label = tk.Label(
        janela,
        text="",
        fg="lime",
        bg="black",
        font=("Courier", 20, "bold"),
        wraplength=450,
        justify="center"
    )

    label.pack(expand=True)

    def type_text(i=0):
        if i < len(TEXT):
            label.config(text=TEXT[:i + 1])
            janela.after(100, type_text, i + 1)
        else:
            # Aguarda 1 segundo e abre a tela principal
            janela.after(1000, finalizar)

    def finalizar():
        janela.destroy()
        main.SistemaSGAT(root).root.mainloop()

    type_text()

    return janela