# SIGPesq

**Sistema de Gerenciamento de Projetos de Pesquisa Universitários**

Projeto acadêmico desenvolvido para a disciplina de Banco de Dados I, do curso de Ciência da Computação da Universidade Federal do Espírito Santo (UFES).

## Participantes:

- Diego Dadi Dadalto (2024200492)
- Júlia Passamani Aguiar Santos (2024200495)
- Lázaro Gagno Corrêa (2024200511)
- Sol Dias da Silva (2024201600)

## 1. Sobre o projeto

O SIGPesq tem como objetivo centralizar o gerenciamento de projetos de pesquisa universitários, seus participantes, financiamentos, produções científicas e relatórios. O sistema integra uma interface gráfica a um banco de dados relacional, buscando garantir a integridade e a rastreabilidade das informações.

## 2. Funcionalidades

- Cadastro e edição de participantes (docentes, discentes e técnicos);
- Cadastro de projetos com coordenador docente e participante adicional;
- Consulta de projetos por docente, visualização de detalhes, edição e exclusão de projetos;
- Alocação de participantes e consulta e edição dos vínculos de participação;
- Cadastro de financiamentos vinculados a um ou mais projetos;
- Cadastro de produções científicas com um ou mais autores;
- Cadastro e consulta de relatórios de projeto, com filtro por projeto e visualização do conteúdo e dos responsáveis.

A exclusão de projetos preserva os cadastros dos participantes e é impedida quando há outras dependências, como financiamentos, produções científicas ou relatórios. Os relatórios são registrados em formato textual; a interface não disponibiliza edição, exclusão ou anexos de relatórios.

## 3. Tecnologias utilizadas

| Tecnologia | Finalidade |
| --- | --- |
| Python | Implementação da aplicação e das regras de negócio |
| Tkinter | Interface gráfica desktop |
| MySQL | Banco de dados relacional |
| MySQL Connector/Python | Comunicação entre Python e MySQL |
| MySQL Workbench | Administração e consultas ao banco de dados |

## 4. Pré-requisitos

- Python 3 com Tkinter e pip disponíveis (ambiente utilizado nos testes: Python 3.15, conforme o ambiente local de desenvolvimento);
- MySQL Server instalado e em execução (versão utilizada nos testes: 8.4.13);
- MySQL Workbench, recomendado para executar os scripts e conferir os dados;
- Uma conta local do MySQL com permissões de criação do banco e das tabelas, além das operações de leitura e escrita.

As instruções a seguir foram elaboradas para Windows, utilizando PowerShell. Execute os comandos na pasta raiz do projeto, onde está o arquivo `main.py`.

## 5. Instalação e configuração

### 5.1. Preparar o ambiente Python

Extraia o arquivo compactado do projeto e abra a pasta `SIGPesq` em um terminal ou no VS Code.

Crie um ambiente virtual:

```powershell
python -m venv .venv
```

Ative o ambiente:

```powershell
.\.venv\Scripts\Activate.ps1
```

Instale as dependências:

```powershell
python -m pip install -r requirements.txt
```

Caso a política de execução do PowerShell impeça a ativação, é possível usar diretamente o interpretador do ambiente virtual, sem alterar a política do sistema:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 5.2. Configurar a conexão com o MySQL

Certifique-se de que o MySQL Server esteja em execução. No arquivo `app/banco/conexao.py`, ajuste as credenciais de acordo com o MySQL instalado na máquina em que o sistema será executado.

Exemplo de configuração local, mantendo a função de conexão do projeto:

```python
import mysql.connector


def conexaoMySQL(database="sigpesq"):
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="SUA_SENHA_LOCAL",
        database=database
    )
```

Substitua `SUA_SENHA_LOCAL` pela senha da sua própria conta MySQL. A configuração padrão usa a porta 3306; caso o servidor utilize outra porta, informe também o parâmetro `port`.

**Importante:** o arquivo entregue não deve conter uma senha pessoal real. A configuração das credenciais deve ser realizada localmente por quem executar o sistema.

### 5.3. Criar o banco de dados

A aplicação inicializa automaticamente o banco `sigpesq` e suas tabelas por meio de `app/banco/iniciarBanco.py` e `app/banco/script.sql` ao executar `main.py`.

Como alternativa, antes da primeira execução, abra o arquivo `app/banco/script.sql` no MySQL Workbench, conecte-se ao servidor e execute o script completo. Ele cria o banco e as nove tabelas, caso ainda não existam.

Não é necessário excluir ou recriar um banco que já contenha dados. O script de criação não substitui tabelas existentes.

### 5.4. Inserir os dados fictícios (recomendado para demonstração)

Com as tabelas criadas, abra `app/banco/dados.sql` no MySQL Workbench e execute o script em um banco vazio. O arquivo contém exemplos de participantes, projetos, participações, financiamentos, produções científicas e relatórios.

Ao final, confira se todas as inserções foram bem-sucedidas. Se o `COMMIT;` estiver comentado, execute-o separadamente na mesma conexão. Em caso de erro, execute `ROLLBACK;` em vez de confirmar a transação.

A carga inicial contém:

| Tabela | Registros |
| --- | ---: |
| Participante | 6 |
| Projeto | 3 |
| Participacao | 7 |
| Financiamento | 2 |
| ProjetoFinanciamento | 3 |
| ProducaoCientifica | 3 |
| Autoria | 5 |
| RelatorioProjeto | 3 |
| RelatorioAutor | 4 |
| **Total** | **36** |

Execute o script de dados apenas uma vez. Não o execute sobre um banco já populado, pois os identificadores da carga inicial são fixos e podem gerar conflitos.

### 5.5. Executar o sistema

Com o ambiente virtual ativo e o MySQL Server em execução, utilize:

```powershell
python main.py
```

Caso o ambiente virtual não esteja ativado, utilize:

```powershell
.\.venv\Scripts\python.exe main.py
```

A janela principal do SIGPesq será aberta. Utilize os botões do menu superior para acessar as funcionalidades. Não é necessário manter o MySQL Workbench aberto durante o uso da aplicação.

## 6. Roteiro rápido de demonstração

Após inserir os dados fictícios:

1. Na tela **Consulta de Projetos**, selecione Ana Souza para visualizar os projetos sob sua coordenação.
2. Consulte Bruno Lima e utilize **Ler mais** no projeto Bancos de Dados Distribuídos para conferir seus participantes e financiamentos.
3. Na tela **Lista de Participantes**, selecione um projeto para visualizar os vínculos e as funções.
4. Na tela **Relatórios**, clique em **Consultar Relatórios** e selecione um projeto para visualizar os relatórios, seus conteúdos e responsáveis.
5. Utilize as telas de cadastro para inserir novos registros, com identificadores ainda não utilizados.

Os dados cadastrados são armazenados no MySQL e permanecem disponíveis após o encerramento e a reabertura da aplicação.

## 7. Estrutura do projeto

```text
SIGPesq/
├── main.py                     # Ponto de entrada da aplicação
├── requirements.txt            # Dependências Python
├── README.md                   # Instruções de instalação e uso
└── app/
    ├── banco/
    │   ├── conexao.py           # Conexão com o MySQL
    │   ├── iniciarBanco.py      # Inicialização do banco
    │   ├── script.sql           # Criação do banco e das tabelas
    │   ├── dados.sql            # Carga inicial de dados fictícios
    │   └── actions/            # Operações de acesso ao banco
    ├── interface/              # Telas e navegação Tkinter
    │   ├── app.py
    │   ├── relatorios.py
    │   └── ...
    ├── imagens/                # Recursos gráficos
    ├── validacoes.py            # Funções de validação
    └── repositorio.py           # Repositórios e suporte aos testes anteriores
```

## 8. Integridade dos dados

A estrutura do banco utiliza chaves primárias, chaves estrangeiras, restrições de unicidade e restrições `CHECK`. As operações da aplicação complementam essas restrições com validações de dados e regras de negócio.

Entre os mecanismos utilizados estão a validação de CPF e e-mail, a verificação da categoria do coordenador, a prevenção de vínculos duplicados e as transações com `COMMIT` e `ROLLBACK` em operações que envolvem múltiplos registros.

## 9. Solução de problemas

| Problema | Verificação |
| --- | --- |
| `ModuleNotFoundError: No module named 'mysql'` | Instale as dependências no ambiente Python utilizado para executar o projeto. |
| `Access denied for user` | Confira o usuário e a senha em `app/banco/conexao.py`. |
| Falha de conexão com o MySQL | Confira se o MySQL Server está em execução e se o host e a porta estão corretos. |
| Erro ao localizar `app/banco/script.sql` | Execute a aplicação a partir da pasta raiz do projeto. |
| Erro de chave duplicada na carga inicial | Verifique se o script `dados.sql` já foi executado anteriormente. Não repita a carga sobre os mesmos registros. |

## 10. Equipe

- Diego Dadi Dadalto - 2024200492
- Júlia Passamani Aguiar Santos - 2024200495
- Lázaro Gagno Corrêa - 2024200511
- Sol Dias da Silva - 2024201600

**Disciplina:** Banco de Dados I  
**Curso:** Ciência da Computação — UFES  
**Professora:** Silvia das Dores Rissino  
**Semestre:** 2026/2