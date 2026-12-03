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
        total = conn.execute("SELECT COUNT(*) FROM categorias").fetchone()[0]
        if total == 0:
            conn.executemany(
                "INSERT INTO categorias (nome) VALUES (?)",
                [(c,) for c in CATEGORIAS_INICIAIS],
            )
        conn.commit()
    finally:
        conn.close()


# ---------- CATEGORIAS ----------
def listar_categorias():
    return consultar("SELECT id, nome FROM categorias ORDER BY id")


# ---------- INSERÇÃO (R3) ----------
def inserir_produto(nome, categoria_id, quantidade, local, data_compra, data_validade):
    """Insere um produto. As datas chegam como objetos date e são guardadas em ISO (AAAA-MM-DD)."""
    novo_id, _ = executar(
        "INSERT INTO produtos (nome, categoria_id, quantidade, local, data_compra, data_validade) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (nome, categoria_id, quantidade, local, data_compra.isoformat(), data_validade.isoformat()),
    )
    return novo_id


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
    """Atualiza um produto. Devolve True se existia, False caso contrário."""
    _, linhas = executar(
        "UPDATE produtos SET nome=?, categoria_id=?, quantidade=?, local=?, "
        "data_compra=?, data_validade=? WHERE id=?",
        (nome, categoria_id, quantidade, local,
         data_compra.isoformat(), data_validade.isoformat(), produto_id),
    )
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
