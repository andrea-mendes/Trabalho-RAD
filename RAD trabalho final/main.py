"""
Sistema de Faturamento, Controle de Frota e Gestão de Territórios
"""

import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib
matplotlib.use("TkAgg")

def iniciar_banco():
    conn = sqlite3.connect("faturamento.db")
    cur = conn.cursor()
    cur.execute("PRAGMA foreign_keys = ON")

    cur.executescript("""
        DROP TABLE IF EXISTS ITEM_NOTA_FISCAL;
        DROP TABLE IF EXISTS NOTA_FISCAL;
        DROP TABLE IF EXISTS PRODUTO;
        DROP TABLE IF EXISTS CLIENTE;
        DROP TABLE IF EXISTS UTILIZACAO_VEICULO;
        DROP TABLE IF EXISTS VEICULO;
        DROP TABLE IF EXISTS PONTO_ESTRATEGICO;
        DROP TABLE IF EXISTS VENDEDOR;
        DROP TABLE IF EXISTS REGIAO;

        CREATE TABLE REGIAO (
            Codigo_da_Regiao    INTEGER PRIMARY KEY,
            Nome_da_Regiao      TEXT NOT NULL
        );
        CREATE TABLE VENDEDOR (
            Codigo_do_Vendedor           INTEGER PRIMARY KEY,
            Nome_do_Vendedor             TEXT NOT NULL,
            Codigo_da_Regiao_do_Vendedor INTEGER NOT NULL,
            FOREIGN KEY (Codigo_da_Regiao_do_Vendedor) REFERENCES REGIAO(Codigo_da_Regiao)
        );
        CREATE TABLE PONTO_ESTRATEGICO (
            Codigo_do_Ponto_Estrategico INTEGER PRIMARY KEY,
            Codigo_da_Regiao            INTEGER NOT NULL,
            FOREIGN KEY (Codigo_da_Regiao) REFERENCES REGIAO(Codigo_da_Regiao)
        );
        CREATE TABLE VEICULO (
            Codigo_do_Veiculo          INTEGER PRIMARY KEY,
            Numero_da_Placa_do_Veiculo TEXT NOT NULL
        );
        CREATE TABLE UTILIZACAO_VEICULO (
            Codigo_do_Veiculo  INTEGER NOT NULL,
            Data_de_Utilizacao TEXT NOT NULL,
            Codigo_do_Vendedor INTEGER NOT NULL,
            PRIMARY KEY (Codigo_do_Veiculo, Data_de_Utilizacao),
            FOREIGN KEY (Codigo_do_Veiculo)  REFERENCES VEICULO(Codigo_do_Veiculo),
            FOREIGN KEY (Codigo_do_Vendedor) REFERENCES VENDEDOR(Codigo_do_Vendedor)
        );
        CREATE TABLE CLIENTE (
            Codigo_do_Cliente INTEGER PRIMARY KEY,
            Nome_do_Cliente   TEXT NOT NULL
        );
        CREATE TABLE PRODUTO (
            Codigo_do_Produto          INTEGER PRIMARY KEY,
            Nome_do_Produto            TEXT NOT NULL,
            Indicador_de_Produto_Ativo INTEGER NOT NULL CHECK (Indicador_de_Produto_Ativo IN (0,1))
        );
        CREATE TABLE NOTA_FISCAL (
            Numero_da_Nota_Fiscal INTEGER PRIMARY KEY,
            Codigo_do_Cliente     INTEGER NOT NULL,
            Codigo_do_Vendedor    INTEGER NOT NULL,
            FOREIGN KEY (Codigo_do_Cliente)  REFERENCES CLIENTE(Codigo_do_Cliente),
            FOREIGN KEY (Codigo_do_Vendedor) REFERENCES VENDEDOR(Codigo_do_Vendedor)
        );
        CREATE TABLE ITEM_NOTA_FISCAL (
            Numero_da_Nota_Fiscal INTEGER NOT NULL,
            Numero_do_Item        INTEGER NOT NULL,
            Codigo_do_Produto     INTEGER NOT NULL,
            Quantidade_do_Produto INTEGER NOT NULL,
            PRIMARY KEY (Numero_da_Nota_Fiscal, Numero_do_Item),
            FOREIGN KEY (Numero_da_Nota_Fiscal) REFERENCES NOTA_FISCAL(Numero_da_Nota_Fiscal),
            FOREIGN KEY (Codigo_do_Produto)     REFERENCES PRODUTO(Codigo_do_Produto)
        );
    """)

    cur.executemany("INSERT INTO REGIAO VALUES (?,?)", [
        (1,"Norte"),(2,"Sul"),(3,"Leste"),(4,"Oeste"),
    ])
    cur.executemany("INSERT INTO VENDEDOR VALUES (?,?,?)", [
        (101,"Carlos Silva",1),
        (102,"Ana Souza",2),
        (103,"Pedro Lima",3),
        (104,"Julia Santos",4),
        (105,"Marcos Oliveira",1),
    ])
    cur.executemany("INSERT INTO PONTO_ESTRATEGICO VALUES (?,?)", [
        (1,1),(2,2),(3,3),(4,4),
    ])
    cur.executemany("INSERT INTO VEICULO VALUES (?,?)", [
        (1,"ABC-1234"),(2,"DEF-5678"),(3,"GHI-9012"),(4,"JKL-3456"),(5,"MNO-7890"),
    ])
    cur.executemany("INSERT INTO UTILIZACAO_VEICULO VALUES (?,?,?)", [
        (1,"2024-01-10",101),(2,"2024-01-11",102),(3,"2024-02-05",103),
        (4,"2024-02-20",104),(5,"2024-03-15",105),(1,"2024-03-18",101),
    ])
    cur.executemany("INSERT INTO CLIENTE VALUES (?,?)", [
        (1,"Empresa Alpha Ltda"),(2,"Comercio Beta S/A"),
        (3,"Distribuidora Gama"),(4,"Industria Delta ME"),
    ])
    cur.executemany("INSERT INTO PRODUTO VALUES (?,?,?)", [
        (1,"Notebook Pro",1),(2,"Mouse Ergonomico",1),(3,"Teclado Mecanico",1),
        (4,"Monitor 4K",1),(5,"Webcam HD",0),(6,"Headset Gamer",1),
        (7,"SSD 1TB",0),(8,"Impressora Laser",1),(9,"Roteador WiFi 6",1),
        (10,"Tablet Android",0),
    ])
    cur.executemany("INSERT INTO NOTA_FISCAL VALUES (?,?,?)", [
        (1001,1,101),(1002,2,102),(1003,3,103),(1004,1,104),(1005,4,101),
        (1006,2,103),(1007,3,102),(1008,4,105),(1009,1,101),(1010,2,104),
    ])
    cur.executemany("INSERT INTO ITEM_NOTA_FISCAL VALUES (?,?,?,?)", [
        (1001,1,1,2),(1001,2,2,5),(1002,1,3,3),(1002,2,4,1),
        (1003,1,1,4),(1003,2,6,2),(1004,1,8,1),(1004,2,9,3),
        (1005,1,2,10),(1005,2,3,4),(1006,1,1,1),(1006,2,4,2),
        (1007,1,6,5),(1007,2,8,2),(1008,1,9,6),(1008,2,2,8),
        (1009,1,1,3),(1009,2,3,7),(1010,1,4,4),(1010,2,6,3),
    ])
    conn.commit()
    conn.close()


def get_conn():
    return sqlite3.connect("faturamento.db")


COR_BG       = "#1E2533"
COR_PAINEL   = "#252D3D"
COR_CARD     = "#2E3A50"
COR_DESTAQUE = "#4A90D9"
COR_TEXTO    = "#E8EDF4"
COR_SUB      = "#8A9BB5"
COR_VERDE    = "#2ECC71"
COR_LARANJA  = "#E67E22"
COR_ROXO     = "#9B59B6"
COR_VERMELHO = "#E74C3C"
COR_AMARELO  = "#F1C40F"
FONTE_TITULO = ("Segoe UI", 14, "bold")
FONTE_BTN    = ("Segoe UI", 10, "bold")
FONTE_LABEL  = ("Segoe UI", 10)
FONTE_MONO   = ("Consolas", 10)

PALETTE = [COR_DESTAQUE, COR_VERDE, COR_LARANJA, COR_ROXO,
           "#5DADE2", "#1ABC9C", "#F39C12", "#8E44AD"]


class AplicacaoRAD:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Faturamento, Frota e Territorios")
        self.root.geometry("1100x750")
        self.root.configure(bg=COR_BG)
        self.root.resizable(True, True)

        self._montar_header()
        self._montar_notebook()

    def _montar_header(self):
        hdr = tk.Frame(self.root, bg=COR_DESTAQUE, height=56)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(
            hdr,
            text="  Sistema de Faturamento, Controle de Frota e Gestão de Territórios",
            font=("Segoe UI", 13, "bold"),
            bg=COR_DESTAQUE, fg="white", anchor="w"
        ).pack(side="left", fill="y", padx=10)

    def _montar_notebook(self):
        style = ttk.Style()
        style.theme_use("default")
        style.configure("TNotebook", background=COR_BG, borderwidth=0)
        style.configure("TNotebook.Tab",
                        background=COR_PAINEL, foreground=COR_SUB,
                        font=("Segoe UI", 10, "bold"), padding=[16, 8])
        style.map("TNotebook.Tab",
                  background=[("selected", COR_CARD)],
                  foreground=[("selected", COR_DESTAQUE)])

        nb = ttk.Notebook(self.root)
        nb.pack(fill="both", expand=True)

        self.aba_basica    = tk.Frame(nb, bg=COR_PAINEL)
        self.aba_media     = tk.Frame(nb, bg=COR_PAINEL)
        self.aba_graficos  = tk.Frame(nb, bg=COR_PAINEL)
        self.aba_cadastros = tk.Frame(nb, bg=COR_PAINEL)


        nb.add(self.aba_basica,    text="  Consultas Básicas  ")
        nb.add(self.aba_media,     text="  Consulta Média  ")
        nb.add(self.aba_graficos,  text="  Gráficos Avançados  ")
        nb.add(self.aba_cadastros, text="  Cadastros  ")

        self._montar_aba_basica()
        self._montar_aba_media()
        self._montar_aba_graficos()
        self._montar_aba_cadastros()

    def _montar_aba_basica(self):
        f = self.aba_basica

        card1 = tk.LabelFrame(f, text=" Catálogo Ativo ",
                               bg=COR_CARD, fg=COR_DESTAQUE,
                               font=FONTE_TITULO, bd=0,
                               highlightbackground=COR_DESTAQUE,
                               highlightthickness=1)
        card1.pack(fill="both", expand=True, padx=20, pady=(18,8))

        tk.Label(card1, text="Produtos com Indicador de Produto Ativo = 1",
                 bg=COR_CARD, fg=COR_SUB, font=FONTE_LABEL
                 ).pack(anchor="w", padx=14, pady=(8,4))

        tk.Button(card1, text="Executar Consulta",
                  bg=COR_DESTAQUE, fg="white", font=FONTE_BTN,
                  relief="flat", cursor="hand2", padx=16, pady=6,
                  command=self.executar_catalogo_ativo
                  ).pack(anchor="w", padx=14, pady=4)

        self.txt_catalogo = self._criar_textbox(card1)

        card2 = tk.LabelFrame(f, text=" Inventário de Frota ",
                               bg=COR_CARD, fg=COR_VERDE,
                               font=FONTE_TITULO, bd=0,
                               highlightbackground=COR_VERDE,
                               highlightthickness=1)
        card2.pack(fill="both", expand=True, padx=20, pady=(8,18))

        tk.Label(card2, text="Placas de todos os veículos cadastrados no sistema",
                 bg=COR_CARD, fg=COR_SUB, font=FONTE_LABEL
                 ).pack(anchor="w", padx=14, pady=(8,4))

        tk.Button(card2, text="Executar Consulta",
                  bg=COR_VERDE, fg="white", font=FONTE_BTN,
                  relief="flat", cursor="hand2", padx=16, pady=6,
                  command=self.executar_inventario_frota
                  ).pack(anchor="w", padx=14, pady=4)

        self.txt_frota = self._criar_textbox(card2)

    def executar_catalogo_ativo(self):
        conn = get_conn(); cur = conn.cursor()
        cur.execute("""
            SELECT Codigo_do_Produto, Nome_do_Produto
            FROM PRODUTO WHERE Indicador_de_Produto_Ativo = 1
            ORDER BY Codigo_do_Produto
        """)
        rows = cur.fetchall(); conn.close()
        self.txt_catalogo.config(state="normal")
        self.txt_catalogo.delete("1.0","end")
        self.txt_catalogo.insert("end", f"{'Codigo':<10}{'Nome do Produto'}\n{'─'*40}\n")
        for cod, nome in rows:
            self.txt_catalogo.insert("end", f"{cod:<10}{nome}\n")
        self.txt_catalogo.insert("end", f"\n  Total de produtos ativos: {len(rows)}")
        self.txt_catalogo.config(state="disabled")

    def executar_inventario_frota(self):
        conn = get_conn(); cur = conn.cursor()
        cur.execute("""
            SELECT Codigo_do_Veiculo, Numero_da_Placa_do_Veiculo
            FROM VEICULO ORDER BY Codigo_do_Veiculo
        """)
        rows = cur.fetchall(); conn.close()
        self.txt_frota.config(state="normal")
        self.txt_frota.delete("1.0","end")
        self.txt_frota.insert("end", f"{'Veiculo':<12}{'Placa'}\n{'─'*28}\n")
        for cod, placa in rows:
            self.txt_frota.insert("end", f"#{cod:<11}{placa}\n")
        self.txt_frota.insert("end", f"\n  Total de veiculos: {len(rows)}")
        self.txt_frota.config(state="disabled")

    def _montar_aba_media(self):
        f = self.aba_media
        card = tk.LabelFrame(f, text=" Histórico do Cliente ",
                              bg=COR_CARD, fg=COR_LARANJA,
                              font=FONTE_TITULO, bd=0,
                              highlightbackground=COR_LARANJA,
                              highlightthickness=1)
        card.pack(fill="both", expand=True, padx=20, pady=20)

        tk.Label(card, text="Informe o nome do cliente para ver os vendedores que o atenderam:",
                 bg=COR_CARD, fg=COR_SUB, font=FONTE_LABEL
                 ).pack(anchor="w", padx=14, pady=(12,4))

        linha = tk.Frame(card, bg=COR_CARD)
        linha.pack(anchor="w", padx=14, pady=4)

        self.entry_cliente = tk.Entry(linha, font=FONTE_LABEL,
                                      bg=COR_BG, fg=COR_TEXTO,
                                      insertbackground=COR_TEXTO,
                                      relief="flat", width=34,
                                      highlightthickness=1,
                                      highlightbackground=COR_LARANJA,
                                      highlightcolor=COR_LARANJA)
        self.entry_cliente.insert(0, "Empresa Alpha Ltda")
        self.entry_cliente.pack(side="left", ipady=6, padx=(0,10))

        tk.Button(linha, text="Buscar",
                  bg=COR_LARANJA, fg="white", font=FONTE_BTN,
                  relief="flat", cursor="hand2", padx=16, pady=4,
                  command=self.executar_historico_cliente
                  ).pack(side="left")

        tk.Label(card,
                 text="Dica: consulte a aba Cadastros para ver os clientes disponiveis",
                 bg=COR_CARD, fg=COR_SUB, font=("Segoe UI", 8)
                 ).pack(anchor="w", padx=14, pady=(2,8))

        self.txt_historico = self._criar_textbox(card, height=14)

    def executar_historico_cliente(self):
        nome = self.entry_cliente.get().strip()
        if not nome:
            messagebox.showwarning("Aviso", "Digite o nome do cliente.")
            return
        conn = get_conn(); cur = conn.cursor()
        cur.execute("""
            SELECT DISTINCT V.Codigo_do_Vendedor, V.Nome_do_Vendedor
            FROM NOTA_FISCAL NF
            JOIN CLIENTE C  ON NF.Codigo_do_Cliente  = C.Codigo_do_Cliente
            JOIN VENDEDOR V ON NF.Codigo_do_Vendedor = V.Codigo_do_Vendedor
            WHERE C.Nome_do_Cliente = ?
            ORDER BY V.Codigo_do_Vendedor
        """, (nome,))
        rows = cur.fetchall(); conn.close()
        self.txt_historico.config(state="normal")
        self.txt_historico.delete("1.0","end")
        if not rows:
            self.txt_historico.insert("end", f"  Nenhum resultado para: '{nome}'")
        else:
            self.txt_historico.insert("end",
                f"  Cliente: {nome}\n  {'─'*40}\n"
                f"  Vendedores que atenderam este cliente:\n\n"
                f"  {'Codigo':<12}{'Nome do Vendedor'}\n  {'─'*36}\n")
            for cod, nome_v in rows:
                self.txt_historico.insert("end", f"  {cod:<12}{nome_v}\n")
            self.txt_historico.insert("end", f"\n  Total: {len(rows)} vendedor(es)")
        self.txt_historico.config(state="disabled")

    def _montar_aba_graficos(self):
        f = self.aba_graficos
        barra = tk.Frame(f, bg=COR_PAINEL)
        barra.pack(fill="x", padx=20, pady=12)

        btn_style = dict(font=FONTE_BTN, relief="flat", cursor="hand2", padx=14, pady=7)

        tk.Button(barra, text="Top Produtos",
                  bg=COR_DESTAQUE, fg="white",
                  command=self.grafico_top_produtos, **btn_style
                  ).pack(side="left", padx=(0,8))
        tk.Button(barra, text="Desempenho Regional",
                  bg=COR_ROXO, fg="white",
                  command=self.grafico_desempenho_regional, **btn_style
                  ).pack(side="left", padx=(0,8))
        tk.Button(barra, text="Ativos vs Inativos",
                  bg=COR_VERDE, fg="white",
                  command=self.grafico_ativos_inativos, **btn_style
                  ).pack(side="left", padx=(0,8))
        tk.Button(barra, text="Uso de Veículos",
                  bg=COR_LARANJA, fg="white",
                  command=self.grafico_uso_veiculos, **btn_style
                  ).pack(side="left")

        self.frame_grafico = tk.Frame(f, bg=COR_CARD,
                                       highlightbackground=COR_DESTAQUE,
                                       highlightthickness=1)
        self.frame_grafico.pack(fill="both", expand=True, padx=20, pady=(0,16))
        self.canvas_widget = None
        tk.Label(self.frame_grafico,
                 text="Clique em um botão acima para gerar o gráfico",
                 bg=COR_CARD, fg=COR_SUB, font=("Segoe UI", 12)
                 ).pack(expand=True)

    def _limpar_frame_grafico(self):
        for w in self.frame_grafico.winfo_children():
            w.destroy()

    def _exibir_figura(self, fig):
        self._limpar_frame_grafico()
        fig.patch.set_facecolor(COR_CARD)
        canvas = FigureCanvasTkAgg(fig, master=self.frame_grafico)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        self.canvas_widget = canvas

    def grafico_top_produtos(self):
        conn = get_conn(); cur = conn.cursor()
        cur.execute("""
            SELECT P.Nome_do_Produto, SUM(I.Quantidade_do_Produto) AS Total
            FROM ITEM_NOTA_FISCAL I
            JOIN PRODUTO P ON I.Codigo_do_Produto = P.Codigo_do_Produto
            GROUP BY I.Codigo_do_Produto ORDER BY Total DESC
        """)
        rows = cur.fetchall(); conn.close()
        nomes = [r[0] for r in rows]; totais = [r[1] for r in rows]
        fig, ax = plt.subplots(figsize=(9,4.5))
        ax.set_facecolor(COR_CARD)
        bars = ax.barh(nomes, totais, color=PALETTE[:len(nomes)], edgecolor="none")
        for bar, val in zip(bars, totais):
            ax.text(bar.get_width()+0.2, bar.get_y()+bar.get_height()/2,
                    str(val), va="center", ha="left", fontsize=9,
                    color=COR_TEXTO, fontweight="bold")
        ax.set_xlabel("Quantidade Total Vendida", color=COR_SUB, fontsize=9)
        ax.set_title("Top Produtos — Quantidade Total Vendida",
                     color=COR_TEXTO, fontsize=12, fontweight="bold", pad=10)
        ax.tick_params(colors=COR_TEXTO, labelsize=8)
        ax.spines[["top","right","left"]].set_visible(False)
        ax.spines["bottom"].set_color(COR_SUB)
        ax.set_xlim(0, max(totais)*1.18)
        ax.invert_yaxis()
        fig.tight_layout()
        self._exibir_figura(fig)

    def grafico_desempenho_regional(self):
        conn = get_conn(); cur = conn.cursor()
        cur.execute("""
            SELECT R.Nome_da_Regiao, COUNT(NF.Numero_da_Nota_Fiscal) AS Qtd
            FROM NOTA_FISCAL NF
            JOIN VENDEDOR V ON NF.Codigo_do_Vendedor = V.Codigo_do_Vendedor
            JOIN REGIAO R   ON V.Codigo_da_Regiao_do_Vendedor = R.Codigo_da_Regiao
            GROUP BY R.Codigo_da_Regiao ORDER BY Qtd DESC
        """)
        rows = cur.fetchall(); conn.close()
        regioes = [r[0] for r in rows]; qtds = [r[1] for r in rows]
        cores = [COR_DESTAQUE, COR_VERDE, COR_LARANJA, COR_ROXO]
        fig, ax = plt.subplots(figsize=(5.5,5))
        ax.set_facecolor(COR_CARD)
        wedges, texts, autotexts = ax.pie(
            qtds, labels=regioes, colors=cores[:len(regioes)],
            explode=[0.04]*len(regioes), autopct="%1.0f%%", startangle=140,
            textprops={"color": COR_TEXTO, "fontsize": 10},
            wedgeprops={"linewidth": 2, "edgecolor": COR_CARD}
        )
        for at in autotexts:
            at.set_fontsize(9); at.set_fontweight("bold"); at.set_color("white")
        ax.set_title("Notas Fiscais por Região",
                     color=COR_TEXTO, fontsize=12, fontweight="bold", pad=12)
        fig.tight_layout()
        self._exibir_figura(fig)

    def grafico_ativos_inativos(self):
        conn = get_conn(); cur = conn.cursor()
        cur.execute("""
            SELECT
                SUM(CASE WHEN Indicador_de_Produto_Ativo=1 THEN 1 ELSE 0 END),
                SUM(CASE WHEN Indicador_de_Produto_Ativo=0 THEN 1 ELSE 0 END)
            FROM PRODUTO
        """)
        ativos, inativos = cur.fetchone(); conn.close()
        fig, ax = plt.subplots(figsize=(5,4))
        ax.set_facecolor(COR_CARD)
        cats = ["Ativos","Inativos"]; vals = [ativos, inativos]
        brs = ax.bar(cats, vals, color=[COR_VERDE, COR_VERMELHO], width=0.4, edgecolor="none")
        for br in brs:
            ax.text(br.get_x()+br.get_width()/2, br.get_height()+0.1,
                    str(int(br.get_height())), ha="center", va="bottom",
                    fontsize=16, fontweight="bold", color=COR_TEXTO)
        ax.set_title("Catalogo — Produtos Ativos vs Inativos",
                     color=COR_TEXTO, fontsize=12, fontweight="bold", pad=10)
        ax.set_ylabel("Quantidade", color=COR_SUB, fontsize=9)
        ax.tick_params(colors=COR_TEXTO, labelsize=10)
        ax.spines[["top","right"]].set_visible(False)
        ax.spines[["left","bottom"]].set_color(COR_SUB)
        ax.set_ylim(0, max(vals)+3)
        fig.tight_layout()
        self._exibir_figura(fig)

    def grafico_uso_veiculos(self):
        conn = get_conn(); cur = conn.cursor()
        cur.execute("""
            SELECT SUBSTR(Data_de_Utilizacao,1,7) AS Mes, COUNT(*) AS Usos
            FROM UTILIZACAO_VEICULO GROUP BY Mes ORDER BY Mes
        """)
        rows = cur.fetchall(); conn.close()
        meses = [r[0] for r in rows]; usos = [r[1] for r in rows]
        fig, ax = plt.subplots(figsize=(7,4))
        ax.set_facecolor(COR_CARD)
        ax.plot(meses, usos, color=COR_LARANJA, linewidth=2.5,
                marker="o", markersize=9, markerfacecolor=COR_CARD,
                markeredgecolor=COR_LARANJA, markeredgewidth=2.5)
        ax.fill_between(range(len(meses)), usos, alpha=0.15, color=COR_LARANJA)
        for i, (m, u) in enumerate(zip(meses, usos)):
            ax.text(i, u+0.06, str(u), ha="center", va="bottom",
                    fontsize=11, fontweight="bold", color=COR_TEXTO)
        ax.set_xticks(range(len(meses))); ax.set_xticklabels(meses)
        ax.set_title("Utilização de Veículos por Mês",
                     color=COR_TEXTO, fontsize=12, fontweight="bold", pad=10)
        ax.set_ylabel("Número de Utilizações", color=COR_SUB, fontsize=9)
        ax.set_xlabel("Mês", color=COR_SUB, fontsize=9)
        ax.tick_params(colors=COR_TEXTO, labelsize=9)
        ax.spines[["top","right"]].set_visible(False)
        ax.spines[["left","bottom"]].set_color(COR_SUB)
        ax.set_ylim(0, max(usos)+1)
        fig.tight_layout()
        self._exibir_figura(fig)

    def _montar_aba_cadastros(self):
        f = self.aba_cadastros

        # divide em dois lados
        lado_esq = tk.Frame(f, bg=COR_PAINEL)
        lado_esq.pack(side="left", fill="both", expand=True, padx=(20,8), pady=20)

        lado_dir = tk.Frame(f, bg=COR_PAINEL)
        lado_dir.pack(side="left", fill="both", expand=True, padx=(8,20), pady=20)

        # ── CADASTRO DE CLIENTE ──
        card_cli = tk.LabelFrame(lado_esq, text=" Cadastrar Cliente ",
                                  bg=COR_CARD, fg=COR_DESTAQUE,
                                  font=FONTE_TITULO, bd=0,
                                  highlightbackground=COR_DESTAQUE,
                                  highlightthickness=1)
        card_cli.pack(fill="both", expand=True)

        tk.Label(card_cli, text="Nome do Cliente:", bg=COR_CARD,
                 fg=COR_SUB, font=FONTE_LABEL).pack(anchor="w", padx=14, pady=(14,2))

        self.entry_nome_cliente = tk.Entry(card_cli, font=FONTE_LABEL,
                                           bg=COR_BG, fg=COR_TEXTO,
                                           insertbackground=COR_TEXTO,
                                           relief="flat", width=30,
                                           highlightthickness=1,
                                           highlightbackground=COR_DESTAQUE,
                                           highlightcolor=COR_DESTAQUE)
        self.entry_nome_cliente.pack(anchor="w", padx=14, ipady=6, pady=(0,10))

        tk.Button(card_cli, text="Salvar Cliente",
                  bg=COR_DESTAQUE, fg="white", font=FONTE_BTN,
                  relief="flat", cursor="hand2", padx=16, pady=6,
                  command=self.salvar_cliente
                  ).pack(anchor="w", padx=14, pady=(0,10))

        # lista de clientes
        tk.Label(card_cli, text="Clientes cadastrados:",
                 bg=COR_CARD, fg=COR_SUB, font=FONTE_LABEL
                 ).pack(anchor="w", padx=14, pady=(8,2))

        self.txt_lista_clientes = self._criar_textbox(card_cli, height=10)

        tk.Button(card_cli, text="Atualizar Lista",
                  bg=COR_PAINEL, fg=COR_TEXTO, font=("Segoe UI", 9),
                  relief="flat", cursor="hand2", padx=12, pady=4,
                  command=self.listar_clientes
                  ).pack(anchor="w", padx=14, pady=(0,14))

        # CADASTRO DE VENDEDOR 
        card_vend = tk.LabelFrame(lado_dir, text=" Cadastrar Vendedor ",
                                   bg=COR_CARD, fg=COR_AMARELO,
                                   font=FONTE_TITULO, bd=0,
                                   highlightbackground=COR_AMARELO,
                                   highlightthickness=1)
        card_vend.pack(fill="both", expand=True)

        tk.Label(card_vend, text="Nome do Vendedor:", bg=COR_CARD,
                 fg=COR_SUB, font=FONTE_LABEL).pack(anchor="w", padx=14, pady=(14,2))

        self.entry_nome_vendedor = tk.Entry(card_vend, font=FONTE_LABEL,
                                            bg=COR_BG, fg=COR_TEXTO,
                                            insertbackground=COR_TEXTO,
                                            relief="flat", width=30,
                                            highlightthickness=1,
                                            highlightbackground=COR_AMARELO,
                                            highlightcolor=COR_AMARELO)
        self.entry_nome_vendedor.pack(anchor="w", padx=14, ipady=6, pady=(0,10))

        tk.Label(card_vend, text="Região:", bg=COR_CARD,
                 fg=COR_SUB, font=FONTE_LABEL).pack(anchor="w", padx=14, pady=(0,2))

        self.combo_regiao = ttk.Combobox(card_vend, font=FONTE_LABEL,
                                          state="readonly", width=28)
        self.combo_regiao.pack(anchor="w", padx=14, pady=(0,10))
        self._carregar_regioes()

        tk.Button(card_vend, text="Salvar Vendedor",
                  bg=COR_AMARELO, fg=COR_BG, font=FONTE_BTN,
                  relief="flat", cursor="hand2", padx=16, pady=6,
                  command=self.salvar_vendedor
                  ).pack(anchor="w", padx=14, pady=(0,10))

        # lista de vendedores
        tk.Label(card_vend, text="Vendedores cadastrados:",
                 bg=COR_CARD, fg=COR_SUB, font=FONTE_LABEL
                 ).pack(anchor="w", padx=14, pady=(8,2))

        self.txt_lista_vendedores = self._criar_textbox(card_vend, height=10)

        tk.Button(card_vend, text="Atualizar Lista",
                  bg=COR_PAINEL, fg=COR_TEXTO, font=("Segoe UI", 9),
                  relief="flat", cursor="hand2", padx=12, pady=4,
                  command=self.listar_vendedores
                  ).pack(anchor="w", padx=14, pady=(0,14))

        # carrega listas ao abrir
        self.listar_clientes()
        self.listar_vendedores()

    def _carregar_regioes(self):
        conn = get_conn(); cur = conn.cursor()
        cur.execute("SELECT Codigo_da_Regiao, Nome_da_Regiao FROM REGIAO ORDER BY Codigo_da_Regiao")
        self.regioes = cur.fetchall(); conn.close()
        self.combo_regiao["values"] = [f"{r[0]} - {r[1]}" for r in self.regioes]
        if self.regioes:
            self.combo_regiao.current(0)

    def salvar_cliente(self):
        nome = self.entry_nome_cliente.get().strip()
        if not nome:
            messagebox.showwarning("Aviso", "Digite o nome do cliente.")
            return
        conn = get_conn(); cur = conn.cursor()
        cur.execute("SELECT MAX(Codigo_do_Cliente) FROM CLIENTE")
        ultimo = cur.fetchone()[0] or 0
        novo_codigo = ultimo + 1
        try:
            cur.execute("INSERT INTO CLIENTE VALUES (?,?)", (novo_codigo, nome))
            conn.commit()
            messagebox.showinfo("Sucesso", f"Cliente '{nome}' cadastrado com código {novo_codigo}!")
            self.entry_nome_cliente.delete(0, "end")
            self.listar_clientes()
        except Exception as e:
            messagebox.showerror("Erro", str(e))
        finally:
            conn.close()

    def salvar_vendedor(self):
        nome = self.entry_nome_vendedor.get().strip()
        if not nome:
            messagebox.showwarning("Aviso", "Digite o nome do vendedor.")
            return
        idx = self.combo_regiao.current()
        if idx < 0:
            messagebox.showwarning("Aviso", "Selecione uma região.")
            return
        codigo_regiao = self.regioes[idx][0]
        conn = get_conn(); cur = conn.cursor()
        cur.execute("SELECT MAX(Codigo_do_Vendedor) FROM VENDEDOR")
        ultimo = cur.fetchone()[0] or 100
        novo_codigo = ultimo + 1
        try:
            cur.execute("INSERT INTO VENDEDOR VALUES (?,?,?)",
                        (novo_codigo, nome, codigo_regiao))
            conn.commit()
            messagebox.showinfo("Sucesso", f"Vendedor '{nome}' cadastrado com código {novo_codigo}!")
            self.entry_nome_vendedor.delete(0, "end")
            self.listar_vendedores()
        except Exception as e:
            messagebox.showerror("Erro", str(e))
        finally:
            conn.close()

    def listar_clientes(self):
        conn = get_conn(); cur = conn.cursor()
        cur.execute("SELECT Codigo_do_Cliente, Nome_do_Cliente FROM CLIENTE ORDER BY Codigo_do_Cliente")
        rows = cur.fetchall(); conn.close()
        self.txt_lista_clientes.config(state="normal")
        self.txt_lista_clientes.delete("1.0","end")
        self.txt_lista_clientes.insert("end", f"{'Cod':<8}{'Nome'}\n{'─'*36}\n")
        for cod, nome in rows:
            self.txt_lista_clientes.insert("end", f"{cod:<8}{nome}\n")
        self.txt_lista_clientes.insert("end", f"\n  Total: {len(rows)} cliente(s)")
        self.txt_lista_clientes.config(state="disabled")

    def listar_vendedores(self):
        conn = get_conn(); cur = conn.cursor()
        cur.execute("""
            SELECT V.Codigo_do_Vendedor, V.Nome_do_Vendedor, R.Nome_da_Regiao
            FROM VENDEDOR V
            JOIN REGIAO R ON V.Codigo_da_Regiao_do_Vendedor = R.Codigo_da_Regiao
            ORDER BY V.Codigo_do_Vendedor
        """)
        rows = cur.fetchall(); conn.close()
        self.txt_lista_vendedores.config(state="normal")
        self.txt_lista_vendedores.delete("1.0","end")
        self.txt_lista_vendedores.insert("end", f"{'Cod':<8}{'Nome':<20}{'Regiao'}\n{'─'*42}\n")
        for cod, nome, reg in rows:
            self.txt_lista_vendedores.insert("end", f"{cod:<8}{nome:<20}{reg}\n")
        self.txt_lista_vendedores.insert("end", f"\n  Total: {len(rows)} vendedor(es)")
        self.txt_lista_vendedores.config(state="disabled")

    def _criar_textbox(self, parent, height=7):
        frame = tk.Frame(parent, bg=COR_BG,
                         highlightbackground=COR_SUB,
                         highlightthickness=1)
        frame.pack(fill="both", expand=True, padx=14, pady=(4,4))
        sb = tk.Scrollbar(frame)
        sb.pack(side="right", fill="y")
        txt = tk.Text(frame, height=height, bg=COR_BG, fg=COR_TEXTO,
                      font=FONTE_MONO, relief="flat",
                      yscrollcommand=sb.set, state="disabled",
                      padx=10, pady=8, wrap="none")
        txt.pack(fill="both", expand=True)
        sb.config(command=txt.yview)
        return txt
    
if __name__ == "__main__":
    iniciar_banco()
    root = tk.Tk()
    app  = AplicacaoRAD(root)
    root.mainloop()
