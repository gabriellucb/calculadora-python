import tkinter as tk

CORES = {
    # Janela e Visor
    "fundo":       "#0f0f0f",
    "borda":       "#2a2a2a",
    "visor_fundo": "#1A1818",
    "visor_texto": "#e8e8e8",
    "visor_eq":    "#666666",
    
    # Teclado: Números
    "num_fundo":   "#1e1e1e",
    "num_ativo":   "#2a2a2a",
    "num_texto":   "#d4d4d4",
    
    # Teclado: Operadores
    "op_fundo":    "#1a1a1a",
    "op_ativo":    "#252525",
    "op_texto":    "#c8a96e",
    
    # Teclado: Botão Igual
    "igual_fundo": "#c8a96e",
    "igual_ativo": "#d4b87a",
    "igual_texto": "#0f0f0f",
    
    # Teclado: Limpar (C)
    "limpar_fundo": "#1e1e1e",
    "limpar_texto": "#e05252",
    
    # Teclado: Parênteses
    "paren_fundo":  "#1a1a1a",
    "paren_texto":  "#7ab8d4",
    
    # Teclado: Funções
    "func_fundo":   "#1a1a1a",
    "func_texto":   "#a8d4a8",

    # Painel de Histórico
    "hist_fundo":   "#141414",
    "hist_item":    "#1c1c1c",
    "hist_eq":      "#888888",
    "hist_res":     "#c8a96e",
    "hist_borda":   "#2a2a2a",
}

class Janela_Calculadora(tk.Tk):
    """
    Representa a Interface Gráfica da calculadora.
    
    Herda de tk.Tk para criar a janela principal. Responsável apenas pela 
    apresentação visual e captura de eventos de mouse e teclado, delegando 
    os cálculos matemáticos para o Controller.
    """

    def __init__(self):
        """
        Inicializa a janela principal, define as configurações de geometria,
        cores e instancia os blocos visuais (Display e Teclado).
        """
        super().__init__() 

        self.title("Calculadora")
        self.configure(bg=CORES["fundo"])
        self.geometry("350x550")
        self.resizable(False, False)      

        try:
            icone_img = tk.PhotoImage(file="assets/icone.png")
            self.iconphoto(False, icone_img)
        except Exception:
            pass

        self.historico_visivel: bool = False
        self.comando_igual = None
        self.comando_historico = None
        self.comando_limpar_historico = None
        self.reiniciar_visor: bool = False

        self.construir_display()
        self.construir_teclado()
        self.construir_painel_historico()
        self.configurar_teclado_fisico()

    def construir_display(self) -> None:
        """
        Monta a área superior da interface (Visor).
        
        Cria o frame principal do visor e adiciona duas linhas de texto:
        uma para a equação secundária (menor) e outra para o resultado atual (maior).
        Também adiciona o botão flutuante para acessar o histórico.
        """
        # Frame do Display
        self.frame_display = tk.Frame(
            self, 
            bg=CORES["visor_fundo"],
            highlightbackground=CORES["borda"], 
            highlightthickness=1
        )
        self.frame_display.pack(fill="x", padx=12, pady=12)

        # Texto da Equação
        self.label_equacao = tk.Label(
            self.frame_display,
            text="",
            bg=CORES["visor_fundo"],
            fg=CORES["visor_eq"],    
            font=("Courier New", 13), 
            anchor="e"
        )
        self.label_equacao.pack(fill="x", padx=14, pady=(6, 0))

        # Texto do Resultado
        self.label_resultado = tk.Label(
            self.frame_display, 
            text="0", 
            bg=CORES["visor_fundo"], 
            fg=CORES["visor_texto"],
            font=("Courier New", 32, "bold"), 
            anchor="e"
        )
        self.label_resultado.pack(fill="x", padx=14, pady=(0, 6))

        # Botão do Histórico
        self.bt_historico = tk.Button(
            self.frame_display,
            text="🕒", 
            bg=CORES["visor_fundo"],     
            fg=CORES["visor_eq"],         
            relief="flat",
            bd=0,         
            highlightthickness=0,
            font=("Courier New", 14),
            cursor="hand2", 
            activebackground=CORES["visor_fundo"], 
            activeforeground=CORES["visor_texto"],
            command=self.alternar_historico
        )
        self.bt_historico.place(x=10, y=10)

    def construir_painel_historico(self) -> None:
        """
        Cria o painel de histórico como uma janela independente,
        inicialmente oculto. É exibido/ocultado pelo botão 🕒.
        """
        self.janela_historico = tk.Toplevel(self)
        self.janela_historico.title("Histórico")
        self.janela_historico.configure(bg=CORES["hist_fundo"])
        self.janela_historico.geometry("280x400")
        self.janela_historico.resizable(False, False)
        self.janela_historico.withdraw()

        # Botão X apenas esconde a janela em vez de destruí-la.
        self.janela_historico.protocol("WM_DELETE_WINDOW", self._fechar_historico)

        self.janela_historico.transient(self)

        frame_cabecalho = tk.Frame(self.janela_historico, bg=CORES["hist_fundo"])
        frame_cabecalho.pack(fill="x", padx=10, pady=(10, 6))

        tk.Label(
            frame_cabecalho,
            text="Histórico",
            bg=CORES["hist_fundo"],
            fg=CORES["visor_texto"],
            font=("Courier New", 13, "bold"),
            anchor="w"
        ).pack(side="left")

        tk.Button(
            frame_cabecalho,
            text="Limpar",
            bg=CORES["hist_fundo"],
            fg=CORES["limpar_texto"],
            relief="flat",
            bd=0,
            highlightthickness=0,
            font=("Courier New", 10),
            cursor="hand2",
            activebackground=CORES["hist_fundo"],
            activeforeground=CORES["visor_texto"],
            command=self._limpar_historico
        ).pack(side="right")

        # Separador
        tk.Frame(
            self.janela_historico,
            bg=CORES["hist_borda"],
            height=1
        ).pack(fill="x", padx=10)

        # Frame scrollável do histórico
        frame_externo = tk.Frame(self.janela_historico, bg=CORES["hist_fundo"])
        frame_externo.pack(fill="both", expand=True, padx=10, pady=8)

        self.canvas_historico = tk.Canvas(
            frame_externo,
            bg=CORES["hist_fundo"],
            highlightthickness=0
        )

        scrollbar = tk.Scrollbar(
            frame_externo,
            orient="vertical",
            command=self.canvas_historico.yview
        )

        self.frame_itens_historico = tk.Frame(
            self.canvas_historico,
            bg=CORES["hist_fundo"]
        )

        self.canvas_window = self.canvas_historico.create_window(
            (0, 0),
            window=self.frame_itens_historico,
            anchor="nw"
        )

        self.frame_itens_historico.bind(
            "<Configure>",
            lambda e: self.canvas_historico.configure(
                scrollregion=self.canvas_historico.bbox("all")
            )
        )

        self.canvas_historico.bind(
            "<Configure>",
            lambda e: self.canvas_historico.itemconfig(
                self.canvas_window,
                width=e.width
            )
        )

        self.canvas_historico.configure(
            yscrollcommand=scrollbar.set
        )

        def _scroll(e):
            if e.num == 4:
                self.canvas_historico.yview_scroll(-1, "units")
            elif e.num == 5:
                self.canvas_historico.yview_scroll(1, "units")
            elif e.delta:
                self.canvas_historico.yview_scroll(int(-1 * (e.delta / 120)), "units")

        for evento in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.canvas_historico.bind(evento, _scroll)
            self.frame_itens_historico.bind(evento, _scroll)

        self._scroll_historico = _scroll

        self.canvas_historico.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.label_vazio = tk.Label(
            self.frame_itens_historico,
            text="Nenhum cálculo ainda.",
            bg=CORES["hist_fundo"],
            fg=CORES["hist_eq"],
            font=("Courier New", 11),
        )
        self.label_vazio.pack(pady=20)

    def _fechar_historico(self) -> None:
        """
        Chamado pelo botão X. Apenas esconde a janela em vez de
        destruí-la, mantendo o estado e evitando erro em chamadas futuras.
        """
        self.janela_historico.withdraw()
        self.historico_visivel = False

    def _limpar_historico(self) -> None:
        """
        Limpa o histórico completo: apaga os itens visuais do painel
        e notifica o Controller para esvaziar a lista interna da sessão.
        """
        if self.comando_limpar_historico:
            self.comando_limpar_historico()
        self._limpar_historico_visual()

    def _limpar_historico_visual(self) -> None:
        """Remove todos os itens exibidos no painel de histórico, sem tocar no Controller."""
        for widget in self.frame_itens_historico.winfo_children():
            widget.destroy()
        self.label_vazio = tk.Label(
            self.frame_itens_historico,
            text="Nenhum cálculo ainda.",
            bg=CORES["hist_fundo"],
            fg=CORES["hist_eq"],
            font=("Courier New", 11),
        )
        self.label_vazio.pack(pady=20)

    def _adicionar_item_historico(self, expressao: str, resultado: str) -> None:
        """
        Adiciona um novo item ao painel de histórico.
        Propaga o binding de scroll do mouse para os widgets filhos criados
        dinamicamente, garantindo que o scroll funcione sobre qualquer parte do painel.

        Args:
            expressao (str): A expressão calculada (ex: "5+5").
            resultado (str): O resultado obtido (ex: "10").
        """
        if self.label_vazio and self.label_vazio.winfo_exists():
            self.label_vazio.destroy()
            self.label_vazio = None

        item = tk.Frame(
            self.frame_itens_historico,
            bg=CORES["hist_item"],
            highlightbackground=CORES["hist_borda"],
            highlightthickness=1
        )
        item.pack(fill="x", pady=3, padx=2)

        label_eq = tk.Label(
            item,
            text=expressao,
            bg=CORES["hist_item"],
            fg=CORES["hist_eq"],
            font=("Courier New", 10),
            anchor="e"
        )
        label_eq.pack(fill="x", padx=8, pady=(5, 0))

        label_res = tk.Label(
            item,
            text=resultado,
            bg=CORES["hist_item"],
            fg=CORES["hist_res"],
            font=("Courier New", 14, "bold"),
            anchor="e"
        )
        label_res.pack(fill="x", padx=8, pady=(0, 5))

        for widget in (item, label_eq, label_res):
            for evento in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                widget.bind(evento, self._scroll_historico)

    def alternar_historico(self) -> None:
        """
        Exibe ou oculta o painel de histórico ao lado da janela principal.
        Atualiza o conteúdo com os cálculos mais recentes antes de exibir.
        """
        if self.historico_visivel:
            self.janela_historico.withdraw()
            self.historico_visivel = False
        else:
            x = self.winfo_x() + self.winfo_width() + 8
            y = self.winfo_y()
            self.janela_historico.geometry(f"280x400+{x}+{y}")

            if self.comando_historico:
                historico = self.comando_historico()
                self._limpar_historico_visual()
                for expressao, resultado in historico:
                    self._adicionar_item_historico(expressao, resultado)

            self.janela_historico.deiconify()
            self.historico_visivel = True

    def construir_teclado(self) -> None:
        """
        Constrói a grade de botões da calculadora.
        
        Utiliza uma matriz como mapa estrutural para iterar
        e instanciar cada botão, calculando as suas posições (coluna, linha e expansão).
        """
        self.frame_teclado = tk.Frame(self, bg=CORES["fundo"])
        self.frame_teclado.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        grade = [
        [("C", "clear", 1), ("(", "paren", 1), (")", "paren", 1), ("2nd", "fn", 1)],

        [("√", "fn", 1), ("ⁿ√", "fn", 1), ("^", "op", 1), ("/", "op", 1)],

        [("7", "num", 1), ("8", "num", 1), ("9", "num", 1), ("x", "op", 1)],

        [("4", "num", 1), ("5", "num", 1), ("6", "num", 1), ("-", "op", 1)],

        [("1", "num", 1), ("2", "num", 1), ("3", "num", 1), ("+", "op", 1)],

        [("0", "num", 2), (".", "num", 1), ("=", "igual", 1)]
        ]

        for linha_idx, linha in enumerate(grade):
            coluna_atual = 0
            for item in linha:
                texto, tipo, colspan = item
                if texto is None:
                    coluna_atual += colspan
                    continue
                
                bt = self.criar_botao(texto, tipo)
                bt.grid(row=linha_idx, column=coluna_atual, columnspan=colspan, padx=3, pady=3, sticky="nsew")
                coluna_atual += colspan

        for i in range(4):
            self.frame_teclado.grid_columnconfigure(i, weight=1)
        for i in range(6):
            self.frame_teclado.grid_rowconfigure(i, weight=1)

    def criar_botao(self, texto: str, tipo: str) -> tk.Button:
        """
        Faz os botões. Instancia e configura visualmente um botão individual.
        
        Aplica as cores apropriadas baseadas no 'tipo' especificado e adiciona 
        eventos (bindings) para simular o efeito do mouse passando por cima.

        Args:
            texto (str): O caractere ou string que será exibido no botão (ex: "7", "+").
            tipo (str): A categoria do botão para mapeamento de cores (ex: "num", "op").

        Returns:
            tk.Button: O objeto do botão devidamente configurado.
        """
        mapa_cores = {
            "num":   (CORES["num_fundo"],    CORES["num_ativo"],   CORES["num_texto"],    ("Courier New", 15, "bold")),
            "op":    (CORES["op_fundo"],     CORES["op_ativo"],    CORES["op_texto"],     ("Courier New", 15, "bold")),
            "igual": (CORES["igual_fundo"],  CORES["igual_ativo"], CORES["igual_texto"],  ("Courier New", 15, "bold")),
            "clear": (CORES["limpar_fundo"], CORES["num_ativo"],   CORES["limpar_texto"], ("Courier New", 15, "bold")),
            "paren": (CORES["paren_fundo"],  CORES["op_ativo"],    CORES["paren_texto"],  ("Courier New", 15, "bold")),
            "fn":    (CORES["func_fundo"],   CORES["op_ativo"],    CORES["func_texto"],   ("Courier New", 12, "bold")),
        }

        cor_fundo, cor_ativo, cor_texto, fonte = mapa_cores[tipo]

        botao = tk.Button(
            self.frame_teclado,
            text=texto,
            font=fonte,
            bg=cor_fundo,
            fg=cor_texto,
            activebackground=cor_ativo, 
            activeforeground=cor_texto, 
            relief="flat", 
            bd=0,
            cursor="hand2",
            command=lambda t=texto, tp=tipo: self.inserir_no_display(t, tp)
        )

        botao.bind("<Enter>", lambda evento, b=botao, c=cor_ativo: b.config(bg=c))
        botao.bind("<Leave>", lambda evento, b=botao, c=cor_fundo: b.config(bg=c))
        
        return botao
    
    def configurar_teclado_fisico(self) -> None:
        """
        Configura os eventos do teclado físico.
        
        Mapeia as teclas gerais e teclas especiais (Enter, Backspace, Esc)
        para as suas respetivas funções dentro da calculadora.
        """
        self.bind("<KeyPress>", self.tecla_pressionada)
        self.bind("<BackSpace>", lambda e: self.apagar_ultimo())
        self.bind("<Return>", lambda e: self.inserir_no_display("="))
        self.bind("<Escape>", lambda e: self.inserir_no_display("C"))

    def tecla_pressionada(self, evento: tk.Event) -> None:
        """
        Filtra as teclas pressionadas pelo usuário.
        
        Verifica se a tecla digitada pertence ao conjunto de caracteres 
        permitidos antes de inseri-la na tela. A tecla 'x' é mapeada para
        o operador de multiplicação '*', espelhando o comportamento do botão na UI.

        Args:
            evento (tk.Event): O objeto de evento contendo os dados da tecla.
        """
        char = evento.char

        if char in "0123456789.":
            self.inserir_no_display(char, "num")
        elif char in "+-/^":
            self.inserir_no_display(char, "op")
        elif char in "xX*":
            self.inserir_no_display("x", "op")
        elif char in "()":
            self.inserir_no_display(char, "paren")

    def apagar_ultimo(self) -> None:
        """
        Remove o último caractere do texto atualmente exibido no resultado.
        Se for uma mensagem de erro ou restar apenas um caractere, redefine para "0".
        """
        texto_atual = self.label_resultado.cget("text")
        
        if "Erro" in texto_atual:
            texto_final = "0"
        elif len(texto_atual) > 1:
            texto_final = texto_atual[:-1]
        else:
            texto_final = "0"
    
        self.ajustar_fonte_visor(texto_final)     
        self.label_resultado.config(text=texto_final)

    def inserir_no_display(self, valor_clicado: str, tipo: str = "num") -> None:
        """
        Atualiza a tela com o botão clicado ou a tecla pressionada.
        
        Interpreta comandos especiais (como 'C' para limpar) e concatena 
        corretamente os números substituindo o zero inicial quando necessário.

        Args:
            valor_clicado (str): A string correspondente à tecla ou botão ativado.
            tipo (str): A categoria do elemento (ex: "num", "op").
        """
        if valor_clicado == "C":
            self.ajustar_fonte_visor("0")
            self.label_resultado.config(text="0")
            self.label_equacao.config(text="")
            return
        
        if valor_clicado == "2nd":
            print("Modo secundário")
            return

        if valor_clicado == "=":
            if self.comando_igual:
                self.comando_igual(self.label_resultado.cget("text"))
            return

        if self.reiniciar_visor:
            self.reiniciar_visor = False
            self.label_equacao.config(text="")
            
            if tipo != "op":
                self.label_resultado.config(text="0")
                
        texto_atual = self.label_resultado.cget("text")

        if texto_atual == "0" and tipo == "op":
            if valor_clicado == "-":
                novo_texto = "-"
            else:
                return
        elif (texto_atual == "0" or "Erro" in texto_atual) and tipo != "op":
            if valor_clicado == ".":
                novo_texto = "0."
            else:
                novo_texto = valor_clicado
        elif valor_clicado == "." and texto_atual[-1] in "+-*Xx/^√ⁿ(":
            novo_texto = texto_atual + "0."
        else:
            novo_texto = texto_atual + valor_clicado
            
        self.ajustar_fonte_visor(novo_texto)    
        self.label_resultado.config(text=novo_texto)

    def exibir_resultado(self, expressao: str, resultado: str) -> None:
        """
        Atualiza o visor após um cálculo bem-sucedido.
        O histórico visual é reconstruído apenas ao abrir o painel,
        evitando duplicações entre a inserção imediata e a releitura do Controller.

        Args:
            expressao (str): A conta que acabou de ser feita (ex: "5+5").
            resultado (str): A resposta final (ex: "10").
        """
        self.label_equacao.config(text=expressao + " =")
        self.ajustar_fonte_visor(resultado)
        self.label_resultado.config(text=resultado)
        self.reiniciar_visor = True

    def exibir_erro(self, mensagem: str) -> None:
        """
        Atualiza o visor quando ocorre um erro matemático ou de sintaxe.

        Args:
            mensagem (str): O texto de erro a ser exibido (ex: "Divisão por zero").
        """
        self.label_equacao.config(text="")
        self.ajustar_fonte_visor(mensagem)
        self.label_resultado.config(text=mensagem)
        self.reiniciar_visor = True

    def ajustar_fonte_visor(self, texto: str) -> None:
        """
        Ajusta dinamicamente o tamanho da fonte do resultado para evitar 
        que textos longos ou mensagens de erro sejam cortados da tela.

        Args:
            texto (str): O texto que será exibido no visor.
        """
        tamanho = len(texto)
        
        if tamanho <= 10:
            nova_fonte = ("Courier New", 32, "bold")
        elif tamanho <= 14:
            nova_fonte = ("Courier New", 24, "bold")
        elif tamanho <= 20:
            nova_fonte = ("Courier New", 18, "bold")
        else:
            nova_fonte = ("Courier New", 14, "bold")
            
        self.label_resultado.config(font=nova_fonte)