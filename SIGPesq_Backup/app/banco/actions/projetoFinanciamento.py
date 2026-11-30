from app.banco.conexao import conexaoMySQL

# codigoProjeto, idFinanciamento

def vincular(codigoProjeto, idFinanciamento):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = """
        INSERT INTO ProjetoFinanciamento (codigoProjeto, idFinanciamento)
        VALUES (%s, %s)
    """

    valores = (codigoProjeto, idFinanciamento)

    cursor.execute(sql, valores)
    conexao.commit()

    cursor.close()
    conexao.close()

def consultarProjeto(codigoProjeto):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = """
        SELECT Financiamento.*
        FROM ProjetoFinanciamento
        INNER JOIN Financiamento
            ON ProjetoFinanciamento.idFinanciamento = Financiamento.idFinanciamento
        WHERE ProjetoFinanciamento.codigoProjeto = %s
    """

    cursor.execute(sql, (codigoProjeto,))
    resultado = cursor.fetchall()

    cursor.close()
    conexao.close()

    return resultado


def excluir(codigoProjeto, idFinanciamento):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    try:
        conexao.start_transaction()

        # Bloqueia o financiamento durante a operacao
        cursor.execute(
            """
            SELECT idFinanciamento
            FROM Financiamento
            WHERE idFinanciamento = %s
            FOR UPDATE
            """,
            (idFinanciamento,)
        )

        if cursor.fetchone() is None:
            raise ValueError("Financiamento inexistente.")

        # Consulta os projetos vinculados
        cursor.execute(
            """
            SELECT codigoProjeto
            FROM ProjetoFinanciamento
            WHERE idFinanciamento = %s
            FOR UPDATE
            """,
            (idFinanciamento,)
        )

        projetos = [linha[0] for linha in cursor.fetchall()]

        # Verifica se o vinculo existe
        if codigoProjeto not in projetos:
            raise ValueError(
                "O projeto não está vinculado ao financiamento."
            )

        # Impede a exclusao do ultimo vinculo
        if len(projetos) <= 1:
            raise ValueError(
                "O financiamento deve permanecer vinculado "
                "a pelo menos um projeto."
            )

        # Exclui o vinculo
        cursor.execute(
            """
            DELETE FROM ProjetoFinanciamento
            WHERE codigoProjeto = %s
            AND idFinanciamento = %s
            """,
            (codigoProjeto, idFinanciamento)
        )

        conexao.commit()

    except Exception:
        conexao.rollback()
        raise

    finally:
        cursor.close()
        conexao.close()
