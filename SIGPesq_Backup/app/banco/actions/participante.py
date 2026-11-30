from app.banco.conexao import conexaoMySQL

def criar(cpf, nome, email, categoria):
    categorias = {
        "Docente": "D",
        "Discente": "E",
        "Técnico": "T"
    }

    categoria = categorias.get(categoria, categoria)
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = """
        INSERT INTO Participante (cpf, nome, emailInstitucional, categoria)
        VALUES (%s, %s, %s, %s)
    """

    valores = (cpf, nome, email, categoria)

    try:
        cursor.execute(sql, valores)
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

    sql = "SELECT * FROM Participante"

    cursor.execute(sql)
    resultado = cursor.fetchall()

    cursor.close()
    conexao.close()

    return resultado

def consultarCPF(cpf):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = "SELECT * FROM Participante WHERE cpf = %s"

    cursor.execute(sql, (cpf,))
    resultado = cursor.fetchone()

    cursor.close()
    conexao.close()

    return resultado

def atualizar(cpf, nome=None, email=None, categoria=None):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = """
        UPDATE Participante
        SET 
            nome = COALESCE(%s, nome),
            emailInstitucional = COALESCE(%s, emailInstitucional),
            categoria = COALESCE(%s, categoria)
        WHERE cpf = %s;
    """

    valores = (nome, email, categoria, cpf)

    cursor.execute(sql, valores)
    conexao.commit()

    cursor.close()
    conexao.close()

def excluir(cpf):
    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    sql = "DELETE FROM Participante WHERE cpf = %s"

    cursor.execute(sql, (cpf,))
    conexao.commit()

    cursor.close()
    conexao.close()