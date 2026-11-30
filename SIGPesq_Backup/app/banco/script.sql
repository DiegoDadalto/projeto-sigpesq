CREATE DATABASE IF NOT EXISTS sigpesq;
USE sigpesq;

CREATE TABLE IF NOT EXISTS Participante (
    cpf CHAR(11) NOT NULL PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    emailInstitucional VARCHAR(150) NOT NULL UNIQUE,
    categoria CHAR(1) NOT NULL,

    CHECK (categoria IN ('D', 'E', 'T'))
);

CREATE TABLE IF NOT EXISTS Projeto (
    codigo INT NOT NULL PRIMARY KEY,
    titulo VARCHAR(50) NOT NULL,
    descricao VARCHAR(250) NOT NULL,
    dataInicio DATE NOT NULL,
    dataTermino DATE NOT NULL,
    situacao CHAR(1) NOT NULL DEFAULT 'E',
    cpfCoordenador CHAR(11) NOT NULL,

    CHECK (codigo > 0),
    CHECK (dataTermino >= dataInicio),
    CHECK (situacao IN ('E', 'C', 'A', 'X')),

    FOREIGN KEY (cpfCoordenador) REFERENCES Participante(cpf)
);

CREATE TABLE IF NOT EXISTS Financiamento (
    idFinanciamento INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    agenciaFinanciadora VARCHAR(100) NOT NULL,
    tipoFomento VARCHAR(50) NOT NULL,
    valorTotal DECIMAL(12,2) NOT NULL,
    inicioVigencia DATE NOT NULL,
    fimVigencia DATE NOT NULL,

    CHECK (valorTotal > 0),
    CHECK (fimVigencia >= inicioVigencia)
);

CREATE TABLE IF NOT EXISTS ProducaoCientifica (
    idProducao INT NOT NULL PRIMARY KEY,
    titulo VARCHAR(50) NOT NULL,
    tipo VARCHAR(50) NOT NULL,
    anoPublicacao INT NOT NULL,
    meioDivulgacao VARCHAR(50) NOT NULL,
    codigoProjeto INT NOT NULL,

    CHECK (idProducao > 0),
    CHECK (anoPublicacao BETWEEN 1000 AND 9999),
    CHECK (CHAR_LENGTH(TRIM(titulo)) > 0),
    CHECK (CHAR_LENGTH(TRIM(tipo)) > 0),
    CHECK (CHAR_LENGTH(TRIM(meioDivulgacao)) > 0),

    FOREIGN KEY (codigoProjeto) REFERENCES Projeto(codigo)
);

CREATE TABLE IF NOT EXISTS RelatorioProjeto (
    idRelatorio INT NOT NULL PRIMARY KEY,
    dataSubmissao DATE NOT NULL,
    conteudo TEXT NOT NULL,
    codigoProjeto INT NOT NULL,

    CHECK (idRelatorio > 0),
    CHECK (CHAR_LENGTH(TRIM(conteudo)) > 0),

    FOREIGN KEY (codigoProjeto) REFERENCES Projeto(codigo)
);

CREATE TABLE IF NOT EXISTS Participacao (
    codigoProjeto INT NOT NULL,
    cpfParticipante CHAR(11) NOT NULL,
    funcao CHAR(1) NOT NULL,
    dataEntrada DATE NOT NULL,
    dataSaida DATE,

    CHECK (funcao IN ('C', 'B', 'L')),
    CHECK (dataSaida >= dataEntrada),

    PRIMARY KEY (codigoProjeto, cpfParticipante),
    FOREIGN KEY (codigoProjeto) REFERENCES Projeto(codigo),
    FOREIGN KEY (cpfParticipante) REFERENCES Participante(cpf)
);

CREATE TABLE IF NOT EXISTS Autoria (
    idProducao INT NOT NULL,
    cpfParticipante CHAR(11) NOT NULL,
    PRIMARY KEY (idProducao, cpfParticipante),
    FOREIGN KEY (idProducao) REFERENCES ProducaoCientifica(idProducao),
    FOREIGN KEY (cpfParticipante) REFERENCES Participante(cpf)
);

CREATE TABLE IF NOT EXISTS ProjetoFinanciamento (
    codigoProjeto INT NOT NULL,
    idFinanciamento INT NOT NULL,
    PRIMARY KEY (codigoProjeto, idFinanciamento),
    FOREIGN KEY (codigoProjeto) REFERENCES Projeto(codigo),
    FOREIGN KEY (idFinanciamento) REFERENCES Financiamento(idFinanciamento)
);

CREATE TABLE IF NOT EXISTS RelatorioAutor (
    idRelatorio INT NOT NULL,
    cpfParticipante CHAR(11) NOT NULL,
    PRIMARY KEY (idRelatorio, cpfParticipante),
    FOREIGN KEY (idRelatorio) REFERENCES RelatorioProjeto(idRelatorio),
    FOREIGN KEY (cpfParticipante) REFERENCES Participante(cpf)
);