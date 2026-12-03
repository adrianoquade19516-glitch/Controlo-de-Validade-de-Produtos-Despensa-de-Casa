-- Despensa Inteligente - estrutura da base de dados (SQLite)
PRAGMA foreign_keys = ON;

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
    data_compra   TEXT    NOT NULL,   -- formato AAAA-MM-DD
    data_validade TEXT    NOT NULL,   -- formato AAAA-MM-DD
    CHECK (data_validade >= data_compra),
    FOREIGN KEY (categoria_id) REFERENCES categorias (id)
);
