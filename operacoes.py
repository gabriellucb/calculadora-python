
# =============================================================================
#              COMO ADICIONAR UMA NOVA OPERAÇÃO À CALCULADORA
# =============================================================================
# 1. Crie a classe aqui herdando de OperacaoBinaria ou OperacaoUnaria:
#
#    class MinhaOperacao(OperacaoBinaria):      <- dois operandos (ex: 3 %% 4)
#    class MinhaOperacao(OperacaoUnaria):       <- um operando  (ex: op 4)
#
# 2. Defina pos_operandos na classe (só obrigatório para Unária):
#    - OperacaoBinaria já herda (-1, 1): busca um número à esquerda e um à direita.
#    - OperacaoUnaria precisa declarar, ex: pos_operandos = (1,)  -> número à direita
#                                           ou pos_operandos = (-1,) -> número à esquerda
#
# 3. Implemente o método calcular(self) -> float com a lógica matemática.
#
# 4. Registre nos dois dicionários abaixo (no final deste arquivo):
#    - mapa_operacoes: associa o símbolo (string) à classe
#    - precedencia: define a prioridade (maior número = maior prioridade)
#
# Nenhuma outra parte do código precisa ser alterada.
# =============================================================================



# Classes Mãe:

class OperacaoBinaria():
    """
    Classe base abstrata para operações matemáticas que exigem dois operandos.

    Attributes:
        pos_operandos (tuple): Deslocamento de índice (-1, 1), indicando que busca
                               um número à esquerda e outro à direita do operador.

    Args:
        n1 (float): O primeiro operando (lado esquerdo da operação).
        n2 (float): O segundo operando (lado direito da operação).
    """
    pos_operandos = (-1, 1)
    
    def __init__(self, n1: float, n2: float):
        self.n1 = n1
        self.n2 = n2

    def calcular(self) -> float:
        pass


class OperacaoUnaria():
    """
    Classe base abstrata para operações matemáticas que exigem um único operando.

    Attributes:
        pos_operandos (tuple): Deslocamento de índice para encontrar o operando.
                               Deve ser sobrescrito pelas classes filhas.

    Args:
        n1 (float): O número alvo da operação matemática.
    """
    pos_operandos = None
    
    def __init__(self, n1: float):
        self.n1 = n1

    def calcular(self) -> float:
        pass


# Operações Binárias:

class Soma(OperacaoBinaria):
    """
    Executa a adição entre dois números reais.

    Returns:
        float: A soma de n1 + n2.
    """
    def calcular(self) -> float:
        return self.n1 + self.n2


class Subtracao(OperacaoBinaria):
    """
    Executa a subtração entre dois números reais.

    Returns:
        float: A diferença de n1 - n2.
    """
    def calcular(self) -> float:
        return self.n1 - self.n2


class Multiplicacao(OperacaoBinaria):
    """
    Executa a multiplicação entre dois números reais.

    Returns:
        float: O produto de n1 * n2.
    """
    def calcular(self) -> float:
        return self.n1 * self.n2


class Divisao(OperacaoBinaria):
    """
    Executa a divisão entre dois números reais.

    Returns:
        float: O quociente de n1 / n2.

    Raises:
        ZeroDivisionError: Se n2 for zero.
    """
    def calcular(self) -> float:
        if self.n2 == 0:
            raise ZeroDivisionError("Divisão por zero")
        return self.n1 / self.n2


class Potenciacao(OperacaoBinaria):
    """
    Executa a potenciação (exponenciação) entre dois números reais.

    Onde n1 é a base e n2 é o expoente.

    Returns:
        float: O resultado de n1 elevado a n2.

    Raises:
        ValueError: Se o resultado for um número complexo.
    """
    def calcular(self) -> float:
        try:
            resultado = self.n1 ** self.n2
        except OverflowError:
            raise ValueError(f"Resultado de {self.n1}^{self.n2} excede a capacidade numérica.")
        if isinstance(resultado, complex):
            raise ValueError(f"Potenciação de base {self.n1} com expoente {self.n2} não pertence aos Reais.")
        return resultado


class Radiciacao(OperacaoBinaria):
    """
    Calcula a raiz enésima genérica no conjunto dos Números Reais.

    Onde n2 é o radicando e n1 é o índice da raiz.

    Returns:
        float: O resultado da radiciação.

    Raises:
        ValueError: Se o índice for zero, se a raiz de índice par tiver
                    radicando negativo, ou se o índice for fracionário com radicando negativo.
    """
    def calcular(self) -> float:
        radicando = self.n2
        indice = self.n1
        
        if indice == 0:
            raise ValueError("O índice da raiz não pode ser zero.")
        
        if radicando < 0:
            if indice % 1 == 0:
                if indice % 2 == 0:
                    raise ValueError(f"Raiz de índice {indice:.0f} de número negativo não pertence aos Reais.")
                # HACK: Python gera complexo em (-n) ** (fração),
                # Calculamos com o módulo e recolocamos o sinal negativo.
                return -(abs(radicando) ** (1 / indice))
            else:
                raise ValueError(
                    "Raiz de índice fracionário para números negativos não é suportada."
                )
                
        return radicando ** (1 / indice)


# Operações Unárias:

class RaizQuadrada(OperacaoUnaria):
    """
    Calcula a raiz quadrada de um número real não-negativo.

    Returns:
        float: A raiz quadrada de n1.

    Raises:
        ValueError: Se n1 for negativo.
    """
    pos_operandos = (1,)

    def calcular(self) -> float:
        if self.n1 < 0:
            raise ValueError("Não existe raiz quadrada real de número negativo.")
        return self.n1 ** 0.5


# =============================================================================
# Adicione novas operações aqui ao criar uma nova classe acima.
# =============================================================================

mapa_operacoes: dict[str, type] = {
    "+": Soma,
    "-": Subtracao,
    "*": Multiplicacao,
    "x": Multiplicacao,
    "X": Multiplicacao,
    "/": Divisao,
    "^": Potenciacao,
    "sqrt": RaizQuadrada,
    "root": Radiciacao,
}

precedencia: dict[str, int] = {
    "^": 3, "sqrt": 3, "root": 3,
    "*": 2, "/": 2,
    "+": 1, "-": 1,
    "": 0,
}