from view import Janela_Calculadora
from model import Scanner, Interpretador


class CalculadoraController:
    """
    Liga a Interface Gráfica (View) ao Motor Matemático (Model).
    Recebe a string da tela, instancia os avaliadores do Model para 
    aquela expressão específica, e devolve o resultado formatado para a tela.
    Mantém também o histórico de cálculos bem-sucedidos da sessão.
    """
    
    def __init__(self) -> None:
        """
        Inicializa a View, o histórico de cálculos e estabelece a ponte de
        comunicação (callback) para o evento de clique no botão Igual (=).
        """
        self.view = Janela_Calculadora()
        self.historico: list[tuple[str, str]] = []

        self.view.comando_igual = self.calcular
        self.view.comando_historico = self.obter_historico
        self.view.comando_limpar_historico = self.limpar_historico
        
    def calcular(self, expressao: str) -> None:
        """
        Recebe a expressão matemática da View, avalia no Model e atualiza a View.
        
        Instancia um novo Scanner e um novo Interpretador a cada cálculo,
        respeitando a arquitetura do Model fornecido. Trata tanto os erros
        previstos pelo Model (que retornam strings iniciadas com "Erro")
        quanto exceções inesperadas do sistema.
        
        Args:
            expressao (str): A string matemática a ser resolvida (ex: "5+5").
        """
        try:
            scanner = Scanner(expressao)
            tokens = scanner.varrer_equacao()
            
            interpretador = Interpretador(tokens)
            resultado = interpretador.resolver()
            
            if isinstance(resultado, str) and resultado.startswith("Erro"):
                partes = resultado.split(":", 1)
                mensagem_usuario = partes[1].strip() if len(partes) > 1 else resultado
                self.view.exibir_erro(mensagem_usuario)
                print(f"Log de Erro Interno: {resultado}")
            else:
                self.historico.append((expressao, str(resultado)))
                self.view.exibir_resultado(expressao, str(resultado))
                
        except Exception as e:
            self.view.exibir_erro("Erro de Sintaxe")
            print(f"Log de Exceção Crítica: {e}")

    def obter_historico(self) -> list[tuple[str, str]]:
        """
        Retorna a lista de cálculos realizados na sessão atual.

        Returns:
            list[tuple[str, str]]: Lista de pares (expressão, resultado).
        """
        return self.historico

    def limpar_historico(self) -> None:
        """Esvazia a lista interna de cálculos da sessão."""
        self.historico.clear()
            
    def iniciar(self) -> None:
        """
        Inicia o loop principal da interface gráfica.
        Mantém a janela aberta e responsiva.
        """
        self.view.mainloop()