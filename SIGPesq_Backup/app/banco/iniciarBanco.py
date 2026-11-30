from app.banco.conexao import conexaoMySQL

def iniciaBanco():
    conexao = conexaoMySQL(database=None)
    cursor = conexao.cursor()

    cursor.execute("CREATE DATABASE IF NOT EXISTS sigpesq")

    cursor.close()
    conexao.close()

    conexao = conexaoMySQL()
    cursor = conexao.cursor()

    with open("app/banco/script.sql", "r", encoding="utf-8") as arquivo:
        script = arquivo.read()

    comandos = script.split(";")

    for comando in comandos:
        if comando.strip():
            cursor.execute(comando)

    cursor.close()
    conexao.close()