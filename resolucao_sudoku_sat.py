"""Modelagem e resolução de Sudoku usando lógica proposicional (CNF) e python-sat."""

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
