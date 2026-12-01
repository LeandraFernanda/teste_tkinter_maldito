


# main.py
import tkinter as tk
from tkinter import ttk, messagebox
from models import OrdemServico


class SistemaSGAT:
    """Interface principal do SGAT (Sistema de Gerenciamento de Assistência Técnica)."""

    COR_FUNDO = "#F4F6F8"
    COR_PRIMARIA = "#1E3A8A"
    COR_SECUNDARIA = "#10B981"
    COR_TEXTO = "#1F2937"

    def __init__(self, root):
        self.root = root
        self.root.title("SISTEM SGAT")
        self.root.geometry("950x760")
        self.root.minsize(80,600)
        self.root.configure(bg=self.COR_FUNDO)

        # Lista de objetos (armazenamento em memória)
        self.ordens = []
        # Controle do número da OS (não reutiliza após remoção)
        self.proximo_numero = 1

        self._construir_interface()

    # ------------------------------------------------------------------
    # Construção da interface (com container rolável auto-hide)
    # ------------------------------------------------------------------
    def _construir_interface(self):
        # ---------- CONTAINER ROLÁVEL ----------
        container = tk.Frame(self.root, bg=self.COR_FUNDO)
        container.pack(fill="both", expand=True)

        canvas = tk.Canvas(container, bg=self.COR_FUNDO, highlightthickness=0)
        scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        # A scrollbar NÃO é empacotada ainda — ela aparece/some conforme necessidade

        # Frame interno que vai dentro do canvas
        frame_rolavel = tk.Frame(canvas, bg=self.COR_FUNDO)
        janela_canvas = canvas.create_window((0, 0), window=frame_rolavel, anchor="nw")

        # Ajusta a largura do frame interno à largura do canvas
        def _ajustar_largura(event):
            canvas.itemconfig(janela_canvas, width=event.width)

        # Atualiza a região rolável e mostra/esconde a barra
        def _atualizar_scroll(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))
            # Compara altura do conteúdo com a altura visível do canvas
            if frame_rolavel.winfo_height() > canvas.winfo_height():
                # Só empacota se ainda não estiver visível
                if not scrollbar.winfo_ismapped():
                    scrollbar.pack(side="right", fill="y")
            else:
                # Esconde se estiver visível
                if scrollbar.winfo_ismapped():
                    scrollbar.pack_forget()

        canvas.bind("<Configure>", lambda e: (_ajustar_largura(e), _atualizar_scroll()))
        frame_rolavel.bind("<Configure>", _atualizar_scroll)

        # Roda do mouse (Windows/Mac e Linux)
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        def _bind_wheel(event):
            canvas.bind_all("<MouseWheel>", _on_mousewheel)
            canvas.bind_all("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
            canvas.bind_all("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))

        def _unbind_wheel(event):
            canvas.unbind_all("<MouseWheel>")
            canvas.unbind_all("<Button-4>")
            canvas.unbind_all("<Button-5>")

        canvas.bind("<Enter>", _bind_wheel)
        canvas.bind("<Leave>", _unbind_wheel)

        # ---------- CONTEÚDO (usa 'frame_rolavel' como pai) ----------
        # Cabeçalho
        cabecalho = tk.Frame(frame_rolavel, bg=self.COR_PRIMARIA)
        cabecalho.pack(fill="x")
        tk.Label(
            cabecalho,
            text="POTTERS Computers S.A.",
            bg=self.COR_PRIMARIA, fg="white",
            font=("Segoe UI", 14, "bold"), pady=12
        ).pack()

        # ---- Frame do formulário ----
        frame_form = tk.LabelFrame(
            frame_rolavel, text=" New Service Order ",
            bg=self.COR_FUNDO, fg=self.COR_TEXTO,
            font=("Segoe UI", 11, "bold"), padx=10, pady=10
        )
        frame_form.pack(fill="x", padx=15, pady=10)

        self.campos = {}
        rotulos = [
            ("Client", "client"),
            ("Cell Phone", "cell phone"),
            ("Equipament", "equipment"),
            ("Make Model", "make_model"),
            ("Value (U$)", "value"),
        ]

        for i, (rotulo, chave) in enumerate(rotulos):
            tk.Label(frame_form, text=f"{rotulo}:", bg=self.COR_FUNDO,
                     font=("Segoe UI", 10)).grid(row=i, column=0, sticky="w", pady=3)
            entry = tk.Entry(frame_form, width=40, font=("Segoe UI", 10))
            entry.grid(row=i, column=1, sticky="w", padx=8, pady=3)
            self.campos[chave] = entry

        # Descrição do problema (Text)
        tk.Label(frame_form, text="Problem:", bg=self.COR_FUNDO,
                 font=("Segoe UI", 10)).grid(row=5, column=0, sticky="nw", pady=3)
        self.campos["description"] = tk.Text(
            frame_form, width=40, height=3, font=("Segoe UI", 10)
        )
        self.campos["description"].grid(row=5, column=1, sticky="w", padx=8, pady=3)

        # Situação inicial
        tk.Label(frame_form, text="Initial status: Pending",
                 bg=self.COR_FUNDO, fg=self.COR_SECUNDARIA,
                 font=("Segoe UI", 10, "italic")).grid(
            row=6, column=1, sticky="w", padx=8, pady=5)

        # Botões do formulário
        frame_botoes_form = tk.Frame(frame_form, bg=self.COR_FUNDO)
        frame_botoes_form.grid(row=7, column=0, columnspan=2, pady=8)

        tk.Button(frame_botoes_form, text="Register s.o.",
                  bg=self.COR_PRIMARIA, fg="white",
                  font=("Segoe UI", 10, "bold"),
                  width=15, command=self.cadastrar_os).pack(side="left", padx=5)
        tk.Button(frame_botoes_form, text="Clear",
                  bg="#6B7280", fg="white",
                  font=("Segoe UI", 10, "bold"),
                  width=15, command=self.limpar_formulario).pack(side="left", padx=5)

        # ---- Frame de consulta/listagem ----
        frame_consulta = tk.LabelFrame(
            frame_rolavel, text=" Consult ",
            bg=self.COR_FUNDO, fg=self.COR_TEXTO,
            font=("Segoe UI", 11, "bold"), padx=10, pady=10
        )
        frame_consulta.pack(fill="both", expand=True, padx=15, pady=5)

        frame_busca = tk.Frame(frame_consulta, bg=self.COR_FUNDO)
        frame_busca.pack(fill="x", pady=5)

        tk.Label(frame_busca, text="Work order name or number:",
                 bg=self.COR_FUNDO, font=("Segoe UI", 10)).pack(side="left")
        self.entry_busca = tk.Entry(frame_busca, width=25, font=("Segoe UI", 10))
        self.entry_busca.pack(side="left", padx=5)

        tk.Button(frame_busca, text="Search", width=10,
                  bg=self.COR_PRIMARIA, fg="white",
                  font=("Segoe UI", 10, "bold"),
                  command=self.buscar_os).pack(side="left", padx=3)
        tk.Button(frame_busca, text="List All", width=12,
                  bg=self.COR_SECUNDARIA, fg="white",
                  font=("Segoe UI", 10, "bold"),
                  command=self.listar_todas).pack(side="left", padx=3)

        # Área de listagem (Text com scrollbar interna própria)
        frame_lista = tk.Frame(frame_consulta, bg=self.COR_FUNDO)
        frame_lista.pack(fill="both", expand=True, pady=5)

        self.area_listagem = tk.Text(
            frame_lista, height=10, font=("Consolas", 10),
            bg="white", fg=self.COR_TEXTO, state="disabled"
        )
        self.area_listagem.pack(side="left", fill="both", expand=True)

        scroll_lista = tk.Scrollbar(
            frame_lista, orient="vertical", command=self.area_listagem.yview
        )
        scroll_lista.pack(side="right", fill="y")
        self.area_listagem.configure(yscrollcommand=scroll_lista.set)

        # ---- Frame de alteração/remoção ----
        frame_acoes = tk.Frame(frame_consulta, bg=self.COR_FUNDO)
        frame_acoes.pack(fill="x", pady=5)

        tk.Label(frame_acoes, text="Number S.O. : ",
                 bg=self.COR_FUNDO, font=("Segoe UI", 10)).pack(side="left")
        self.entry_numero_acao = tk.Entry(frame_acoes, width=8, font=("Segoe UI", 10))
        self.entry_numero_acao.pack(side="left", padx=5)

        tk.Label(frame_acoes, text="Situation new:",
                 bg=self.COR_FUNDO, font=("Segoe UI", 10)).pack(side="left", padx=(10, 0))
        self.combo_situacao = ttk.Combobox(
            frame_acoes, values=OrdemServico.SITUACOES_VALIDAS,
            width=15, state="readonly", font=("Segoe UI", 10)
        )
        self.combo_situacao.pack(side="left", padx=5)

        tk.Button(frame_acoes, text="Change status", width=15,
                  bg=self.COR_PRIMARIA, fg="white",
                  font=("Segoe UI", 10, "bold"),
                  command=self.alterar_situacao).pack(side="left", padx=5)
        tk.Button(frame_acoes, text="Remove S.O.", width=12,
                  bg="#DC2626", fg="white",
                  font=("Segoe UI", 10, "bold"),
                  command=self.remover_os).pack(side="left", padx=5)

        # ---- Frame de indicadores ----
        frame_indicadores = tk.LabelFrame(
            frame_rolavel, text=" Indicators ",
            bg=self.COR_FUNDO, fg=self.COR_TEXTO,
            font=("Segoe UI", 11, "bold"), padx=10, pady=10
        )
        frame_indicadores.pack(fill="x", padx=15, pady=5)

        self.label_indicadores = tk.Label(
            frame_indicadores, text=self._texto_indicadores_inicial(),
            bg=self.COR_FUNDO, fg=self.COR_TEXTO,
            font=("Segoe UI", 10), justify="left"
        )
        self.label_indicadores.pack(anchor="w")

        # ---- Barra de mensagens ----
        self.label_mensagem = tk.Label(
            frame_rolavel, text="Ready Sistem ",
            bg="#E5E7EB", fg=self.COR_TEXTO,
            font=("Segoe UI", 10, "italic"), anchor="w", padx=10, pady=6
        )
        self.label_mensagem.pack(fill="x", side="bottom")

        # Garante que a barra de rolagem seja avaliada ao abrir
        self.root.after(100, _atualizar_scroll)

    # ------------------------------------------------------------------
    # Utilidades
    # ------------------------------------------------------------------
    def _texto_indicadores_inicial(self):
        return ("Total: 0 | Pending: 0 | In Progress: 0 | "
                "Completed: 0 | Delivered: 0\n"
                "Total Value: U$ 0,00 | Completed and Delivered: U$ 0,00")

    def _mensagem(self, texto, tipo="info"):
        """Atualiza a barra de mensagens. tipo: info | erro | sucesso."""
        cores = {"info": "#E5E7EB", "error": "#FEE2E2", "sucess": "#D1FAE5"}
        self.label_mensagem.config(text=texto, bg=cores.get(tipo, "#E5E7EB"))

    def _limpar_campos_formulario(self):
        for chave, widget in self.campos.items():
            if isinstance(widget, tk.Text):
                widget.delete("1.0", "end")
            else:
                widget.delete(0, "end")

    # ------------------------------------------------------------------
    # RF01 – Cadastrar OS
    # ------------------------------------------------------------------
    def cadastrar_os(self):
        try:
            cliente = self.campos["cliente"].get().strip()
            telefone = self.campos["telefone"].get().strip()
            equipamento = self.campos["equipamento"].get().strip()
            marca_modelo = self.campos["marca_modelo"].get().strip()
            descricao = self.campos["descricao"].get("1.0", "end").strip()
            valor_txt = self.campos["valor"].get().strip()

            # Validação de campos vazios
            if not all([cliente, telefone, equipamento, marca_modelo, descricao, valor_txt]):
                self._mensagem("Erro: todos os campos devem ser preenchidos.", "erro")
                messagebox.showerror("Campos obrigatórios", "Preencha todos os campos.")
                return

            # Validação do valor
            try:
                valor = float(valor_txt.replace(",", "."))
            except ValueError:
                self._mensagem("Erro: valor deve ser numérico.", "erro")
                messagebox.showerror("Valor inválido", "Informe um valor numérico (ex.: 150.00).")
                return

            if valor < 0:
                self._mensagem("Erro: o valor não pode ser negativo.", "erro")
                messagebox.showerror("Valor inválido", "O valor não pode ser negativo.")
                return

            # Cria objeto e adiciona à lista
            nova = OrdemServico(
                numero=self.proximo_numero,
                cliente=cliente, telefone=telefone,
                equipamento=equipamento, marca_modelo=marca_modelo,
                descricao=descricao, valor=valor, situacao="Pendente"
            )
            self.ordens.append(nova)
            self.proximo_numero += 1

            self._limpar_campos_formulario()
            self.atualizar_indicadores()
            self.listar_todas()
            self._mensagem(f"Ordem de serviço {nova.numero:03d} cadastrada com sucesso!", "sucesso")

        except Exception as e:
            messagebox.showerror("Erro inesperado", f"Ocorreu um erro: {e}")
            self._mensagem(f"Erro inesperado: {e}", "erro")

    # ------------------------------------------------------------------
    # RF06 – Limpar formulário
    # ------------------------------------------------------------------
    def limpar_formulario(self):
        self._limpar_campos_formulario()
        self._mensagem("Formulário limpo.", "info")

    # ------------------------------------------------------------------
    # RF02 – Listar OS
    # ------------------------------------------------------------------
    def _renderizar_lista(self, lista):
        self.area_listagem.config(state="normal")
        self.area_listagem.delete("1.0", "end")

        cabecalho = f"{'OS':<6}{'Cliente':<20}{'Equipamento':<15}{'Situação':<15}{'Valor':>10}\n"
        self.area_listagem.insert("end", cabecalho)
        self.area_listagem.insert("end", "-" * 70 + "\n")

        for os in lista:
            linha = (f"{os.numero:03d}   {os.cliente[:18]:<20}{os.equipamento[:13]:<15}"
                     f"{os.situacao:<15}R$ {os.valor:>8.2f}\n")
            self.area_listagem.insert("end", linha)

        self.area_listagem.config(state="disabled")

    def listar_todas(self):
        if not self.ordens:
            self._renderizar_lista([])
            self._mensagem("Nenhuma ordem de serviço cadastrada.", "info")
            return
        self._renderizar_lista(self.ordens)
        self._mensagem(f"Exibindo {len(self.ordens)} ordem(ns) de serviço.", "info")

    # ------------------------------------------------------------------
    # RF03 – Pesquisar OS
    # ------------------------------------------------------------------
    def buscar_os(self):
        termo = self.entry_busca.get().strip()
        if not termo:
            self._mensagem("Informe um nome ou número para buscar.", "erro")
            return

        encontrados = []
        for os in self.ordens:
            if termo.lower() in os.cliente.lower() or str(os.numero) == termo:
                encontrados.append(os)

        if not encontrados:
            self._renderizar_lista([])
            self._mensagem("Nenhum resultado encontrado para a busca.", "erro")
            messagebox.showinfo("Sem resultados", "Nenhuma OS encontrada.")
            return

        self._renderizar_lista(encontrados)
        self._mensagem(f"{len(encontrados)} resultado(s) encontrado(s).", "sucesso")

    # ------------------------------------------------------------------
    # RF04 – Alterar situação
    # ------------------------------------------------------------------
    def alterar_situacao(self):
        try:
            numero_txt = self.entry_numero_acao.get().strip()
            if not numero_txt.isdigit():
                self._mensagem("Erro: número da OS deve ser um inteiro.", "erro")
                return
            numero = int(numero_txt)
            nova = self.combo_situacao.get()

            if not nova:
                self._mensagem("Selecione a nova situação.", "erro")
                return

            for os in self.ordens:
                if os.numero == numero:
                    os.alterar_situacao(nova)
                    self.listar_todas()
                    self.atualizar_indicadores()
                    self._mensagem(f"OS {numero:03d} alterada para '{nova}'.", "sucesso")
                    return

            self._mensagem(f"OS {numero:03d} não encontrada.", "erro")
            messagebox.showwarning("Não encontrada", f"Não existe OS com número {numero}.")

        except Exception as e:
            self._mensagem(f"Erro: {e}", "erro")

    # ------------------------------------------------------------------
    # RF05 – Remover OS
    # ------------------------------------------------------------------
    def remover_os(self):
        try:
            numero_txt = self.entry_numero_acao.get().strip()
            if not numero_txt.isdigit():
                self._mensagem("Erro: número da OS deve ser um inteiro.", "erro")
                return
            numero = int(numero_txt)

            for i, os in enumerate(self.ordens):
                if os.numero == numero:
                    if not messagebox.askyesno("Confirmar", f"Remover OS {numero:03d}?"):
                        return
                    del self.ordens[i]
                    self.listar_todas()
                    self.atualizar_indicadores()
                    self._mensagem(f"OS {numero:03d} removida.", "sucesso")
                    return

            self._mensagem(f"OS {numero:03d} não encontrada.", "erro")
            messagebox.showwarning("Não encontrada", f"Não existe OS com número {numero}.")

        except Exception as e:
            self._mensagem(f"Erro: {e}", "erro")

    # ------------------------------------------------------------------
    # RF08 / RF09 – Indicadores e controle financeiro
    # ------------------------------------------------------------------
    def atualizar_indicadores(self):
        total = len(self.ordens)
        pendentes = sum(1 for o in self.ordens if o.situacao == "Pending")
        andamento = sum(1 for o in self.ordens if o.situacao == "In Progress")
        concluidos = sum(1 for o in self.ordens if o.situacao == "Completed")
        entregues = sum(1 for o in self.ordens if o.situacao == "Delivered")
        valor_total = sum(o.valor for o in self.ordens)
        valor_concluidos_entregues = sum(
            o.valor for o in self.ordens if o.situacao in ("Completed", "Delivered")
        )

        texto = (
            f"Total: {total} | Pending: {pendentes} | In Progress: {andamento} | "
            f"Completed: {concluidos} | Delivered: {entregues}\n"
            f"Valor total: R$ {valor_total:.2f} | "
            f"Delivered and Completed: U$ {valor_concluidos_entregues:.2f}"
        )
        self.label_indicadores.config(text=texto)


# ----------------------------------------------------------------------
# Ponto de entrada
# ----------------------------------------------------------------------

""" class ordemServico:
    def __init__(self, numero, cliente, telefone, equipamento, marca_modelo, descricao, valor, situacao):
        self.numero = numero
        self.cliente = cliente
        self.telefone = telefone
        self.equipamento = equipamento
        self.marca_modelo = marca_modelo
        self.descricao = descricao
        self.valor = valor
        self.situacao = situacao
numero = 1
ordem1 = ordemServico(numero, "João Silva", "123456789", "Notebook", "Dell Inspiron", "Tela quebrada", 500.0, "Em andamento")
ordem2 = ordemServico(numero + 1, "Maria Souza", "987654321", "Smartphone", "Samsung Galaxy", "Bateria viciada", 300.0, "Concluída")
ordem3 = ordemServico(numero + 2, "Carlos Oliveira", "456789123", "Impressora", "HP DeskJet", "Problema de impressão", 200.0, "Pendente")
ordem1.alterar_situacao = lambda nova_situacao: setattr(ordem1, 'situacao', nova_situacao) 
"""


# Fazer a tabela de ordens de serviço




