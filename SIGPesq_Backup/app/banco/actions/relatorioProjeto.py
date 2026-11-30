from app.banco.conexao import conexaoMySQL

# idRelatorio, dataSubmissao, conteudo, codigoProjeto


def criar(idRelatorio, dataSubmissao, conteudo,
          codigoProjeto, autores):

    # Valida os responsaveis
    if not autores:
        raise ValueError(
            "O relatório deve possuir pelo menos um responsável."
        )

    if len(autores) != len(set(autores)):
        raise ValueError("Existem responsáveis duplicados.")

    if not isinstance(conteudo, str) or not conteudo.strip():
        raise ValueError("O conteúdo do relatório é obrigatório.")

    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    try:
        conexao.start_transaction()

        # Verifica os vinculos dos responsaveis
        for cpf in autores:
            cursor.execute(
                """
                SELECT cpfParticipante
                FROM Participacao
                WHERE codigoProjeto = %s
                AND cpfParticipante = %s
                AND funcao IN ('B', 'L')
                FOR UPDATE
                """,
                (codigoProjeto, cpf)
            )

            if cursor.fetchone() is None:
                raise ValueError(
                    "Os responsáveis devem ser bolsistas "
                    "ou colaboradores do projeto."
                )

        # Cadastra o relatorio
        cursor.execute(
            """
            INSERT INTO RelatorioProjeto (
                idRelatorio, dataSubmissao,
                conteudo, codigoProjeto
            )
            VALUES (%s, %s, %s, %s)
            """,
            (idRelatorio, dataSubmissao,
             conteudo.strip(), codigoProjeto)
        )

        # Vincula os responsaveis
        cursor.executemany(
            """
            INSERT INTO RelatorioAutor (
                idRelatorio, cpfParticipante
            )
            VALUES (%s, %s)
            """,
            [(idRelatorio, cpf) for cpf in autores]
        )

        conexao.commit()

    except Exception:
        conexao.rollback()
        raise

    finally:
        cursor.close()
        conexao.close()

def consultar():
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = "SELECT * FROM RelatorioProjeto"

    cursor.execute(sql)
    resultado = cursor.fetchall()

    cursor.close()
    conexao.close()

    return resultado

def consultarId(idRelatorio):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = "SELECT * FROM RelatorioProjeto WHERE idRelatorio = %s"

    cursor.execute(sql, (idRelatorio,))
    resultado = cursor.fetchone()

    cursor.close()
    conexao.close()

    return resultado

def consultarProjeto(codigoProjeto):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = "SELECT * FROM RelatorioProjeto WHERE codigoProjeto = %s"

    cursor.execute(sql, (codigoProjeto,))
    resultado = cursor.fetchall()

    cursor.close()
    conexao.close()

    return resultado

def atualizar(idRelatorio, dataSubmissao=None, conteudo=None):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = """
        UPDATE RelatorioProjeto
        SET 
            dataSubmissao = COALESCE(%s, dataSubmissao),
            conteudo = COALESCE(%s, conteudo)
        WHERE idRelatorio = %s;
    """

    valores = (dataSubmissao, conteudo, idRelatorio)

    cursor.execute(sql, valores)
    conexao.commit()

    cursor.close()
    conexao.close()


def excluir(idRelatorio):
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

        # Exclui os vinculos dos responsaveis
        cursor.execute(
            """
            DELETE FROM RelatorioAutor
            WHERE idRelatorio = %s
            """,
            (idRelatorio,)
        )

        # Exclui o relatorio
        cursor.execute(
            """
            DELETE FROM RelatorioProjeto
            WHERE idRelatorio = %s
            """,
            (idRelatorio,)
        )

        conexao.commit()

    except Exception:
        conexao.rollback()
        raise

    finally:
        cursor.close()
        conexao.close()