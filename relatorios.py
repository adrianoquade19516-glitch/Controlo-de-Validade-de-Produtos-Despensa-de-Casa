"""
relatorios.py - Apresentação de tabelas, alertas de validade e relatório resumo (R9).
"""
from datetime import date, timedelta
import database as db

DIAS_ALERTA = 7  # um produto "a expirar" tem validade nos próximos 7 dias


def formatar_data(data):
    return data.strftime("%d/%m/%Y")


def calcular_estado(data_validade, hoje=None, dias_alerta=DIAS_ALERTA):
    """Devolve (estado, dias_restantes). Estado: EXPIRADO, A EXPIRAR ou OK."""
    hoje = hoje or date.today()
    dias = (data_validade - hoje).days
    if dias < 0:
        return "EXPIRADO", dias
    if dias <= dias_alerta:
        return "A EXPIRAR", dias
    return "OK", dias


def texto_estado(data_validade, hoje=None):
    estado, dias = calcular_estado(data_validade, hoje)
    if estado == "EXPIRADO":
        return f"EXPIRADO há {abs(dias)} dia(s)"
    if dias == 0:
        return "A EXPIRAR - expira HOJE"
    if estado == "A EXPIRAR":
        return f"A EXPIRAR em {dias} dia(s)"
    return f"OK ({dias} dias)"


def mostrar_produtos(produtos, hoje=None):
    if not produtos:
        print("Nenhum produto encontrado.")
        return
    print(f"{'ID':<4}{'Produto':<24}{'Categoria':<19}{'Qt.':<5}{'Local':<13}{'Validade':<12}Estado")
    print("-" * 95)
    for p in produtos:
        validade = date.fromisoformat(p["data_validade"])
        print(
            f"{p['id']:<4}{p['nome'][:22]:<24}{p['categoria'][:17]:<19}{p['quantidade']:<5}"
            f"{p['local']:<13}{formatar_data(validade):<12}{texto_estado(validade, hoje)}"
        )


def mostrar_alertas(hoje=None, dias=DIAS_ALERTA):
    hoje = hoje or date.today()
    limite = hoje + timedelta(days=dias)
    expirados = db.listar_expirados(hoje.isoformat())
    a_expirar = db.listar_a_expirar(hoje.isoformat(), limite.isoformat())

    print(f"\n=== PRODUTOS JÁ EXPIRADOS ({len(expirados)}) ===")
    mostrar_produtos(expirados, hoje)
    print(f"\n=== PRODUTOS A EXPIRAR NOS PRÓXIMOS {dias} DIAS ({len(a_expirar)}) ===")
    mostrar_produtos(a_expirar, hoje)


def relatorio_resumo(hoje=None):
    hoje = hoje or date.today()
    produtos = db.listar_produtos()
    totais = db.contar_produtos()

    estados = {"EXPIRADO": 0, "A EXPIRAR": 0, "OK": 0}
    for p in produtos:
        estado, _ = calcular_estado(date.fromisoformat(p["data_validade"]), hoje)
        estados[estado] += 1

    print("\n" + "=" * 50)
    print(f" RELATÓRIO DA DESPENSA - {formatar_data(hoje)}")
    print("=" * 50)
    print(f"Produtos registados : {totais['total']}")
    print(f"Unidades totais     : {totais['unidades']}")
    print(f"Expirados           : {estados['EXPIRADO']}")
    print(f"A expirar (<= {DIAS_ALERTA} dias): {estados['A EXPIRAR']}")
    print(f"Em bom estado       : {estados['OK']}")

    print("\nPor categoria:")
    for linha in db.contar_por_categoria():
        print(f"  {linha['categoria']:<20} {linha['produtos']} produto(s), {linha['unidades']} unidade(s)")

    print("\nPor local de armazenamento:")
    for linha in db.contar_por_local():
        print(f"  {linha['local']:<20} {linha['produtos']} produto(s), {linha['unidades']} unidade(s)")

    if produtos:
        proximo = next((p for p in produtos if p["data_validade"] >= hoje.isoformat()), None)
        if proximo:
            print(f"\nPróximo a expirar: {proximo['nome']} ({formatar_data(date.fromisoformat(proximo['data_validade']))})")
    print("=" * 50)
