from operacoes import mapa_operacoes, precedencia


class Scanner():
    """
    Representa o estágio inicial de processamento da equação.
    Armazena a string bruta fornecida pelo usuário para posterior varredura,
    isolando a lógica de leitura do restante do sistema matemático.

    Args:
        equacao (str): A expressão matemática bruta em formato de texto.
    """
    def __init__(self, equacao: str):
        equacao_limpa = equacao.replace("ⁿ√", "root").replace("√", "sqrt").replace("x", "*")
        self.equacao = equacao_limpa
    
    def varrer_equacao(self) -> list:
        """
        Realiza a análise léxica da equação, varrendo-a caractere por caractere.
        Agrupa dígitos adjacentes para formar números (inteiros ou decimais), 
        isola os operadores matemáticos e identifica números negativos de acordo 
        com o contexto da sintaxe.

        Returns:
            list: Uma lista de strings contendo os tokens ordenados (números, operadores 
                  e parênteses) prontos para serem processados pelo Interpretador.
        """
        tokens = []
        valor_atual = ""
     
        for caracter in self.equacao:
            if caracter == " ":
                continue

            if caracter.isnumeric() or caracter == ".":
                if valor_atual != "" and valor_atual[-1].isalpha():
                    tokens.append(valor_atual)
                    valor_atual = ""
                valor_atual += caracter
                continue

            if caracter.isalpha():
                if valor_atual != "" and valor_atual[-1].isnumeric():
                    tokens.append(valor_atual)
                    valor_atual = ""
                elif valor_atual in mapa_operacoes:
                    tokens.append(valor_atual)
                    valor_atual = ""
                valor_atual += caracter
                continue

            eh_inicio = len(tokens) == 0 and valor_atual == ""

            if valor_atual != "":
                tokens.append(valor_atual)
                valor_atual = ""

            ultimo_token = tokens[-1] if tokens else None
            ultimo_foi_operador = ultimo_token is not None and (
                ultimo_token == "(" or ultimo_token in mapa_operacoes
            )

            if caracter == "-" and valor_atual == "" and (eh_inicio or ultimo_foi_operador):
                valor_atual = "-"
                continue

            tokens.append(caracter)

        if valor_atual != "":
            tokens.append(valor_atual)
            
        tokens_com_asterisco = []
        
        for i in range(len(tokens) - 1):
            atual = tokens[i]
            proximo = tokens[i+1]
            
            tokens_com_asterisco.append(atual)
            
            atual_eh_num = atual[-1].isnumeric() if atual else False
            proximo_eh_num = proximo[-1].isnumeric() if proximo else False
            proximo_eh_funcao = proximo.isalpha() and proximo != "root"
            
            if (atual_eh_num and proximo == "(") or \
               (atual_eh_num and proximo_eh_funcao) or \
               (atual == ")" and proximo_eh_num) or \
               (atual == ")" and proximo == "(") or \
               (atual == ")" and proximo_eh_funcao):
                
                tokens_com_asterisco.append("*")
                
        if tokens:
            tokens_com_asterisco.append(tokens[-1])

        tokens_final = []
        for i, token in enumerate(tokens_com_asterisco):
            if token == "-":
                anterior = tokens_final[-1] if tokens_final else None
                eh_unario = anterior is None or anterior == "(" or anterior in mapa_operacoes
                proximo = tokens_com_asterisco[i + 1] if i + 1 < len(tokens_com_asterisco) else None
                if eh_unario and proximo == "(":
                    tokens_final.append("0")
            tokens_final.append(token)
            
        return tokens_final
    

class Interpretador():
    """
    Motor de execução matemática. Recebe uma lista de tokens pré-processados,
    resolve a hierarquia de parênteses recursivamente e executa as operações
    com base em um sistema de precedência de pesos.

    Args:
        tokens (list): Lista contendo os elementos fatiados da equação 
                       (números em formato de string e operadores).
    """
    def __init__(self, tokens: list):
        self.tokens = tokens
    
    def resolver_parenteses(self):
        """
        Encontra os parênteses mais internos da expressão, extrai a sub-equação
        contida neles e a resolve recursivamente instanciando um novo Interpretador.
        O bloco na lista original é então substituído pelo resultado calculado.

        Raises:
            SyntaxError: Se os parênteses estiverem desbalanceados.
        """
        while "(" in self.tokens:
            if ")" not in self.tokens:
                raise SyntaxError("Erro de Sintaxe: Parêntese aberto '(' sem ter sido fechado ')'")
            
            pos_fim = self.tokens.index(")")
            pos_inicio = -1
            
            for i in range(pos_fim - 1, -1, -1):
                if self.tokens[i] == "(":
                    pos_inicio = i
                    break

            if pos_inicio == -1:
                raise SyntaxError("Erro de Sintaxe: Parêntese fechado ')' sem ter sido aberto '('")
                
            sub_tokens = self.tokens[pos_inicio + 1: pos_fim]
            sub_interpretador = Interpretador(sub_tokens)
            resultado_interno = sub_interpretador.resolver()

            if isinstance(resultado_interno, str) and resultado_interno.startswith("Erro"):
                self.tokens[pos_inicio:pos_fim + 1] = [resultado_interno]
                return

            self.tokens[pos_inicio:pos_fim + 1] = [resultado_interno]

    def encontrar_operador(self) -> int:
        """
        Varre a lista de tokens atual e identifica qual é a próxima operação
        matemática a ser executada com base no dicionário de precedência global.

        Returns:
            int: O índice do operador com a maior precedência na lista de tokens.
                 Retorna -1 caso não existam mais operadores na lista.
        """
        pos_operador = -1
        peso_max = 0

        AD = {"^", "sqrt", "root"}

        for i, token in enumerate(self.tokens):
            if token in precedencia:
                peso_atual = precedencia[token]
                if token in AD:
                    if peso_atual >= peso_max:
                        peso_max = peso_atual
                        pos_operador = i
                else:
                    if peso_atual > peso_max:
                        peso_max = peso_atual
                        pos_operador = i
            
        return pos_operador

    def calcular(self, pos_operador: int):
        """
        Coleta os operandos necessários ao redor de um operador específico,
        instancia a classe matemática apropriada e executa o cálculo.
        Substitui o bloco da operação original na lista de tokens pelo resultado
        ou por uma mensagem de erro em caso de falha matemática.

        Args:
            pos_operador (int): O índice na lista de tokens onde o operador está localizado.
        """
        operador = self.tokens[pos_operador]
        classe_operacao = mapa_operacoes[operador]
            
        indices = [pos_operador]

        for pos in classe_operacao.pos_operandos:
            pos_real = pos + pos_operador
            if pos_real < 0 or pos_real >= len(self.tokens):
                self.tokens[pos_operador:pos_operador + 1] = ["Erro: Sintaxe inválida — operando ausente"]
                return
            indices.append(pos_real)

        inicio = min(indices)
        fim = max(indices) + 1

        try:
            valores = []
            
            try:
                for pos in classe_operacao.pos_operandos:
                    pos_real = pos + pos_operador
                    token = self.tokens[pos_real]
                    if isinstance(token, str) and token.startswith("Erro"):
                        self.tokens[inicio:fim] = [token]
                        return
                    valores.append(float(token))
                    
            except (ValueError, IndexError):
                self.tokens[inicio:fim] = ["Erro: Sintaxe inválida"]
                return

            operacao = classe_operacao(*valores)
            resultado = operacao.calcular()
            
            resultado = round(resultado, 10)
            
            if isinstance(resultado, float) and resultado.is_integer():
                resultado = int(resultado)

            self.tokens[inicio:fim] = [str(resultado)]

        except ValueError as e:
            self.tokens[inicio:fim] = [f"Erro: Domínio matemático — {e}"]

        except ZeroDivisionError:
            self.tokens[inicio:fim] = ["Erro: Divisão por zero"]

    def resolver(self) -> str:
        """
        Orquestra o fluxo de processamento da equação. Resolve inicialmente
        a hierarquia de parênteses e, em seguida, executa os operadores sequencialmente
        baseando-se em suas regras de precedência.

        Returns:
            str: O resultado final da equação (ou mensagem de erro) em formato de string.
        """
        try:
            self.resolver_parenteses()
        except SyntaxError as e:
            return str(e)

        if len(self.tokens) == 1 and isinstance(self.tokens[0], str) and self.tokens[0].startswith("Erro"):
            return self.tokens[0]

        while True:
            pos_operador = self.encontrar_operador()
            if pos_operador == -1:
                break
            self.calcular(pos_operador)
        
        for token in self.tokens:
            if isinstance(token, str) and token.startswith("Erro"):
                return token

        if len(self.tokens) != 1:
            return "Erro: Sintaxe inválida — a equação não pôde ser reduzida a um único resultado"
        
        return self.tokens[0]