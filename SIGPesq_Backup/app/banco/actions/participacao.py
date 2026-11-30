from app.banco.conexao import conexaoMySQL

# codigoProjeto, cpfParticipante, funcao, dataEntrada, dataSaida

def vincular(codigoProjeto, cpfParticipante, funcao, dataEntrada, dataSaida=None):
    funcoes = {
            "Bolsista": "B",
            "Colaborador": "L",
            "Coordenador": "C"
        }
    
    funcao = funcoes.get(funcao, funcao)

    if funcao == "C":
        raise ValueError(
            "O coordenador é definido no cadastro do projeto."
        )

    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    cursor.execute(
        "SELECT categoria FROM Participante WHERE cpf = %s",
        (cpfParticipante,)
    )

    resultado = cursor.fetchone()

    if resultado is None:
        cursor.close()
        conexao.close()
        raise ValueError("Participante não encontrado.")

    if funcao == "B":
        cursor.execute("""
            SELECT COUNT(*)
            FROM Participacao
            WHERE cpfParticipante = %s
            AND funcao = 'B'
        """, (cpfParticipante,))

        quantidade = cursor.fetchone()[0]

        if quantidade > 0:
            cursor.close()
            conexao.close()
            raise ValueError(
                "Este participante já é bolsista de outro projeto."
            )
    
    sql = """
        INSERT INTO Participacao (codigoProjeto, cpfParticipante, funcao, dataEntrada, dataSaida)
        VALUES (%s, %s, %s, %s, %s)
    """

    valores = (codigoProjeto, cpfParticipante, funcao, dataEntrada, dataSaida)

    cursor.execute(sql, valores)
    conexao.commit()

    cursor.close()
    conexao.close()

def consultarProjeto(codigoProjeto):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = """
        SELECT
            Participante.nome,
            Participacao.funcao,
            Participacao.dataEntrada,
            Participacao.dataSaida
        FROM Participacao
        INNER JOIN Participante
            ON Participacao.cpfParticipante = Participante.cpf
        WHERE Participacao.codigoProjeto = %s
    """

    cursor.execute(sql, (codigoProjeto,))
    resultado = cursor.fetchall()

    cursor.close()
    conexao.close()

    return resultado

def consultarParticipante(cpfParticipante):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = """
        SELECT Projeto.*, Participacao.*
        FROM Participacao
        INNER JOIN Participante
            ON Participacao.cpfParticipante = Participante.cpf
        WHERE Participacao.cpfParticipante = %s
    """

    cursor.execute(sql, (cpfParticipante,))
    resultado = cursor.fetchall()

    cursor.close()
    conexao.close()

    return resultado

def atualizar(codigoProjeto, cpfParticipante, funcao=None, dataEntrada=None, dataSaida=None):
    funcoes = {
            "Bolsista": "B",
            "Colaborador": "L",
            "Coordenador": "C"
        }
    
    funcao = funcoes.get(funcao, funcao)
    
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    cursor.execute(
        "SELECT cpfCoordenador FROM Projeto WHERE codigo = %s",
        (codigoProjeto,)
    )

    resultado = cursor.fetchone()

    if resultado is None:
        cursor.close()
        conexao.close()
        raise ValueError("Projeto não encontrado.")

    cpfCoordenador = resultado[0]

    if funcao is not None:
        if cpfParticipante == cpfCoordenador and funcao != "C":
            cursor.close()
            conexao.close()
            raise ValueError(
                "Não é possível alterar a função do coordenador."
            )

        if cpfParticipante != cpfCoordenador and funcao == "C":
            cursor.close()
            conexao.close()
            raise ValueError(
                "Este projeto já possui um coordenador."
            )

    if funcao == "B":
        cursor.execute("""
            SELECT COUNT(*)
            FROM Participacao
            WHERE cpfParticipante = %s
            AND funcao = 'B'
            AND codigoProjeto != %s
        """, (cpfParticipante, codigoProjeto))

        quantidade = cursor.fetchone()[0]

        if quantidade > 0:
            cursor.close()
            conexao.close()
            raise ValueError(
                "Este participante já é bolsista de outro projeto."
            )
    
    sql = """
        UPDATE Participacao
        SET 
            funcao = COALESCE(%s, funcao),
            dataEntrada = COALESCE(%s, dataEntrada),
            dataSaida = COALESCE(%s, dataSaida)
        WHERE codigoProjeto = %s AND cpfParticipante = %s;
    """

    valores = (funcao, dataEntrada, dataSaida, codigoProjeto, cpfParticipante)

    cursor.execute(sql, valores)
    conexao.commit()

    cursor.close()
    conexao.close()
