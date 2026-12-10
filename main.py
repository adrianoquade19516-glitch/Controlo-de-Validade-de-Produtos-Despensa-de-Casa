"""
database.py - Camada de acesso à base de dados (SQLite).
Todas as operações SQL (INSERT, SELECT, UPDATE, DELETE) estão neste ficheiro.
"""
import os
import sqlite3

# Caminho do ficheiro da base de dados (pode ser alterado com a variável de ambiente DESPENSA_DB)
DB_PATH = os.environ.get(
    "DESPENSA_DB",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "despensa.db"),
)



# Explicação: isto é um "erro inventado por nós". Quando alguém tenta meter um
# produto com um nome que já existe, em vez de o programa rebentar, lançamos este erro
# e depois apanhamos com try/except para mostrar uma mensagem simples.
class NomeDuplicadoError(ValueError):
    """Já existe um produto com este nome."""


CATEGORIAS_INICIAIS = [
    "Laticínios", "Carnes e Peixe", "Frutas e Legumes", "Mercearia",
    "Conservas", "Congelados", "Bebidas", "Higiene e Limpeza", "Outros",
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS categorias (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS produtos (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    nome          TEXT    NOT NULL,
    categoria_id  INTEGER NOT NULL,
    quantidade    INTEGER NOT NULL CHECK (quantidade > 0),
    local         TEXT    NOT NULL,
    data_compra   TEXT    NOT NULL,
    data_validade TEXT    NOT NULL,
    CHECK (data_validade >= data_compra),
    FOREIGN KEY (categoria_id) REFERENCES categorias (id)
);
"""

# Explicação: um índice UNIQUE é uma regra da própria base de dados: "não deixes haver
# dois nomes iguais". COLLATE NOCASE faz com que "leite" e "Leite" contem como iguais.
# Mesmo que o nosso código Python falhe a verificação, a base de dados barra na mesma.
INDICE_NOME_UNICO = (
    "CREATE UNIQUE INDEX IF NOT EXISTS idx_produtos_nome_unico "
    "ON produtos (nome COLLATE NOCASE)"
)

# SELECT base: junta produtos com o nome da categoria
BASE_SELECT = """
SELECT p.id, p.nome, p.categoria_id, c.nome AS categoria, p.quantidade,
       p.local, p.data_compra, p.data_validade
FROM produtos p
JOIN categorias c ON p.categoria_id = c.id
"""


def ligar():
    """Abre uma ligação à base de dados com chaves estrangeiras ativas."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def executar(sql, params=()):
    """Executa INSERT/UPDATE/DELETE. Devolve (id_inserido, linhas_afetadas)."""
    conn = ligar()
    try:
        cur = conn.execute(sql, params)
        conn.commit()
        return cur.lastrowid, cur.rowcount
    finally:
        conn.close()


def consultar(sql, params=()):
    """Executa um SELECT e devolve uma lista de dicionários."""
    conn = ligar()
    try:
        return [dict(linha) for linha in conn.execute(sql, params).fetchall()]
    finally:
        conn.close()


def criar_tabelas():
    """Cria as tabelas (se não existirem) e preenche as categorias iniciais."""
    conn = ligar()
    try:
        conn.executescript(SCHEMA)
        try:
            conn.execute(INDICE_NOME_UNICO)
        except sqlite3.IntegrityError:
            print("[AVISO] A base de dados já tem produtos com nomes repetidos. "
                  "Elimine ou renomeie os repetidos para ativar a proteção na base de dados.")
        total = conn.execute("SELECT COUNT(*) FROM categorias").fetchone()[0]
        if total == 0:
            conn.executemany(
                "INSERT INTO categorias (nome) VALUES (?)",
                [(c,) for c in CATEGORIAS_INICIAIS],
            )
        conn.commit()
    finally:
        conn.close()


# Explicação: a base de dados é só um ficheiro (despensa.db). Para a apagar basta apagar
# esse ficheiro com os.remove(). Primeiro vemos se ele existe, senão dava erro.
def apagar_base_dados():
    """
    Apaga o ficheiro da base de dados do disco.
    Devolve True se foi apagado, False se o ficheiro não existia.
    Lança OSError se não for possível apagar (ex.: ficheiro em uso).
    """
    if not os.path.exists(DB_PATH):
        return False
    os.remove(DB_PATH)
    return True


# ---------- CATEGORIAS ----------
def listar_categorias():
    return consultar("SELECT id, nome FROM categorias ORDER BY id")


# ---------- INSERÇÃO (R3) ----------
def inserir_produto(nome, categoria_id, quantidade, local, data_compra, data_validade):
    """
    Insere um produto. As datas chegam como objetos date e são guardadas em ISO (AAAA-MM-DD).
    Lança NomeDuplicadoError se já existir um produto com o mesmo nome.
    """
    # 1.º passo: ver se o nome já existe (se sim, paramos aqui e damos erro)
    if existe_nome(nome):
        raise NomeDuplicadoError(f"Já existe um produto chamado '{nome}'.")
    try:
        novo_id, _ = executar(
            "INSERT INTO produtos (nome, categoria_id, quantidade, local, data_compra, data_validade) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (nome, categoria_id, quantidade, local, data_compra.isoformat(), data_validade.isoformat()),
        )
    # 2.º passo (segurança extra): se mesmo assim a base de dados recusar por nome
    # repetido, transformamos no nosso erro para o programa não crashar.
    except sqlite3.IntegrityError as erro:
        if "produtos.nome" in str(erro):
            raise NomeDuplicadoError(f"Já existe um produto chamado '{nome}'.") from erro
        raise
    return novo_id


# Explicação: esta função pergunta à base de dados "já existe alguém com este nome?".
# O lower() põe tudo em minúsculas para "Maçãs" e "maçãs" serem tratados como iguais.
# O ignorar_id serve para quando estamos a alterar: o produto não pode ser
# considerado repetido de si próprio.
def existe_nome(nome, ignorar_id=None):
    """True se já existir um produto com este nome (sem distinguir maiúsculas).
    'ignorar_id' serve para a alteração: o próprio produto não conta como repetido."""
    r = consultar(
        "SELECT id FROM produtos WHERE lower(nome) = lower(?) AND id IS NOT ?",
        (nome.strip(), ignorar_id),
    )
    return len(r) > 0


# ---------- CONSULTA (R4) ----------
def listar_produtos():
    return consultar(BASE_SELECT + " ORDER BY p.data_validade ASC, p.nome ASC")


def obter_produto(produto_id):
    resultado = consultar(BASE_SELECT + " WHERE p.id = ?", (produto_id,))
    return resultado[0] if resultado else None


def pesquisar_por_nome(termo):
    return consultar(
        BASE_SELECT + " WHERE p.nome LIKE ? ORDER BY p.data_validade ASC",
        (f"%{termo}%",),
    )


def listar_expirados(hoje_iso):
    return consultar(
        BASE_SELECT + " WHERE p.data_validade < ? ORDER BY p.data_validade ASC", (hoje_iso,)
    )


def listar_a_expirar(hoje_iso, limite_iso):
    return consultar(
        BASE_SELECT + " WHERE p.data_validade >= ? AND p.data_validade <= ? "
        "ORDER BY p.data_validade ASC",
        (hoje_iso, limite_iso),
    )


# ---------- ALTERAÇÃO (R5) ----------
def atualizar_produto(produto_id, nome, categoria_id, quantidade, local, data_compra, data_validade):
    """Atualiza um produto. Devolve True se existia, False caso contrário.
    Lança NomeDuplicadoError se o novo nome já pertencer a outro produto."""
    if existe_nome(nome, ignorar_id=produto_id):
        raise NomeDuplicadoError(f"Já existe um produto chamado '{nome}'.")
    try:
        _, linhas = executar(
            "UPDATE produtos SET nome=?, categoria_id=?, quantidade=?, local=?, "
            "data_compra=?, data_validade=? WHERE id=?",
            (nome, categoria_id, quantidade, local,
             data_compra.isoformat(), data_validade.isoformat(), produto_id),
        )
    except sqlite3.IntegrityError as erro:
        if "produtos.nome" in str(erro):
            raise NomeDuplicadoError(f"Já existe um produto chamado '{nome}'.") from erro
        raise
    return linhas > 0


# ---------- ELIMINAÇÃO (R6) ----------
def eliminar_produto(produto_id):
    """Elimina um produto. Devolve True se foi eliminado, False se o ID não existe."""
    _, linhas = executar("DELETE FROM produtos WHERE id = ?", (produto_id,))
    return linhas > 0


# ---------- ESTATÍSTICAS PARA RELATÓRIOS (R9) ----------
def contar_produtos():
    return consultar("SELECT COUNT(*) AS total, COALESCE(SUM(quantidade),0) AS unidades FROM produtos")[0]


def contar_por_categoria():
    return consultar(
        "SELECT c.nome AS categoria, COUNT(p.id) AS produtos, SUM(p.quantidade) AS unidades "
        "FROM produtos p JOIN categorias c ON p.categoria_id = c.id "
        "GROUP BY c.id ORDER BY produtos DESC, c.nome"
    )


def contar_por_local():
    return consultar(
        "SELECT local, COUNT(*) AS produtos, SUM(quantidade) AS unidades "
        "FROM produtos GROUP BY local ORDER BY produtos DESC"
    )
