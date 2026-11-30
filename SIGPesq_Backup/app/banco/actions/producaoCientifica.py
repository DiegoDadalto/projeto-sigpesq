from app.banco.conexao import conexaoMySQL

# idProducao, titulo, tipo, anoPublicacao, meioDivulgacao, codigoProjeto

def criar(idProducao, titulo, tipo, anoPublicacao, meioDivulgacao, codigoProjeto, autores):
    if isinstance(autores, (str, bytes)):
        raise ValueError("Informe uma lista de CPFs de autores.")
    autores = list(autores or ())
    if not autores:
        raise ValueError("A produção científica deve possuir pelo menos um autor.")
    if any(not isinstance(cpf, str) or len(cpf) != 11 or not cpf.isascii() or not cpf.isdecimal() for cpf in autores):
        raise ValueError("Informe os CPFs dos autores com 11 dígitos.")
    if len(autores) != len(set(autores)):
        raise ValueError("Existem autores duplicados.")

    conexao = conexaoMySQL()
    try:
        conexao.start_transaction()
        cursor = conexao.cursor()
        try:
            cursor.execute("""INSERT INTO ProducaoCientifica
                (idProducao, titulo, tipo, anoPublicacao, meioDivulgacao, codigoProjeto)
                VALUES (%s, %s, %s, %s, %s, %s)""",
                (idProducao, titulo, tipo, anoPublicacao, meioDivulgacao, codigoProjeto))
            cursor.executemany("INSERT INTO Autoria (idProducao, cpfParticipante) VALUES (%s, %s)",
                               [(idProducao, cpf) for cpf in autores])
            conexao.commit()
        finally:
            cursor.close()
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def consultar():
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = "SELECT * FROM ProducaoCientifica"

    cursor.execute(sql)
    resultado = cursor.fetchall()

    cursor.close()
    conexao.close()

    return resultado

def consultarId(idProducao):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = "SELECT * FROM ProducaoCientifica WHERE idProducao = %s"

    cursor.execute(sql, (idProducao,))
    resultado = cursor.fetchone()

    cursor.close()
    conexao.close()

    return resultado

def consultarProjeto(codigoProjeto):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = "SELECT * FROM ProducaoCientifica WHERE codigoProjeto = %s"

    cursor.execute(sql, (codigoProjeto,))
    resultado = cursor.fetchall()

    cursor.close()
    conexao.close()

    return resultado

def atualizar(idProducao, titulo=None, tipo=None, anoPublicacao=None, meioDivulgacao=None):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = """
        UPDATE ProducaoCientifica
        SET 
            titulo = COALESCE(%s, titulo),
            tipo = COALESCE(%s, tipo),
            anoPublicacao = COALESCE(%s, anoPublicacao),
            meioDivulgacao = COALESCE(%s, meioDivulgacao)
        WHERE idProducao = %s;
    """

    valores = (titulo, tipo, anoPublicacao, meioDivulgacao, idProducao)

    cursor.execute(sql, valores)
    conexao.commit()

    cursor.close()
    conexao.close()

def excluir(idProducao):
    conexao = conexaoMySQL()
    try:
        conexao.start_transaction()
        cursor = conexao.cursor()
        try:
            cursor.execute("SELECT idProducao FROM ProducaoCientifica WHERE idProducao = %s FOR UPDATE", (idProducao,))
            if cursor.fetchone() is None:
                raise ValueError("Produção científica inexistente.")
            cursor.execute("DELETE FROM Autoria WHERE idProducao = %s", (idProducao,))
            cursor.execute("DELETE FROM ProducaoCientifica WHERE idProducao = %s", (idProducao,))
            conexao.commit()
        finally:
            cursor.close()
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()
