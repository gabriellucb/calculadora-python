# Calculadora em Python

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Status](https://img.shields.io/badge/status-concluído-green)

![Demo](assets/demo.gif)

Calculadora desenvolvida em Python utilizando Tkinter e arquitetura MVC.

O projeto foi construído com foco em:

* Programação orientada a objetos
* Estruturação modular
* Parsing matemático
* Tratamento de erros
* Interfaces gráficas
* Organização de software

A aplicação conta com interpretador matemático próprio, sistema extensível de operações e histórico de cálculos da sessão.

---

## Funcionalidades

* Operações básicas
* Potenciação
* Raiz quadrada
* Radiciação genérica
* Histórico de cálculos
* Suporte a teclado físico
* Tratamento de erros matemáticos
* Tratamento de erros de sintaxe
* Interface responsiva
* Fonte dinâmica no visor
* Arquitetura MVC
* Sistema extensível de operações

---

## Interface

### Tela Principal

![Tela Principal](assets/tela_principal.png)

### Histórico

![Histórico](assets/historico.png)

### Tratamento de Erro — Divisão por Zero

![Erro Divisão](assets/erro_div_zero.png)

### Tratamento de Erro — Sintaxe

![Erro Sintaxe](assets/erro_sintaxe.png)

---

## Estrutura do Projeto

controller.py -> comunicação entre interface e motor matemático
model.py -> scanner, parser e interpretador matemático
operacoes.py -> implementação das operações matemáticas
view.py -> interface gráfica da aplicação
main.py -> inicialização do sistema

---

## Arquitetura

O projeto foi estruturado utilizando o padrão MVC (Model-View-Controller):

* View: responsável pela interface gráfica e eventos do usuário
* Controller: coordena a comunicação entre interface e motor matemático
* Model: realiza a análise léxica, interpretação e resolução das expressões matemáticas

O sistema matemático utiliza:

* Scanner léxico
* Tokenização
* Sistema de precedência
* Resolução recursiva de parênteses
* Interpretador matemático próprio

---

## Tecnologias

* Python 3.12
* Tkinter

---

## Como Executar

```bash
git clone https://github.com/gabriellucb/calculadora-python.git

cd calculadora-python

python main.py
```

---

## Futuras Melhorias

* Mais funções matemáticas
* Sistema de temas
* Conversão numérica
* Gráficos matemáticos

