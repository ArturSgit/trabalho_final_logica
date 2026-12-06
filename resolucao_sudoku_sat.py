"""Resolução de sudoku, no caso todos os casos usando da lógica proposicional, usando python-sat."""
"""Feito Por Alice Rodrigues, Jean Oliveira e Artur de Sousa"""

from pysat.solvers import Glucose4


def criar_mapeamento():
    """Cria o mapeamento bidirecional entre proposições e inteiros (1..729).

    Formato da proposição: "{value}_{matrix_i}_{matrix_j}_{quadrant_i}_{quadrant_j}"
    onde:
      - quadrant_i, quadrant_j in {1, 2, 3}: posição do quadrante (bloco 3x3)
      - matrix_i, matrix_j in {1, 2, 3}: posição da célula dentro do quadrante
      - value in {1..9}: valor numérico da célula
    """
    mapping_to_int = {}
    mapping_from_int = {}
    counter = 1

    for quadrant_i in range(1, 4):
        for quadrant_j in range(1, 4):
            for matrix_i in range(1, 4):
                for matrix_j in range(1, 4):
                    for value in range(1, 10):
                        prop = f"{value}_{matrix_i}_{matrix_j}_{quadrant_i}_{quadrant_j}"
                        mapping_to_int[prop] = counter
                        mapping_from_int[counter] = prop
                        counter += 1

    return mapping_to_int, mapping_from_int


def regras_celulas(mapping_to_int):
    """Gera cláusulas garantindo exatamente um número (1..9) por célula."""
    clauses = []

    for qi in range(1, 4):
        for qj in range(1, 4):
            for mi in range(1, 4):
                for mj in range(1, 4):
                    # Pelo menos um valor na célula
                    clauses.append([
                        mapping_to_int[f"{v}_{mi}_{mj}_{qi}_{qj}"]
                        for v in range(1, 10)
                    ])
                    # No máximo um valor na célula
                    for v1 in range(1, 10):
                        for v2 in range(v1 + 1, 10):
                            lit1 = mapping_to_int[f"{v1}_{mi}_{mj}_{qi}_{qj}"]
                            lit2 = mapping_to_int[f"{v2}_{mi}_{mj}_{qi}_{qj}"]
                            clauses.append([-lit1, -lit2])

    return clauses


def regras_regioes(mapping_to_int):
    """Gera cláusulas garantindo os valores 1..9 em quadrantes, linhas e colunas."""
    clauses = []

    # 1. Regra dos quadrantes (blocos 3x3): qi e qj fixos, mi e mj variam
    for qi in range(1, 4):
        for qj in range(1, 4):
            for v in range(1, 10):
                clauses.append([
                    mapping_to_int[f"{v}_{mi}_{mj}_{qi}_{qj}"]
                    for mi in range(1, 4)
                    for mj in range(1, 4)
                ])

    # 2. Regra das linhas: qi e mi fixos, qj e mj variam
    for qi in range(1, 4):
        for mi in range(1, 4):
            for v in range(1, 10):
                clauses.append([
                    mapping_to_int[f"{v}_{mi}_{mj}_{qi}_{qj}"]
                    for qj in range(1, 4)
                    for mj in range(1, 4)
                ])

    # 3. Regra das colunas: qj e mj fixos, qi e mi variam
    for qj in range(1, 4):
        for mj in range(1, 4):
            for v in range(1, 10):
                clauses.append([
                    mapping_to_int[f"{v}_{mi}_{mj}_{qi}_{qj}"]
                    for qi in range(1, 4)
                    for mi in range(1, 4)
                ])

    return clauses


def adicionar_entrada(formula, mapping_to_int, tabuleiro):
    """Adiciona cláusulas unitárias para as células já preenchidas do tabuleiro 9x9."""
    for linha in range(9):
        for coluna in range(9):
            valor = tabuleiro[linha][coluna]
            if valor != 0:
                qi = (linha // 3) + 1
                mi = (linha % 3) + 1
                qj = (coluna // 3) + 1
                mj = (coluna % 3) + 1
                lit = mapping_to_int[f"{valor}_{mi}_{mj}_{qi}_{qj}"]
                formula.append([lit])


def resolver_sudoku(tabuleiro):
    """Modela e resolve um tabuleiro de Sudoku 9x9 usando Glucose4.

    Retorna uma matriz 9x9 com a solução ou None caso seja insatisfazível.
    """
    mapping_to_int, mapping_from_int = criar_mapeamento()

    formula = []
    formula.extend(regras_celulas(mapping_to_int))
    formula.extend(regras_regioes(mapping_to_int))
    adicionar_entrada(formula, mapping_to_int, tabuleiro)

    with Glucose4(bootstrap_with=formula) as solver:
        if not solver.solve():
            return None
        modelo = solver.get_model()

    resolvido = [[0] * 9 for _ in range(9)]
    for lit in modelo:
        if lit > 0:
            valor, mi, mj, qi, qj = map(int, mapping_from_int[lit].split("_"))
            linha = (qi - 1) * 3 + (mi - 1)
            coluna = (qj - 1) * 3 + (mj - 1)
            resolvido[linha][coluna] = valor

    return resolvido

def validar_solucao(tabuleiro):
    """Verifica se um tabuleiro 9x9 completo respeita todas as regras do Sudoku."""
    esperado = set(range(1, 10))

    for i in range(9):
        if set(tabuleiro[i]) != esperado:
            return False
        if {tabuleiro[r][i] for r in range(9)} != esperado:
            return False

    for qi in range(0, 9, 3):
        for qj in range(0, 9, 3):
            bloco = {
                tabuleiro[qi + mi][qj + mj]
                for mi in range(3)
                for mj in range(3)
            }
            if bloco != esperado:
                return False

    return True


def imprimir_sudoku(tabuleiro):
    """Imprime um tabuleiro 9x9 formatado com divisórias 3x3."""
    for i, linha in enumerate(tabuleiro):
        if i % 3 == 0 and i != 0:
            print("-" * 21)
        formatada = []
        for j, valor in enumerate(linha):
            if j % 3 == 0 and j != 0:
                formatada.append("|")
            formatada.append(str(valor) if valor != 0 else ".")
        print(" ".join(formatada))


if __name__ == "__main__":
    sudoku_enunciado = [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9],
    ]

    print("Sudoku de entrada:")
    imprimir_sudoku(sudoku_enunciado)
    print()

    solucao = resolver_sudoku(sudoku_enunciado)
    if solucao is None:
        print("Não existe solução para este Sudoku.")
    else:
        print("Sudoku resolvido:")
        imprimir_sudoku(solucao)
        print(f"\nSolução válida: {validar_solucao(solucao)}")
