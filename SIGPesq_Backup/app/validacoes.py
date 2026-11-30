
import re


def validar_cpf(cpf: str) -> bool:
    cpf = cpf.strip()

    # Valida o formato do CPF
    if not re.fullmatch(
        r"(?:[0-9]{11}|[0-9]{3}\.[0-9]{3}\.[0-9]{3}-[0-9]{2})",
        cpf
    ):
        return False

    # Remove a pontuacao
    digitos = re.sub(r"\D", "", cpf)

    # Verifica o tamanho e as sequencias repetidas
    if len(digitos) != 11 or len(set(digitos)) == 1:
        return False

    # Calcula um digito verificador
    def calcular_dv(base: str, peso_inicial: int) -> int:
        soma = sum(
            int(num) * (peso_inicial - idx)
            for idx, num in enumerate(base)
        )

        resto = soma % 11

        return 0 if resto < 2 else 11 - resto

    # Calcula os dois digitos verificadores
    dv1 = calcular_dv(digitos[:9], 10)
    dv2 = calcular_dv(digitos[:9] + str(dv1), 11)

    # Compara os digitos calculados com os informados
    return digitos[9] == str(dv1) and digitos[10] == str(dv2)


def validar_dados_participante(cpf, nome, email, categoria):

    # Valida e normaliza o CPF
    if not isinstance(cpf, str) or not validar_cpf(cpf):
        raise ValueError("CPF inválido.")

    cpf = cpf.strip().replace(".", "").replace("-", "")

    # Valida o nome
    if not isinstance(nome, str) or not nome.strip():
        raise ValueError("O nome é obrigatório.")

    nome = nome.strip()

    if len(nome) > 120:
        raise ValueError("O nome deve ter até 120 caracteres.")

    # Valida o e-mail
    if not isinstance(email, str) or not email.strip():
        raise ValueError("O e-mail institucional é obrigatório.")

    email = email.strip()

    if len(email) > 150:
        raise ValueError("O e-mail deve ter até 150 caracteres.")

    padraoEmail = (
        r"[a-zA-Z0-9_+-]+(\.[a-zA-Z0-9_+-]+)*@"
        r"([a-zA-Z0-9]([a-zA-Z0-9-]*[a-zA-Z0-9])?\.)+"
        r"[a-zA-Z]{2,}"
    )

    if not re.fullmatch(padraoEmail, email) or len(email.split("@")[0]) > 64:
        raise ValueError("Informe um e-mail válido.")

    # Valida a categoria
    if categoria not in ("Docente", "Discente", "Técnico"):
        raise ValueError("Categoria inválida.")

    return cpf, nome, email, categoria
