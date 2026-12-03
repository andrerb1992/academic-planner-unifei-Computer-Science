from typing import Any


def calcular_carga_horaria(
    disciplinas: dict[str, dict[str, Any]],
    aprovadas: set[str]
) -> int:
    return sum(
        int(disciplinas[codigo]["carga_horaria"])
        for codigo in aprovadas
        if codigo in disciplinas
    )


def calcular_integralizacao(
    disciplinas: dict[str, dict[str, Any]],
    aprovadas: set[str],
    regras_curso: dict[str, Any],
    atividades_complementares: int = 0,
    extensao: int = 0,
) -> dict[str, Any]:
    requisitos = regras_curso["requisitos_integralizacao"]
    cargas = {"obrigatorias": 0, "optativas": 0, "tcc": 0}

    for codigo in aprovadas:
        if codigo not in disciplinas:
            continue

        disciplina = disciplinas[codigo]
        categoria = disciplina.get("categoria")
        carga = int(disciplina.get("carga_horaria", 0))

        if categoria == "optativa":
            cargas["optativas"] += carga
        elif categoria == "tcc":
            cargas["tcc"] += carga
        else:
            cargas["obrigatorias"] += carga

    cargas["atividades_complementares"] = max(0, int(atividades_complementares))
    cargas["extensao"] = max(0, int(extensao))

    concluidas = {
        nome: min(cargas.get(nome, 0), int(exigido))
        for nome, exigido in requisitos.items()
    }
    total_exigido = int(regras_curso["carga_horaria_total"])
    total_concluido = min(sum(concluidas.values()), total_exigido)

    return {
        "cargas": cargas,
        "concluidas": concluidas,
        "total_concluido": total_concluido,
        "total_exigido": total_exigido,
        "percentual": 100 * total_concluido / total_exigido if total_exigido else 0.0,
        "integralizado": all(
            concluidas.get(nome, 0) >= int(exigido)
            for nome, exigido in requisitos.items()
        ),
    }


def horas_para_hora_aula(horas: float, minutos_hora_aula: int = 50) -> float:
    return float(horas) * 60 / minutos_hora_aula


def hora_aula_para_horas(hora_aula: float, minutos_hora_aula: int = 50) -> float:
    return float(hora_aula) * minutos_hora_aula / 60


def calcular_extensao(
    horas_no_curso: float,
    horas_livres: float,
    regras_curso: dict[str, Any],
) -> dict[str, Any]:
    minutos = int(regras_curso.get("minutos_hora_aula", 50))
    percentual_curso = float(regras_curso.get("extensao_minimo_no_curso_percentual", 50))

    exigido = hora_aula_para_horas(
        regras_curso["requisitos_integralizacao"]["extensao"], minutos
    )
    minimo_no_curso = exigido * percentual_curso / 100
    maximo_livre = exigido - minimo_no_curso

    horas_no_curso = max(0.0, float(horas_no_curso))
    horas_livres = max(0.0, float(horas_livres))
    livres_validas = min(horas_livres, maximo_livre)
    validas = horas_no_curso + livres_validas

    return {
        "exigido": exigido,
        "minimo_no_curso": minimo_no_curso,
        "maximo_livre": maximo_livre,
        "livres_desconsideradas": horas_livres - livres_validas,
        "validas": validas,
        "falta_no_curso": max(0.0, minimo_no_curso - horas_no_curso),
        "cumprido": validas >= exigido and horas_no_curso >= minimo_no_curso,
    }


def verificar_disciplina(
    codigo: str,
    disciplinas: dict[str, dict[str, Any]],
    aprovadas: set[str],
    selecionadas: set[str],
    carga_horaria_concluida: int
) -> dict[str, Any]:
    disciplina = disciplinas[codigo]

    pre_requisitos = disciplina.get("pre_requisitos", [])
    co_requisitos = disciplina.get("co_requisitos", [])
    carga_minima = disciplina.get("carga_horaria_minima", 0)

    requisitos_nao_cadastrados = [
        requisito
        for requisito in [*pre_requisitos, *co_requisitos]
        if requisito not in disciplinas
    ]

    pre_requisitos_pendentes = [
        requisito
        for requisito in pre_requisitos
        if requisito in disciplinas
        and requisito not in aprovadas
    ]

    co_requisitos_pendentes = [
        requisito
        for requisito in co_requisitos
        if requisito in disciplinas
        and requisito not in aprovadas
        and requisito not in selecionadas
    ]

    carga_horaria_pendente = max(
        0,
        carga_minima - carga_horaria_concluida
    )

    liberada = (
        not pre_requisitos_pendentes
        and not co_requisitos_pendentes
        and carga_horaria_pendente == 0
    )

    return {
        "liberada": liberada,
        "pre_requisitos_pendentes": pre_requisitos_pendentes,
        "co_requisitos_pendentes": co_requisitos_pendentes,
        "requisitos_nao_cadastrados": requisitos_nao_cadastrados,
        "carga_horaria_pendente": carga_horaria_pendente
    }


def obter_disciplinas_liberadas(
    disciplinas: dict[str, dict[str, Any]],
    aprovadas: set[str],
    selecionadas: set[str]
) -> set[str]:
    carga_concluida = calcular_carga_horaria(
        disciplinas,
        aprovadas
    )

    liberadas = set()

    for codigo in disciplinas:
        if codigo in aprovadas:
            continue

        resultado = verificar_disciplina(
            codigo=codigo,
            disciplinas=disciplinas,
            aprovadas=aprovadas,
            selecionadas=selecionadas,
            carga_horaria_concluida=carga_concluida
        )

        if resultado["liberada"]:
            liberadas.add(codigo)

    return liberadas


def obter_nomes(
    codigos: list[str],
    disciplinas: dict[str, dict[str, Any]]
) -> list[str]:
    return [
        disciplinas[codigo]["nome"]
        for codigo in codigos
        if codigo in disciplinas
    ]
