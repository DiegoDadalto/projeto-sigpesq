from app.banco.conexao import conexaoMySQL

# idRelatorio, cpfParticipante

def vincular(idRelatorio, cpfParticipante):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    try:
        conexao.start_transaction()

        # Identifica e bloqueia o relatorio
        cursor.execute(
            """
            SELECT codigoProjeto
            FROM RelatorioProjeto
            WHERE idRelatorio = %s
            FOR UPDATE
            """,
            (idRelatorio,)
        )

        resultado = cursor.fetchone()

        if resultado is None:
            raise ValueError("Relatório inexistente.")

        codigoProjeto = resultado[0]

        # Verifica se o participante pertence ao projeto
        # como bolsista ou colaborador
        cursor.execute(
            """
            SELECT cpfParticipante
            FROM Participacao
            WHERE codigoProjeto = %s
            AND cpfParticipante = %s
            AND funcao IN ('B', 'L')
            FOR UPDATE
            """,
            (codigoProjeto, cpfParticipante)
        )

        if cursor.fetchone() is None:
            raise ValueError(
                "O responsável deve ser bolsista "
                "ou colaborador do projeto."
            )

        # Verifica se o vinculo ja existe
        cursor.execute(
            """
            SELECT cpfParticipante
            FROM RelatorioAutor
            WHERE idRelatorio = %s
            AND cpfParticipante = %s
            """,
            (idRelatorio, cpfParticipante)
        )

        if cursor.fetchone() is not None:
            raise ValueError(
                "Participante já vinculado ao relatório."
            )

        # Realiza a vinculacao
        cursor.execute(
            """
            INSERT INTO RelatorioAutor (
                idRelatorio, cpfParticipante
            )
            VALUES (%s, %s)
            """,
            (idRelatorio, cpfParticipante)
        )

        conexao.commit()

    except Exception:
        conexao.rollback()
        raise

    finally:
        cursor.close()
        conexao.close()

def consultarRelatorio(idRelatorio):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = """
        SELECT Participante.*
        FROM RelatorioAutor
        INNER JOIN Participante
            ON RelatorioAutor.cpfParticipante = Participante.cpf
        WHERE RelatorioAutor.idRelatorio = %s
    """

    cursor.execute(sql, (idRelatorio,))
    resultado = cursor.fetchall()

    cursor.close()
    conexao.close()

    return resultado

def consultarParticipante(cpfParticipante):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = """
        SELECT RelatorioProjeto.*, RelatorioAutor.*
        FROM RelatorioAutor
        INNER JOIN RelatorioProjeto
            ON RelatorioAutor.idRelatorio = RelatorioProjeto.idRelatorio
        WHERE RelatorioAutor.cpfParticipante = %s
    """

    cursor.execute(sql, (cpfParticipante,))
    resultado = cursor.fetchall()

    cursor.close()
    conexao.close()

    return resultado


def excluir(idRelatorio, cpfParticipante):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    try:
        conexao.start_transaction()

        # Bloqueia o relatorio durante a operacao
        cursor.execute(
            """
            SELECT idRelatorio
            FROM RelatorioProjeto
            WHERE idRelatorio = %s
            FOR UPDATE
            """,
            (idRelatorio,)
        )

        if cursor.fetchone() is None:
            raise ValueError("Relatório inexistente.")

        # Consulta os responsaveis pelo relatorio
        cursor.execute(
            """
            SELECT cpfParticipante
            FROM RelatorioAutor
            WHERE idRelatorio = %s
            FOR UPDATE
            """,
            (idRelatorio,)
        )

        autores = [linha[0] for linha in cursor.fetchall()]

        if cpfParticipante not in autores:
            raise ValueError(
                "Participante não vinculado ao relatório."
            )

        # Impede a exclusao do ultimo responsavel
        if len(autores) <= 1:
            raise ValueError(
                "O relatório deve possuir pelo menos "
                "um participante responsável."
            )

        # Exclui o vinculo
        cursor.execute(
            """
            DELETE FROM RelatorioAutor
            WHERE idRelatorio = %s
            AND cpfParticipante = %s
            """,
            (idRelatorio, cpfParticipante)
        )

        conexao.commit()

    except Exception:
        conexao.rollback()
        raise

    finally:
        cursor.close()
        conexao.close()