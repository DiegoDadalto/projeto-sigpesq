import mysql.connector

def conexaoMySQL(database="sigpesq"):
    conexao = mysql.connector.connect(
        host="localhost",
        user="root",
        password="admin",
        database=database
    )

    return conexao