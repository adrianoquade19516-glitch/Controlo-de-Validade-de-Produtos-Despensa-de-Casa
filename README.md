# Despensa Inteligente – Controlo de Validade de Produtos

## 1. Identificação do projeto
| Campo | Valor |
|-------------------|----------------------|
| Nome da aplicação | Despensa Inteligente |
|Módulo | Módulo 15 – Especificação, Desenvolvimento, Testes e Documentação |
|Autores |  Adriano Quadé , Michel Porfirio |
|Turma |   [TIG 3]|
|Linguagem | Python 3 + SQLite |

## 2. Descrição e objetivo
**Problema:** em casa, muitos alimentos e produtos são deitados fora porque ninguém se lembra das datas de validade. Isto causa desperdício alimentar e perda de dinheiro.

**Objetivo:** aplicação de consola que regista os produtos da despensa, frigorífico e congelador com a respetiva data de validade, e avisa quais já expiraram ou estão prestes a expirar (próximos 7 dias).

**Público-alvo:** famílias, estudantes e qualquer pessoa que faça a gestão das compras de casa.

**Principais funcionalidades:** inserir, listar, pesquisar, alterar e eliminar produtos; alertas de validade; relatório resumo por estado, categoria e local.

**Dados armazenados:** nome, categoria, quantidade, local de armazenamento, data de compra e data de validade.


## 5. Manual de utilização
Ao iniciar, é apresentado o menu:

| Opção | Função |
|---|---|
| 1 | **Inserir produto** – pede nome, categoria, quantidade, local, data de compra (Enter = hoje) e validade |
| 2 | **Listar produtos** – mostra todos, ordenados pela validade, com o estado de cada um |
| 3 | **Pesquisar** – procura por parte do nome (ex.: `iog` encontra *Iogurte*) |
| 4 | **Alterar** – escolhe o ID; Enter mantém o valor atual de cada campo |
| 5 | **Eliminar** – escolhe o ID e pede confirmação (s/n) |
| 6 | **Alertas** – lista os produtos expirados e os que expiram nos próximos 7 dias |
| 7 | **Relatório resumo** – totais, estados, produtos por categoria e por local |
| 0 | Sair |

**Formato das datas:** `DD/MM/AAAA` (ex.: `25/12/2026`).
**Estados:** `EXPIRADO` (validade passada), `A EXPIRAR` (0 a 7 dias), `OK` (mais de 7 dias).

## 6. Principais ficheiros e funções
| Ficheiro | Função |
|---|---|
| `main.py` | Menu e funcionalidades: `mostrar_menu()`, `inserir()`, `listar()`, `pesquisar()`, `alterar()`, `eliminar()`, `main()` |
| `database.py` | Todo o SQL: `criar_tabelas()`, `inserir_produto()`, `listar_produtos()`, `obter_produto()`, `pesquisar_por_nome()`, `atualizar_produto()`, `eliminar_produto()`, `listar_expirados()`, `listar_a_expirar()`, `contar_por_categoria()`, `contar_por_local()` |
| `validacao.py` | Validação: `validar_nome()`, `validar_quantidade()`, `validar_data()`, `validar_data_compra()`, `validar_validade()`, `validar_confirmacao()` e `pedir()` (ciclo que repete a pergunta até o dado ser válido) |
| `relatorios.py` | `calcular_estado()`, `mostrar_produtos()`, `mostrar_alertas()`, `relatorio_resumo()` |
| `dados_exemplo.py` | Preenche a BD com 14 produtos de exemplo |
| `testes.py` | 32 testes automáticos |
| `schema.sql` | Estrutura da base de dados |
| `despensa.db` | Base de dados SQLite |
| `docs/` | Requisitos, casos de uso, evidências de testes e guia de apresentação |

**Conceitos de programação usados:** variáveis (ex.: `nome`, `quantidade`), condições (`if/elif/else` no menu e nas validações), ciclos (`while True` no menu e em `pedir()`, `for` para percorrer produtos), funções (organização por ficheiro), listas e dicionários (cada produto é um dicionário), tratamento de exceções (`try/except`).

## 7. Estrutura da base de dados
Base de dados **SQLite** (`despensa.db`) com duas tabelas relacionadas (1 categoria → N produtos):

**categorias**
| Campo | Tipo | Restrições |
|---|---|---|
| id | INTEGER | Chave primária, automático |
| nome | TEXT | Obrigatório, único |

**produtos**
| Campo | Tipo | Restrições |
|---|---|---|
| id | INTEGER | Chave primária, automático |
| nome | TEXT | Obrigatório |
| categoria_id | INTEGER | Chave estrangeira → `categorias.id` |
| quantidade | INTEGER | Obrigatório, `> 0` |
| local | TEXT | Frigorífico, Congelador, Despensa ou Outro |
| data_compra | TEXT | Formato `AAAA-MM-DD` |
| data_validade | TEXT | Formato `AAAA-MM-DD`, tem de ser `>= data_compra` |

As datas são guardadas em `AAAA-MM-DD` porque, neste formato, a ordenação alfabética coincide com a ordenação cronológica.

## 8. Exemplos de utilização
**Inserir um produto**
```
Nome do produto: Iogurte Grego
Categoria (número): 1
Quantidade: 6
Local (número): 1
Data de compra (DD/MM/AAAA) [Enter = hoje]:
Data de validade (DD/MM/AAAA): 31/12/2027
[OK] Produto 'Iogurte Grego' inserido com sucesso (ID 15).
```
**Erro tratado**
```
Quantidade: abc
[ERRO] A quantidade deve ser um número inteiro (ex.: 3).
Data de validade (DD/MM/AAAA): 31/02/2027
[ERRO] Data inválida. Use o formato DD/MM/AAAA (ex.: 25/12/2026).
```
**Listagem**
```
ID  Produto           Categoria         Qt.  Local        Validade    Estado
2   Iogurte Natural   Laticínios        4    Frigorífico  30/11/2026  EXPIRADO há 2 dia(s)
10  Pão de Forma      Mercearia         1    Despensa     02/12/2026  A EXPIRAR - expira HOJE
1   Leite Meio-Gordo  Laticínios        6    Despensa     22/12/2026  OK (20 dias)
```
**Relatório (opção 7)**
```
Produtos registados : 14
Expirados           : 2
A expirar (<= 7 dias): 5
Em bom estado       : 7
```

## 9. Problemas encontrados e soluções
| Problema | Solução |
|---|---|
| O utilizador escrevia datas em formatos diferentes (`1-2-26`, `2026/12/01`) | Aceitar apenas `DD/MM/AAAA` com `datetime.strptime` e mostrar um exemplo na mensagem de erro |
| Datas inexistentes como `31/02/2026` | `strptime` lança `ValueError`, que é apanhado e convertido numa mensagem clara |
| A aplicação fechava com erro quando se escrevia texto em vez de número | Validação com `try/except ValueError` dentro de um ciclo (`pedir()`) que repete a pergunta |
| Ordenar produtos por validade | Guardar as datas como `AAAA-MM-DD` e usar `ORDER BY data_validade` |
| O SQLite não verifica chaves estrangeiras por defeito | Ativar `PRAGMA foreign_keys = ON` em cada ligação |
| Na alteração, nova data de compra ficava depois da validade antiga | Verificar a coerência das datas após a alteração e pedir nova validade se necessário |
| Testar sem estragar os dados reais | `testes.py` usa uma base de dados temporária |
