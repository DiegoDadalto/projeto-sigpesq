from app.banco.conexao import conexaoMySQL

# idFinanciamento, agenciaFinanciadora, tipoFomento, valorTotal, inicioVigencia, fimVigencia


def criar(agenciaFinanciadora, tipoFomento, valorTotal,
          inicioVigencia, fimVigencia, codigosProjetos):

    # Valida as regras de negocio
    if not codigosProjetos:
        raise ValueError(
            "Selecione pelo menos um projeto."
        )

    if len(codigosProjetos) != len(set(codigosProjetos)):
        raise ValueError("Existem projetos duplicados.")

    if valorTotal <= 0:
        raise ValueError("O valor do financiamento deve ser positivo.")

    if fimVigencia < inicioVigencia:
        raise ValueError(
            "O fim da vigência não pode ser anterior ao início."
        )

    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    try:
        conexao.start_transaction()

        # Cadastra o financiamento
        cursor.execute(
            """
            INSERT INTO Financiamento (
                agenciaFinanciadora, tipoFomento,
                valorTotal, inicioVigencia, fimVigencia
            )
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                agenciaFinanciadora, tipoFomento,
                valorTotal, inicioVigencia, fimVigencia
            )
        )

        # Recupera o identificador gerado pelo MySQL
        idFinanciamento = cursor.lastrowid

        # Vincula o financiamento aos projetos
        cursor.executemany(
            """
            INSERT INTO ProjetoFinanciamento (
                codigoProjeto, idFinanciamento
            )
            VALUES (%s, %s)
            """,
            [
                (codigo, idFinanciamento)
                for codigo in codigosProjetos
            ]
        )

        conexao.commit()

        return idFinanciamento

    except Exception:
        conexao.rollback()
        raise

    finally:
        cursor.close()
        conexao.close()

def consultar():
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = "SELECT * FROM Financiamento"

    cursor.execute(sql)
    resultado = cursor.fetchall()

    cursor.close()
    conexao.close()

    return resultado

def consultarId(idFinanciamento):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = "SELECT * FROM Financiamento WHERE idFinanciamento = %s"

    cursor.execute(sql, (idFinanciamento,))
    resultado = cursor.fetchone()

    cursor.close()
    conexao.close()

    return resultado

def consultarAgencia(agenciaFinanciadora):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = "SELECT * FROM Financiamento WHERE agenciaFinanciadora = %s"

    cursor.execute(sql, (agenciaFinanciadora,))
    resultado = cursor.fetchall()

    cursor.close()
    conexao.close()

    return resultado

def atualizar(idFinanciamento, agenciaFinanciadora=None, tipoFomento=None, valorTotal=None, inicioVigencia=None, fimVigencia=None):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = """
        UPDATE Financiamento
        SET 
            agenciaFinanciadora = COALESCE(%s, agenciaFinanciadora),
            tipoFomento = COALESCE(%s, tipoFomento),
            valorTotal = COALESCE(%s, valorTotal),
            inicioVigencia = COALESCE(%s, inicioVigencia),
            fimVigencia = COALESCE(%s, fimVigencia)
        WHERE idFinanciamento = %s;
    """

    valores = (agenciaFinanciadora, tipoFomento, valorTotal, inicioVigencia, fimVigencia, idFinanciamento)

    cursor.execute(sql, valores)
    conexao.commit()

    cursor.close()
    conexao.close()

def excluir(idFinanciamento):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = "DELETE FROM Financiamento WHERE idFinanciamento = %s"

    cursor.execute(sql, (idFinanciamento,))
    conexao.commit()

    cursor.close()
    conexao.close()