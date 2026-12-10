"""
Despensa Inteligente - Controlo de Validade de Produtos
Ficheiro principal: menu e funcionalidades da aplicação.
"""
import sqlite3
from datetime import date

import database as db

import relatorios as rel


def mostrar_menu():
    print("\n" + "=" * 40)
    print("   DESPENSA INTELIGENTE")
    print("   Controlo de Validade de Produtos")
    print("=" * 40)
    print("1 - Inserir produto")
    print("2 - Listar todos os produtos")
    print("3 - Pesquisar produto por nome")
    print("4 - Alterar produto")
    print("5 - Eliminar produto")
    print("6 - Alertas de validade")
    print("7 - Relatório de resumo")
    print("8 - Apagar base de dados")
    print("0 - Sair")


def escolher_categoria(valor_atual=None):
    categorias = db.listar_categorias()
    print("Categorias:")
    for c in categorias:
        print(f"  {c['id']} - {c['nome']}")
    ids = [c["id"] for c in categorias]
    sufixo = " [Enter = manter]" if valor_atual else ""
    return v.pedir(f"Categoria (número){sufixo}: ",
                   lambda t: v.validar_opcao_numerica(t, ids), valor_atual)


def escolher_local(valor_atual=None):
    print("Locais:")
    for i, nome in enumerate(v.LOCAIS, start=1):
        print(f"  {i} - {nome}")
    atual_num = v.LOCAIS.index(valor_atual) + 1 if valor_atual else None
    sufixo = " [Enter = manter]" if valor_atual else ""
    numero = v.pedir(f"Local (número){sufixo}: ",
                     lambda t: v.validar_opcao_numerica(t, range(1, len(v.LOCAIS) + 1)), atual_num)
    return v.LOCAIS[numero - 1]


# Explicação: esta função usa-se no pedir(). Se o nome já existir lança ValueError,
# e o pedir() mostra o erro e pergunta outra vez, por isso o utilizador não consegue avançar
# com um nome repetido e o programa não crasha.
def validar_nome_novo(texto, ignorar_id=None):
    """Valida o nome e confirma que ainda não existe outro produto com o mesmo nome."""
    nome = v.validar_nome(texto)
    if db.existe_nome(nome, ignorar_id):
        raise ValueError(f"Já existe um produto chamado '{nome}'. Escolha outro nome.")
    return nome


def inserir():
    print("\n--- Inserir novo produto ---")
    nome = v.pedir("Nome do produto: ", validar_nome_novo)
    categoria_id = escolher_categoria()
    quantidade = v.pedir("Quantidade: ", v.validar_quantidade)
    local = escolher_local()
    data_compra = v.pedir("Data de compra (DD/MM/AAAA) [Enter = hoje]: ",
                          v.validar_data_compra, date.today())
    data_validade = v.pedir("Data de validade (DD/MM/AAAA): ",
                            lambda t: v.validar_validade(t, data_compra))

    # try/except: se mesmo assim der nome repetido, mostramos o erro e voltamos ao menu
    try:
        novo_id = db.inserir_produto(nome, categoria_id, quantidade, local, data_compra, data_validade)
    except db.NomeDuplicadoError as erro:
        print(f"[ERRO] {erro} Produto não inserido.")
        return
    print(f"[OK] Produto '{nome}' inserido com sucesso (ID {novo_id}).")


def listar():
    print("\n--- Todos os produtos (ordenados por validade) ---")
    rel.mostrar_produtos(db.listar_produtos())


def pesquisar():
    print("\n--- Pesquisar produto ---")
    termo = input("Nome (ou parte do nome): ").strip()
    if termo == "":
        print("[ERRO] Introduza um texto para pesquisar.")
        return
    rel.mostrar_produtos(db.pesquisar_por_nome(termo))


def alterar():
    print("\n--- Alterar produto ---")
    rel.mostrar_produtos(db.listar_produtos())
    produto_id = v.pedir("\nID do produto a alterar: ", v.validar_id)
    produto = db.obter_produto(produto_id)
    if produto is None:
        print(f"[ERRO] Não existe nenhum produto com o ID {produto_id}.")
        return

    print("Prima Enter para manter o valor atual.")
    nome = v.pedir(f"Nome [{produto['nome']}]: ",
                   lambda t: validar_nome_novo(t, produto_id), produto["nome"])
    categoria_id = escolher_categoria(produto["categoria_id"])
    quantidade = v.pedir(f"Quantidade [{produto['quantidade']}]: ", v.validar_quantidade, produto["quantidade"])
    local = escolher_local(produto["local"])
    compra_atual = date.fromisoformat(produto["data_compra"])
    validade_atual = date.fromisoformat(produto["data_validade"])
    data_compra = v.pedir(f"Data de compra [{rel.formatar_data(compra_atual)}]: ",
                          v.validar_data_compra, compra_atual)
    data_validade = v.pedir(f"Data de validade [{rel.formatar_data(validade_atual)}]: ",
                            lambda t: v.validar_validade(t, data_compra), validade_atual)
    if data_validade < data_compra:
        print("[ERRO] A validade atual ficou anterior à nova data de compra. Introduza uma nova validade.")
        data_validade = v.pedir("Nova data de validade: ", lambda t: v.validar_validade(t, data_compra))

    if v.pedir("Guardar alterações? (s/n): ", v.validar_confirmacao):
        try:
            db.atualizar_produto(produto_id, nome, categoria_id, quantidade, local, data_compra, data_validade)
        except db.NomeDuplicadoError as erro:
            print(f"[ERRO] {erro} Alteração não guardada.")
            return
        print("[OK] Produto atualizado com sucesso.")
    else:
        print("Alteração cancelada.")


def eliminar():
    print("\n--- Eliminar produto ---")
    rel.mostrar_produtos(db.listar_produtos())
    produto_id = v.pedir("\nID do produto a eliminar: ", v.validar_id)
    produto = db.obter_produto(produto_id)
    if produto is None:
        print(f"[ERRO] Não existe nenhum produto com o ID {produto_id}.")
        return
    if v.pedir(f"Eliminar '{produto['nome']}'? (s/n): ", v.validar_confirmacao):
        db.eliminar_produto(produto_id)
        print("[OK] Produto eliminado com sucesso.")
    else:
        print("Eliminação cancelada.")


# Explicação: apagar tudo é perigoso e não se pode desfazer, por isso pedimos para
# escrever a palavra APAGAR. Se escrever outra coisa, cancela e não apaga nada.
# No fim recriamos a base vazia, senão o resto do programa dava erro por não haver ficheiro.
def apagar_base_dados():
    print("\n--- Apagar base de dados ---")
    print("[ATENÇÃO] Isto apaga TODOS os produtos e categorias de forma permanente.")
    resposta = input("Para confirmar escreva APAGAR (qualquer outra coisa cancela): ").strip()
    if resposta != "APAGAR":
        print("Operação cancelada. Nada foi apagado.")
        return
    try:
        apagado = db.apagar_base_dados()
    except OSError as erro:
        print(f"[ERRO] Não foi possível apagar a base de dados: {erro}")
        return
    if not apagado:
        print("[AVISO] O ficheiro da base de dados não existia.")
    else:
        print("[OK] Base de dados apagada.")
    db.criar_tabelas()  # recria uma base vazia para o programa continuar a funcionar
    print("Foi criada uma base de dados nova e vazia.")


def main():
    db.criar_tabelas()
    while True:
        mostrar_menu()
        try:
            opcao = input("Escolha uma opção: ").strip()
            if opcao == "1":
                inserir()
            elif opcao == "2":
                listar()
            elif opcao == "3":
                pesquisar()
            elif opcao == "4":
                alterar()
            elif opcao == "5":
                eliminar()
            elif opcao == "6":
                rel.mostrar_alertas()
            elif opcao == "7":
                rel.relatorio_resumo()
            elif opcao == "8":
                apagar_base_dados()
            elif opcao == "0":
                print("Até à próxima!")
                break
            else:
                print("[ERRO] Opção inválida. Escolha um número entre 0 e 8.")
        except sqlite3.Error as erro:
            print(f"[ERRO] Problema na base de dados: {erro}")
        except (KeyboardInterrupt, EOFError):
            print("\nPrograma terminado pelo utilizador.")
            break


if __name__ == "__main__":
    main()
