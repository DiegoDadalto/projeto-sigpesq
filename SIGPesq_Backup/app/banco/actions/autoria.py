from app.banco.conexao import conexaoMySQL

# idProducao, cpfParticipante

def vincular(idProducao, cpfParticipante):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = """
        INSERT INTO Autoria (idProducao, cpfParticipante)
        VALUES (%s, %s)
    """

    valores = (idProducao, cpfParticipante)

    cursor.execute(sql, valores)
    conexao.commit()

    cursor.close()
    conexao.close()

def consultarProducao(idProducao):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = """
        SELECT Participante.*
        FROM Autoria
        INNER JOIN Participante
            ON Autoria.cpfParticipante = Participante.cpf
        WHERE Autoria.idProducao = %s
    """

    cursor.execute(sql, (idProducao,))
    resultado = cursor.fetchall()

    cursor.close()
    conexao.close()

    return resultado

def consultarParticipante(cpfParticipante):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = """
        SELECT ProducaoCientifica.*, Autoria.*
        FROM Autoria
        INNER JOIN ProducaoCientifica
            ON Autoria.idProducao = ProducaoCientifica.idProducao
        WHERE Autoria.cpfParticipante = %s
    """

    cursor.execute(sql, (cpfParticipante,))
    resultado = cursor.fetchall()

    cursor.close()
    conexao.close()

    return resultado


def excluir(idProducao, cpfParticipante):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    try:
        conexao.start_transaction()

        # Bloqueia a producao durante a operacao
        cursor.execute(
            """
            SELECT idProducao
            FROM ProducaoCientifica
            WHERE idProducao = %s
            FOR UPDATE
            """,
            (idProducao,)
        )

        if cursor.fetchone() is None:
            raise ValueError("Produção científica inexistente.")

        # Consulta os autores da producao
        cursor.execute(
            """
            SELECT cpfParticipante
            FROM Autoria
            WHERE idProducao = %s
            FOR UPDATE
            """,
            (idProducao,)
        )

        autores = [linha[0] for linha in cursor.fetchall()]

        if cpfParticipante not in autores:
            raise ValueError("Autor não vinculado à produção.")

        if len(autores) <= 1:
            raise ValueError(
                "A produção científica deve possuir pelo menos um autor."
            )

        # Exclui o vinculo
        cursor.execute(
            """
            DELETE FROM Autoria
            WHERE idProducao = %s
            AND cpfParticipante = %s
            """,
            (idProducao, cpfParticipante)
        )

        conexao.commit()

    except Exception:
        conexao.rollback()
        raise

    finally:
        cursor.close()
        conexao.close()