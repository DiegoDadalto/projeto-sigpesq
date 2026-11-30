-- SIGPesq - carga inicial para um banco de testes vazio.
-- Todos os nomes, e-mails e registros sao exemplos de teste.
-- CPFs gerados para testar o algoritmo, sem consulta a cadastros reais.
-- Categorias: D = Docente, E = Discente, T = Tecnico.
-- Situacoes: E = Em andamento, C = Concluido, A = Arquivado, X = Cancelado.
-- Funcoes: C = Coordenador, B = Bolsista, L = Colaborador.
-- Execute uma unica vez. Confirme com COMMIT somente apos verificar o resultado.
-- Se ocorrer qualquer erro, execute ROLLBACK na mesma conexao.

USE sigpesq;
START TRANSACTION;

-- 1. Participantes
INSERT INTO Participante (cpf, nome, emailInstitucional, categoria) VALUES
    ('00000000191', 'Ana Souza', 'ana@universidade.example', 'D'),
    ('00000000272', 'Bruno Lima', 'bruno@universidade.example', 'D'),
    ('00000000353', 'Carla Mendes', 'carla@universidade.example', 'E'),
    ('00000000434', 'Diego Alves', 'diego@universidade.example', 'E'),
    ('00000000515', 'Elisa Rocha', 'elisa@universidade.example', 'T'),
    ('00000000604', 'Fernanda Costa', 'fernanda@universidade.example', 'E');

-- 2. Projetos (todos iniciam em andamento)
INSERT INTO Projeto (codigo, titulo, descricao, dataInicio, dataTermino, situacao, cpfCoordenador) VALUES
    (1, 'Aprendizado de Máquina Aplicado', 'Estudo de modelos de aprendizado de máquina.', '2026-01-01', '2027-12-31', 'E', '00000000191'),
    (2, 'Bancos de Dados Distribuídos', 'Estudo de armazenamento e consultas distribuídas.', '2026-02-01', '2027-12-31', 'E', '00000000272'),
    (3, 'Robótica Educacional', 'Desenvolvimento de atividades de robótica para ensino.', '2026-03-01', '2027-12-31', 'E', '00000000191');

-- 3. Participacoes: um coordenador e ao menos outro participante por projeto.
INSERT INTO Participacao (codigoProjeto, cpfParticipante, funcao, dataEntrada, dataSaida) VALUES
    (1, '00000000191', 'C', '2026-01-01', NULL),
    (1, '00000000353', 'B', '2026-01-01', NULL),
    (2, '00000000272', 'C', '2026-02-01', NULL),
    (2, '00000000434', 'B', '2026-02-01', NULL),
    (2, '00000000353', 'L', '2026-02-01', NULL),
    (3, '00000000191', 'C', '2026-03-01', NULL),
    (3, '00000000515', 'L', '2026-03-01', NULL);

-- 4. Financiamentos: IDs explicitos para tornar a carga reproduzivel.
INSERT INTO Financiamento (idFinanciamento, agenciaFinanciadora, tipoFomento, valorTotal, inicioVigencia, fimVigencia) VALUES
    (1, 'CNPq', 'Bolsa', 24000.00, '2026-03-01', '2027-02-28'),
    (2, 'FAPES', 'Auxílio', 15000.00, '2026-04-01', '2027-03-31');

-- 5. Vinculos de financiamentos (o projeto 3 nao possui financiamento).
INSERT INTO ProjetoFinanciamento (codigoProjeto, idFinanciamento) VALUES
    (1, 1),
    (2, 1),
    (2, 2);

-- 6. Producoes cientificas
INSERT INTO ProducaoCientifica (idProducao, titulo, tipo, anoPublicacao, meioDivulgacao, codigoProjeto) VALUES
    (1, 'Classificação de Dados', 'Artigo', 2026, 'Congresso de teste', 1),
    (2, 'Análise de Consultas Distribuídas', 'Artigo', 2026, 'Revista de teste', 2),
    (3, 'Kit de Robótica Educacional', 'Software', 2026, 'Repositório de teste', 3);

-- 7. Autorias (toda producao possui autores cadastrados).
INSERT INTO Autoria (idProducao, cpfParticipante) VALUES
    (1, '00000000191'),
    (1, '00000000353'),
    (2, '00000000272'),
    (2, '00000000434'),
    (3, '00000000515');

-- 8. Relatorios
INSERT INTO RelatorioProjeto (idRelatorio, dataSubmissao, conteudo, codigoProjeto) VALUES
    (1, '2026-06-15', 'Registro de testes dos modelos e resultados preliminares.', 1),
    (2, '2026-07-15', 'Registro dos experimentos com consultas distribuídas.', 2),
    (3, '2026-08-15', 'Registro da montagem e dos testes do protótipo.', 3);

-- 9. Responsaveis pelos relatorios (bolsistas ou colaboradores do projeto).
INSERT INTO RelatorioAutor (idRelatorio, cpfParticipante) VALUES
    (1, '00000000353'),
    (2, '00000000434'),
    (2, '00000000353'),
    (3, '00000000515');

-- Conferencia da carga antes de confirmar a transacao.
SELECT 'Participante' AS tabela, COUNT(*) AS quantidade FROM Participante
UNION ALL SELECT 'Projeto', COUNT(*) FROM Projeto
UNION ALL SELECT 'Participacao', COUNT(*) FROM Participacao
UNION ALL SELECT 'Financiamento', COUNT(*) FROM Financiamento
UNION ALL SELECT 'ProjetoFinanciamento', COUNT(*) FROM ProjetoFinanciamento
UNION ALL SELECT 'ProducaoCientifica', COUNT(*) FROM ProducaoCientifica
UNION ALL SELECT 'Autoria', COUNT(*) FROM Autoria
UNION ALL SELECT 'RelatorioProjeto', COUNT(*) FROM RelatorioProjeto
UNION ALL SELECT 'RelatorioAutor', COUNT(*) FROM RelatorioAutor;

-- Se todas as insercoes forem bem-sucedidas e as quantidades corresponderem,
-- execute COMMIT; separadamente na mesma conexao.
COMMIT;