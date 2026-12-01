import tkinter as tk
from tkinter import messagebox
import register
import welcome
import json
import hashlib
from pathlib import Path
import welcome

ARQUIVO = Path(__file__).with_name("usuarios.json")


# FUNÇÃO DE LOGIN
def login():

    user = username.get().strip()
    pwd = password.get()

    # Verifica se os campos foram preenchidos
    if not user or not pwd:
        messagebox.showerror(
            "Login",
            "Please fill in all fields."
        )
        return

    # Carrega os usuários cadastrados
    try:
        with open(ARQUIVO, "r", encoding="utf-8") as arquivo:
            usuarios = json.load(arquivo)

    except FileNotFoundError:
        usuarios = []

    except json.JSONDecodeError:
        messagebox.showerror(
            "Login",
            "User database is invalid."
        )
        return

    # Transforma a senha em hash para comparar
    senha_hash = hashlib.sha256(
        pwd.encode()
    ).hexdigest()

    # Verifica os dados do usuário
    for pessoa in usuarios:

        if (
            pessoa["username"] == user
            and pessoa["senha"] == senha_hash
        ):

            messagebox.showinfo(
                "Login",
                "Login successful!"
            )

            # Esconde a tela de login
            root.withdraw()

            # Abre o sistema principal após o Welcome
            # def abrir_sistema():
            #     app = main.SistemaSGAT(root)
            #     app.root.mainloop()

            # Abre a tela de boas-vindas
            janela_welcome = welcome.abrir_welcome(
                root
            )

            # Fecha o programa caso o usuário feche o Welcome
            janela_welcome.protocol(
                "WM_DELETE_WINDOW",
                root.destroy
            )

            return

    # Caso os dados estejam incorretos
    messagebox.showerror(
        "Login",
        "Invalid username or password."
    )


# FUNÇÃO PARA ABRIR CADASTRO
def abrir_cadastro():

    register.abrir_cadastro(root)


# JANELA PRINCIPAL
root = tk.Tk()

root.title("POTTERS - Assistência Técnica de Informática")
root.geometry("420x300")
root.resizable(False, False)


# TÍTULO
tk.Label(
    root,
    text="LOGIN",
    font=("Arial", 18, "bold")
).pack(pady=15)


# CAMPO USERNAME
tk.Label(
    root,
    text="Username:"
).pack()

username = tk.Entry(
    root,
    width=30
)
username.pack(pady=5)


# CAMPO PASSWORD
tk.Label(
    root,
    text="Password:"
).pack()

password = tk.Entry(
    root,
    show="*",
    width=30
)
password.pack(pady=5)


# LINK PARA CADASTRO
link_cadastro = tk.Label(
    root,
    text="Not registered? Click here",
    fg="blue",
    cursor="hand2",
    font=("Arial", 9, "underline")
)

link_cadastro.pack(pady=5)

link_cadastro.bind(
    "<Button-1>",
    lambda event: abrir_cadastro()
)


# BOTÃO LOGIN
tk.Button(
    root,
    text="Login",
    command=login
).pack(pady=15)


# EXECUTA O PROGRAMA
root.mainloop()