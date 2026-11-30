"""
Camada de dados da parte "Alocação e Financiamentos".

Existem duas versões com os MESMOS métodos:
  - RepositorioMemoria: guarda tudo na memória, com dados de exemplo.
                        Serve para testar as telas sem precisar do MySQL.
  - RepositorioMySQL:   grava de verdade no banco (tabelas do dicionário de dados).

As telas só chamam os métodos; não sabem qual das duas está por trás.
Para trocar, basta mudar UMA linha no app.py (veja o final deste arquivo).

Colocar em: app/repositorio.py
"""
from datetime import date
from app.validacoes import validar_cpf, validar_dados_participante

FUNCOES = ["Bolsista", "Colaborador", "Coordenador"]


class ErroRegra(Exception):
    """Violação de regra de negócio. A mensagem é mostrada ao usuário."""


# ======================================================================
#  VERSÃO DE TESTE (memória)
# ======================================================================
class RepositorioMemoria:
    def __init__(self):
        # cpf -> (nome, categoria)
        self.participantes = {
            "11111111111": ("Ana Souza", "Docente"),
            "22222222222": ("Bruno Lima", "Docente"),
            "33333333333": ("Carla Mendes", "Discente"),
            "44444444444": ("Diego Alves", "Discente"),
            "55555555555": ("Elisa Rocha", "Técnico"),
        }
        # codigo -> (titulo, cpfCoordenador)
        self.projetos = {
            1: ("Aprendizado de Máquina Aplicado", "11111111111"),
            2: ("Bancos de Dados Distribuídos", "22222222222"),
            3: ("Robótica Educacional", "11111111111"),
        }
        self.detalhesProjetos = {}
        # cada item: (codigoProjeto, cpf, funcao, dataEntrada, dataSaida)
        self.participacoes = [
            (1, "11111111111", "Coordenador", date(2025, 3, 1), None),
            (1, "33333333333", "Bolsista", date(2025, 3, 10), None),

            (2, "22222222222", "Coordenador", date(2025, 5, 2), None),
            (2, "44444444444", "Colaborador", date(2025, 5, 2), None),

            (3, "11111111111", "Coordenador", date(2025, 6, 1), None),
            (3, "55555555555", "Colaborador", date(2025, 6, 1), None),
        ]
        self.emailsParticipantes = {
            "11111111111": "ana@universidade.example",
            "22222222222": "bruno@universidade.example",
            "33333333333": "carla@universidade.example",
            "44444444444": "diego@universidade.example",
            "55555555555": "elisa@universidade.example",
        }
        self.financiamentos = {}   # id -> dict
        self.vinculos = set()      # (codigoProjeto, idFinanciamento)
        self._proximoId = 1

    # ---------- consultas usadas nos menus ----------
    def listar_projetos(self):
        return sorted(((c, t) for c, (t, _) in self.projetos.items()), key=lambda x: x[1])

    def listar_projetos_por_docente(self, cpf):
        projetos = []

        for codigo, (titulo, cpfCoordenador) in self.projetos.items():

            if cpfCoordenador == cpf:
                projetos.append((codigo, titulo))

        return sorted(projetos, key=lambda projeto: projeto[1])

    def listar_participantes(self):
        return sorted(((cpf, n, cat) for cpf, (n, cat) in self.participantes.items()),
                      key=lambda x: x[1])
    
    def cadastrar_participante(self, cpf, nome, email, categoria):

        # Valida e normaliza os dados
        try:
            cpf, nome, email, categoria = validar_dados_participante(
                cpf, nome, email, categoria
            )
        except ValueError as erro:
            raise ErroRegra(str(erro)) from erro

        # Verifica se o CPF ja esta cadastrado
        if cpf in self.participantes:
            raise ErroRegra("CPF já cadastrado.")

        # Verifica se o e-mail ja esta cadastrado
        if any(
            endereco.casefold() == email.casefold()
            for endereco in self.emailsParticipantes.values()
        ):
            raise ErroRegra("E-mail já cadastrado.")

        # Armazena os dados do participante
        self.participantes[cpf] = (nome, categoria)
        self.emailsParticipantes[cpf] = email

    # Consulta um participante pelo CPF
    def buscar_participante_cpf(self, cpf):

        cpf = cpf.strip().replace(".", "").replace("-", "")

        if cpf not in self.participantes:
            return None

        nome, categoria = self.participantes[cpf]
        email = self.emailsParticipantes.get(cpf)

        return (cpf, nome, email, categoria)

    # Consulta participantes pelo nome
    def buscar_participantes_nome(self, nome):

        nome = nome.strip().casefold()
        resultados = []

        for cpf, participante in self.participantes.items():

            nome_participante, categoria = participante

            if nome in nome_participante.casefold():

                email = self.emailsParticipantes.get(cpf)

                resultados.append(
                    (cpf, nome_participante, email, categoria)
                )

        return sorted(resultados, key=lambda x: x[1])

    # Lista exclusivamente os docentes
    def listar_docentes(self):

        docentes = []

        for cpf, (nome, categoria) in self.participantes.items():

            if categoria == "Docente":
                docentes.append((cpf, nome))

        return sorted(docentes, key=lambda x: x[1])

    def cadastrar_projeto(self, codigo, titulo, descricao,
                          dataInicio, dataTermino, cpfCoordenador,
                          cpfAdicional=None, funcaoAdicional=None):
        # Valida o codigo do projeto
        if type(codigo) is not int or not 1 <= codigo <= 2147483647:
            raise ErroRegra("Informe um código inteiro positivo válido.")

        if codigo in self.projetos:
            raise ErroRegra("Código de projeto já cadastrado.")

        # Valida o titulo e a descricao
        titulo = titulo.strip()
        descricao = descricao.strip()

        if not titulo or len(titulo) > 50:
            raise ErroRegra("Informe um título de até 50 caracteres.")

        if not descricao or len(descricao) > 250:
            raise ErroRegra("Informe uma descrição de até 250 caracteres.")

        # Valida as datas
        if type(dataInicio) is not date or type(dataTermino) is not date:
            raise ErroRegra("Informe as duas datas do projeto sem horário.")

        # Verifica os limites suportados pelo MySQL
        if not 1000 <= dataInicio.year <= 9999:
            raise ErroRegra(
                "O ano da data de início deve estar entre 1000 e 9999."
            )

        if not 1000 <= dataTermino.year <= 9999:
            raise ErroRegra(
                "O ano da data de término deve estar entre 1000 e 9999."
            )

        if dataTermino < dataInicio:
            raise ErroRegra("A data de término não pode ser anterior ao início.")

        # Verifica se o coordenador e um docente cadastrado
        participante = self.participantes.get(cpfCoordenador)

        if participante is None or participante[1] != "Docente":
            raise ErroRegra("Selecione um docente como coordenador (RN01).")

        
        # Valida o segundo participante
        if not cpfAdicional or cpfAdicional not in self.participantes:
            raise ErroRegra(
                "Selecione um segundo participante cadastrado."
            )

        if cpfAdicional == cpfCoordenador:
            raise ErroRegra(
                "O segundo participante deve ser diferente do coordenador."
            )

        if funcaoAdicional not in ("Bolsista", "Colaborador"):
            raise ErroRegra(
                "Selecione a função do segundo participante."
            )

        # Cadastra o projeto
        self.projetos[codigo] = (titulo, cpfCoordenador)

        try:
            # Aloca o coordenador
            self.alocar(
                codigo, cpfCoordenador,
                "Coordenador", dataInicio
            )

            # Aloca o segundo participante
            self.alocar(
                codigo, cpfAdicional,
                funcaoAdicional, dataInicio
            )

            self.detalhesProjetos[codigo] = {
                "descricao": descricao,
                "dataInicio": dataInicio,
                "dataTermino": dataTermino,
                "situacao": "Em andamento"
            }

        except Exception:
            # Desfaz todas as insercoes em caso de erro
            self.participacoes[:] = [
                p for p in self.participacoes if p[0] != codigo
            ]

            self.detalhesProjetos.pop(codigo, None)
            self.projetos.pop(codigo, None)

            raise

    # ---------- alocação ----------
    def alocar(self, codigoProjeto, cpf, funcao, dataEntrada, dataSaida=None):
        nome, categoria = self.participantes[cpf]

        if dataSaida is not None and dataSaida < dataEntrada:
            raise ErroRegra("A data de término não pode ser anterior à data de início.")

        if any(p[0] == codigoProjeto and p[1] == cpf for p in self.participacoes):
            raise ErroRegra(f"{nome} já está alocado(a) neste projeto.")

        if funcao == "Coordenador":
            if categoria != "Docente":
                raise ErroRegra("Só um Docente pode ser Coordenador (RN01).")
            if self.projetos[codigoProjeto][1] != cpf:
                raise ErroRegra("O coordenador deste projeto é outro docente. "
                                "Cada projeto tem um único coordenador (RN02).")

        if funcao == "Bolsista":
            for p in self.participacoes:
                if p[1] == cpf and p[2] == "Bolsista" and (p[4] is None or p[4] >= date.today()):
                    raise ErroRegra(f"{nome} já é bolsista em outro projeto (RN10). "
                                    "Neste projeto, aloque como Colaborador.")

        self.participacoes.append((codigoProjeto, cpf, funcao, dataEntrada, dataSaida))

    def listar_participacoes(self, codigoProjeto):
        """Retorna [(nome, funcao, dataEntrada, dataSaida), ...]"""
        linhas = []
        for cod, cpf, funcao, entrada, saida in self.participacoes:
            if cod == codigoProjeto:
                linhas.append((self.participantes[cpf][0], funcao, entrada, saida))
        return sorted(linhas, key=lambda l: (l[1] != "Coordenador", l[0]))

    # ---------- financiamentos ----------
    def cadastrar_financiamento(self, agencia, tipoFomento, valorTotal,
                                inicioVigencia, fimVigencia, codigosProjetos):
        if fimVigencia < inicioVigencia:
            raise ErroRegra("O fim da vigência não pode ser anterior ao início.")
        if not codigosProjetos:
            raise ErroRegra("Selecione ao menos um projeto para o financiamento.")
        idFin = self._proximoId
        self._proximoId += 1
        self.financiamentos[idFin] = dict(agencia=agencia, tipo=tipoFomento, valor=valorTotal,
                                          inicio=inicioVigencia, fim=fimVigencia)
        for cod in codigosProjetos:
            self.vinculos.add((cod, idFin))
        return idFin


# ======================================================================
#  VERSÃO REAL (MySQL)  —  ainda NÃO testada contra um banco de verdade
# ======================================================================
class RepositorioMySQL:
    def __init__(self, host="localhost", user="root", password="", database="sigpesq"):
        import mysql.connector          # pip install mysql-connector-python
        self._mysql = mysql.connector
        self._config = dict(host=host, user=user, password=password, database=database)

    def _conectar(self):
        return self._mysql.connect(**self._config)

    def _consultar(self, sql, params=()):
        con = self._conectar()
        try:
            cur = con.cursor()
            cur.execute(sql, params)
            return cur.fetchall()
        finally:
            con.close()

    # ---------- consultas usadas nos menus ----------
    def listar_projetos(self):
        return self._consultar("SELECT codigo, titulo FROM Projeto ORDER BY titulo")

    def listar_participantes(self):
        return self._consultar("SELECT CPF, nome, categoria FROM Participante ORDER BY nome")

    # ---------- alocação ----------
    def alocar(self, codigoProjeto, cpf, funcao, dataEntrada, dataSaida=None):
        if dataSaida is not None and dataSaida < dataEntrada:
            raise ErroRegra("A data de término não pode ser anterior à data de início.")

        con = self._conectar()
        try:
            cur = con.cursor()

            cur.execute("SELECT nome, categoria FROM Participante WHERE CPF = %s", (cpf,))
            linha = cur.fetchone()
            if linha is None:
                raise ErroRegra("Participante não cadastrado no sistema (RN06).")
            nome, categoria = linha

            cur.execute("SELECT 1 FROM Participacao WHERE codigoProjeto = %s AND cpfParticipante = %s",
                        (codigoProjeto, cpf))
            if cur.fetchone():
                raise ErroRegra(f"{nome} já está alocado(a) neste projeto.")

            if funcao == "Coordenador":
                if categoria != "Docente":
                    raise ErroRegra("Só um Docente pode ser Coordenador (RN01).")
                cur.execute("SELECT cpfCoordenador FROM Projeto WHERE codigo = %s", (codigoProjeto,))
                coord = cur.fetchone()
                if coord is None or coord[0] != cpf:
                    raise ErroRegra("O coordenador deste projeto é outro docente. "
                                    "Cada projeto tem um único coordenador (RN02).")

            if funcao == "Bolsista":
                cur.execute(
                    "SELECT 1 FROM Participacao "
                    "WHERE cpfParticipante = %s AND funcao = 'Bolsista' "
                    "AND (dataSaida IS NULL OR dataSaida >= CURDATE()) LIMIT 1", (cpf,))
                if cur.fetchone():
                    raise ErroRegra(f"{nome} já é bolsista em outro projeto (RN10). "
                                    "Neste projeto, aloque como Colaborador.")

            cur.execute(
                "INSERT INTO Participacao (codigoProjeto, cpfParticipante, funcao, dataEntrada, dataSaida) "
                "VALUES (%s, %s, %s, %s, %s)",
                (codigoProjeto, cpf, funcao, dataEntrada, dataSaida))
            con.commit()
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    def listar_participacoes(self, codigoProjeto):
        return self._consultar(
            "SELECT pt.nome, pa.funcao, pa.dataEntrada, pa.dataSaida "
            "FROM Participacao pa JOIN Participante pt ON pt.CPF = pa.cpfParticipante "
            "WHERE pa.codigoProjeto = %s "
            "ORDER BY (pa.funcao = 'Coordenador') DESC, pt.nome", (codigoProjeto,))

    # ---------- financiamentos ----------
    def cadastrar_financiamento(self, agencia, tipoFomento, valorTotal,
                                inicioVigencia, fimVigencia, codigosProjetos):
        if fimVigencia < inicioVigencia:
            raise ErroRegra("O fim da vigência não pode ser anterior ao início.")
        if not codigosProjetos:
            raise ErroRegra("Selecione ao menos um projeto para o financiamento.")

        con = self._conectar()
        try:
            cur = con.cursor()
            cur.execute(
                "INSERT INTO Financiamento (agenciaFinanciadora, tipoFomento, valorTotal, "
                "inicioVigencia, fimVigencia) VALUES (%s, %s, %s, %s, %s)",
                (agencia, tipoFomento, valorTotal, inicioVigencia, fimVigencia))
            idFin = cur.lastrowid
            cur.executemany(
                "INSERT INTO ProjetoFinanciamento (codigoProjeto, idFinanciamento) VALUES (%s, %s)",
                [(cod, idFin) for cod in codigosProjetos])
            con.commit()          # as duas inserções valem juntas ou não valem
            return idFin
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()


# Para usar o banco de verdade, no app.py troque:
#     repo = RepositorioMemoria()
# por:
#     repo = RepositorioMySQL(host="localhost", user="root", password="SUA_SENHA", database="sigpesq")
