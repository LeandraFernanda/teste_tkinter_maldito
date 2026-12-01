import tkinter as tk
from tkinter import messagebox
import json
import hashlib
from pathlib import Path


ARQUIVO = Path(__file__).with_name("usuarios.json")


def abrir_cadastro(root):

    cadastro = tk.Toplevel(root)
    cadastro.title("POTTERS - Register")
    cadastro.geometry("420x450")

    tk.Label(
        cadastro,
        text="CREATE ACCOUNT",
        font=("Arial", 18, "bold")
    ).pack(pady=15)

    tk.Label(cadastro, text="Full name:").pack()
    nome = tk.Entry(cadastro, width=30)
    nome.pack(pady=5)

    tk.Label(cadastro, text="Username:").pack()
    usuario = tk.Entry(cadastro, width=30)
    usuario.pack(pady=5)

    tk.Label(cadastro, text="Email:").pack()
    email = tk.Entry(cadastro, width=30)
    email.pack(pady=5)

    tk.Label(cadastro, text="Password:").pack()
    senha = tk.Entry(cadastro, show="*", width=30)
    senha.pack(pady=5)

    tk.Label(cadastro, text="Confirm password:").pack()
    confirmar = tk.Entry(cadastro, show="*", width=30)
    confirmar.pack(pady=5)

    def cadastrar():

        nome_usuario = nome.get().strip()
        usuario_digitado = usuario.get().strip()
        email_digitado = email.get().strip()
        senha_digitada = senha.get()
        confirmar_senha = confirmar.get()

        if not nome_usuario or not usuario_digitado or not email_digitado or not senha_digitada or not confirmar_senha:
            messagebox.showerror(
                "Register",
                "Please fill in all fields."
            )
            return

        if senha_digitada != confirmar_senha:
            messagebox.showerror(
                "Register",
                "Passwords do not match."
            )
            return

        try:
            with open(ARQUIVO, "r", encoding="utf-8") as arquivo:
                usuarios = json.load(arquivo)

        except FileNotFoundError:
            usuarios = []

        for pessoa in usuarios:
            if pessoa["username"] == usuario_digitado:
                messagebox.showerror(
                    "Register",
                    "Username already registered."
                )
                return

            if pessoa["email"] == email_digitado:
                messagebox.showerror(
                    "Register",
                    "Email already registered."
                )
                return

        senha_hash = hashlib.sha256(
            senha_digitada.encode()
        ).hexdigest()

        novo_usuario = {
            "nome": nome_usuario,
            "username": usuario_digitado,
            "email": email_digitado,
            "senha": senha_hash
        }

        usuarios.append(novo_usuario)

        with open(ARQUIVO, "w", encoding="utf-8") as arquivo:
            json.dump(
                usuarios,
                arquivo,
                indent=4,
                ensure_ascii=False
            )

        messagebox.showinfo(
            "Register",
            "Registration successful!"
        )

        cadastro.destroy()

    tk.Button(
        cadastro,
        text="Register",
        command=cadastrar
    ).pack(pady=20)