"""
dados_exemplo.py - Preenche a base de dados com produtos de exemplo.
Uso: python dados_exemplo.py
"""
from datetime import date, timedelta
import database as db

# (nome, categoria_id, quantidade, local, dias desde a compra, dias até à validade)
EXEMPLOS = [
    ("Leite Meio-Gordo 1L", 1, 6, "Despensa", -10, 20),
    ("Iogurte Natural", 1, 4, "Frigorífico", -5, -2),
    ("Queijo Fatiado", 1, 1, "Frigorífico", -12, 3),
    ("Peito de Frango", 2, 2, "Congelador", -30, 60),
    ("Salmão Fresco", 2, 1, "Frigorífico", -2, 1),
    ("Maçãs", 3, 8, "Frigorífico", -6, 6),
    ("Alface", 3, 1, "Frigorífico", -8, -1),
    ("Arroz Agulha 1kg", 4, 2, "Despensa", -60, 300),
    ("Massa Esparguete", 4, 3, "Despensa", -40, 250),
    ("Pão de Forma", 4, 1, "Despensa", -4, 0),
    ("Atum em Lata", 5, 5, "Despensa", -90, 500),
    ("Gelado de Baunilha", 6, 1, "Congelador", -20, 120),
    ("Sumo de Laranja 1L", 7, 3, "Despensa", -15, 4),
    ("Detergente da Loiça", 8, 1, "Despensa", -100, 700),
    ("Detergente da Roupa", 8, 1, "Despensa", -200, 800),
    ("Papel Higiénico", 8, 12, "Despensa", -30, 365),
]


def popular(base=None):
    base = base or date.today()
    db.criar_tabelas()
    for nome, cat, qtd, local, d_compra, d_valid in EXEMPLOS:
        db.inserir_produto(nome, cat, qtd, local,
                           base + timedelta(days=d_compra), base + timedelta(days=d_valid))
    print(f"{len(EXEMPLOS)} produtos de exemplo inseridos.")


if __name__ == "__main__":
    popular()
