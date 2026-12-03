"""
testes.py - Testes automáticos da aplicação (usa uma base de dados temporária).
Uso: python testes.py   -> gera docs/evidencias_testes.txt
"""
import os
import sqlite3
import tempfile
from datetime import date, timedelta, datetime

import database as db
import validacao as v
import relatorios as rel

linhas = []


def testar(codigo, descricao, condicao):
    estado = "PASSOU" if condicao else "FALHOU"
    linha = f"[{estado}] {codigo} - {descricao}"
    print(linha)
    linhas.append(linha)
    return condicao


def rejeita(funcao, *args):
    """True se a função lançar ValueError (dado inválido rejeitado)."""
    try:
        funcao(*args)
    except ValueError:
        return True
    return False


def main():
    pasta = tempfile.mkdtemp()
    db.DB_PATH = os.path.join(pasta, "teste.db")
    hoje = date(2026, 12, 2)

    db.criar_tabelas()
    testar("T01", "Criação das tabelas e das 9 categorias iniciais", len(db.listar_categorias()) == 9)

    # Inserção e persistência
    pid = db.inserir_produto("Leite", 1, 3, "Despensa", hoje - timedelta(days=2), hoje + timedelta(days=30))
    testar("T02", "Inserir produto válido devolve um ID", pid == 1)
    p = db.obter_produto(pid)
    testar("T03", "Produto inserido é recuperado com os dados corretos",
           p["nome"] == "Leite" and p["quantidade"] == 3 and p["categoria"] == "Laticínios")
    conn = sqlite3.connect(db.DB_PATH)
    total = conn.execute("SELECT COUNT(*) FROM produtos").fetchone()[0]
    conn.close()
    testar("T04", "Persistência: dados presentes no ficheiro após fechar a ligação", total == 1)

    # Alteração
    ok = db.atualizar_produto(pid, "Leite", 1, 10, "Frigorífico", hoje - timedelta(days=2), hoje + timedelta(days=30))
    p = db.obter_produto(pid)
    testar("T05", "Alterar quantidade e local de um produto", ok and p["quantidade"] == 10 and p["local"] == "Frigorífico")
    testar("T06", "Alterar produto inexistente devolve False",
           db.atualizar_produto(999, "X", 1, 1, "Outro", hoje, hoje) is False)

    # Pesquisa
    db.inserir_produto("Iogurte Grego", 1, 2, "Frigorífico", hoje, hoje + timedelta(days=10))
    testar("T07", "Pesquisa por parte do nome ('iog')", len(db.pesquisar_por_nome("iog")) == 1)
    testar("T08", "Pesquisa sem resultados devolve lista vazia", db.pesquisar_por_nome("zzz") == [])

    # Eliminação
    testar("T09", "Eliminar produto existente", db.eliminar_produto(pid) is True and db.obter_produto(pid) is None)
    testar("T10", "Eliminar ID inexistente devolve False", db.eliminar_produto(999) is False)

    # Validação
    testar("T11", "Nome vazio é rejeitado", rejeita(v.validar_nome, "   "))
    testar("T12", "Nome com 1 caractere é rejeitado", rejeita(v.validar_nome, "A"))
    testar("T13", "Nome com mais de 50 caracteres é rejeitado", rejeita(v.validar_nome, "x" * 51))
    testar("T14", "Quantidade com texto ('abc') é rejeitada", rejeita(v.validar_quantidade, "abc"))
    testar("T15", "Quantidade zero é rejeitada", rejeita(v.validar_quantidade, "0"))
    testar("T16", "Quantidade negativa é rejeitada", rejeita(v.validar_quantidade, "-5"))
    testar("T17", "Quantidade decimal ('2.5') é rejeitada", rejeita(v.validar_quantidade, "2.5"))
    testar("T18", "Data inexistente (31/02/2026) é rejeitada", rejeita(v.validar_data, "31/02/2026"))
    testar("T19", "Data em formato errado (2026-12-01) é rejeitada", rejeita(v.validar_data, "2026-12-01"))
    testar("T20", "Data de compra no futuro é rejeitada", rejeita(v.validar_data_compra, "01/01/2030", hoje))
    testar("T21", "Validade anterior à compra é rejeitada", rejeita(v.validar_validade, "01/01/2026", date(2026, 6, 1)))
    testar("T22", "Data válida 25/12/2026 é aceite", v.validar_data("25/12/2026") == date(2026, 12, 25))
    testar("T23", "Opção de categoria fora da lista é rejeitada", rejeita(v.validar_opcao_numerica, "50", [1, 2, 3]))
    testar("T24", "Confirmação inválida ('talvez') é rejeitada", rejeita(v.validar_confirmacao, "talvez"))

    # Integridade da base de dados
    try:
        db.inserir_produto("Teste", 999, 1, "Outro", hoje, hoje)
        erro_fk = False
    except sqlite3.IntegrityError:
        erro_fk = True
    testar("T25", "Base de dados rejeita categoria inexistente (chave estrangeira)", erro_fk)

    # Estados de validade e relatórios
    testar("T26", "Produto com validade passada -> EXPIRADO",
           rel.calcular_estado(hoje - timedelta(days=1), hoje)[0] == "EXPIRADO")
    testar("T27", "Produto que expira em 3 dias -> A EXPIRAR",
           rel.calcular_estado(hoje + timedelta(days=3), hoje)[0] == "A EXPIRAR")
    testar("T28", "Produto que expira em 30 dias -> OK",
           rel.calcular_estado(hoje + timedelta(days=30), hoje)[0] == "OK")

    db.inserir_produto("Alface", 3, 1, "Frigorífico", hoje - timedelta(days=8), hoje - timedelta(days=1))
    db.inserir_produto("Salmão", 2, 1, "Frigorífico", hoje - timedelta(days=1), hoje + timedelta(days=2))
    expirados = db.listar_expirados(hoje.isoformat())
    a_expirar = db.listar_a_expirar(hoje.isoformat(), (hoje + timedelta(days=7)).isoformat())
    testar("T29", "Consulta de produtos expirados devolve só o 'Alface'",
           len(expirados) == 1 and expirados[0]["nome"] == "Alface")
    testar("T30", "Consulta de produtos a expirar em 7 dias devolve 'Salmão'",
           any(x["nome"] == "Salmão" for x in a_expirar))
    cats = {c["categoria"]: c["produtos"] for c in db.contar_por_categoria()}
    testar("T31", "Relatório: contagem por categoria correta", cats.get("Laticínios") == 1 and cats.get("Frutas e Legumes") == 1)
    testar("T32", "Listagem ordenada por data de validade",
           [p["data_validade"] for p in db.listar_produtos()] == sorted(p["data_validade"] for p in db.listar_produtos()))

    passou = sum(1 for l in linhas if l.startswith("[PASSOU]"))
    resumo = f"\nResultado: {passou}/{len(linhas)} testes passaram."
    print(resumo)

    caminho = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs", "evidencias_testes.txt")
    with open(caminho, "w", encoding="utf-8") as f:
        f.write("EVIDÊNCIAS DE TESTES AUTOMÁTICOS - Despensa Inteligente\n")
        f.write(f"Executado em: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n")
        f.write("\n".join(linhas))
        f.write(resumo + "\n")


if __name__ == "__main__":
    main()
