from app.banco.conexao import conexaoMySQL

# codigo, titulo, descricao, dataInicio, dataTermino, situacao, cpfCoordenador

def criar(codigo, titulo, descricao, dataInicio, dataTermino,
          situacao, cpfCoordenador, cpfAdicional, funcaoAdicional):

    if cpfCoordenador == cpfAdicional:
        raise ValueError(
            "O participante adicional deve ser diferente do coordenador."
        )

    if funcaoAdicional not in ("B", "L"):
        raise ValueError("Função do participante adicional inválida.")

    conexao = conexaoMySQL()
    cursor = None

    try:
        conexao.start_transaction()
        cursor = conexao.cursor()

        # Verifica e bloqueia os participantes durante a transação.
        cursor.execute("""
            SELECT cpf, categoria
            FROM Participante
            WHERE cpf IN (%s, %s)
            ORDER BY cpf
            FOR UPDATE
        """, (cpfCoordenador, cpfAdicional))

        participantes = dict(cursor.fetchall())

        if participantes.get(cpfCoordenador) != "D":
            raise ValueError(
                "Somente docentes podem coordenar projetos."
            )

        if cpfAdicional not in participantes:
            raise ValueError("Participante adicional não encontrado.")

        # Preserva a validação de bolsistas já existente.
        if funcaoAdicional == "B":
            cursor.execute("""
                SELECT codigoProjeto
                FROM Participacao
                WHERE cpfParticipante = %s
                  AND funcao = 'B'
                LIMIT 1
                FOR UPDATE
            """, (cpfAdicional,))

            if cursor.fetchone() is not None:
                raise ValueError(
                    "Este participante já é bolsista de outro projeto."
                )

        # Cadastra o projeto.
        cursor.execute("""
            INSERT INTO Projeto
                (codigo, titulo, descricao, dataInicio,
                 dataTermino, situacao, cpfCoordenador)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (codigo, titulo, descricao, dataInicio,
              dataTermino, situacao, cpfCoordenador))

        # Vincula o coordenador e o participante adicional.
        cursor.executemany("""
            INSERT INTO Participacao
                (codigoProjeto, cpfParticipante, funcao,
                 dataEntrada, dataSaida)
            VALUES (%s, %s, %s, %s, %s)
        """, [
            (codigo, cpfCoordenador, "C", dataInicio, None),
            (codigo, cpfAdicional, funcaoAdicional, dataInicio, None)
        ])

        conexao.commit()

    except Exception:
        conexao.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()

        conexao.close()

def consultar():
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = "SELECT * FROM Projeto"

    cursor.execute(sql)
    resultado = cursor.fetchall()

    cursor.close()
    conexao.close()

    return resultado

def consultarCodigo(codigo):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = "SELECT * FROM Projeto WHERE codigo = %s"

    cursor.execute(sql, (codigo,))
    resultado = cursor.fetchone()

    cursor.close()
    conexao.close()

    return resultado


def consultarCPFcoordenador(cpfCoordenador):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = """
        SELECT codigo, titulo
        FROM Projeto
        WHERE cpfCoordenador = %s
    """

    cursor.execute(sql, (cpfCoordenador,))
    resultado = cursor.fetchall()

    cursor.close()
    conexao.close()

    return resultado


def atualizar(codigo, titulo=None, descricao=None, dataInicio=None, dataTermino=None, situacao=None, cpfCoordenador=None):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = """
        UPDATE Projeto
        SET 
            titulo = COALESCE(%s, titulo),
            descricao = COALESCE(%s, descricao),
            dataInicio = COALESCE(%s, dataInicio),
            dataTermino = COALESCE(%s, dataTermino),
            situacao = COALESCE(%s, situacao),
            cpfCoordenador = COALESCE(%s, cpfCoordenador)
        WHERE codigo = %s;
    """

    valores = (titulo, descricao, dataInicio, dataTermino, situacao, cpfCoordenador, codigo)

    cursor.execute(sql, valores)
    conexao.commit()

    cursor.close()
    conexao.close()

def excluir(codigo):
    conexao = conexaoMySQL()
    cursor = None

    try:
        conexao.start_transaction()
        cursor = conexao.cursor()

        # Verifica e bloqueia o projeto durante a transação.
        cursor.execute(
            "SELECT codigo FROM Projeto WHERE codigo = %s FOR UPDATE",
            (codigo,)
        )

        if cursor.fetchone() is None:
            raise ValueError("Projeto não encontrado.")

        # Exclui os vínculos de participação.
        cursor.execute(
            "DELETE FROM Participacao WHERE codigoProjeto = %s",
            (codigo,)
        )

        # Exclui o projeto.
        cursor.execute(
            "DELETE FROM Projeto WHERE codigo = %s",
            (codigo,)
        )

        conexao.commit()

    except Exception:
        conexao.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()

        conexao.close()