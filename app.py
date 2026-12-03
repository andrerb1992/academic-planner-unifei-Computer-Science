import json
import math
from pathlib import Path
from typing import Any

import streamlit as st

from regras import (
    calcular_carga_horaria,
    calcular_extensao,
    hora_aula_para_horas,
    horas_para_hora_aula,
    calcular_integralizacao,
    obter_disciplinas_liberadas,
    obter_nomes,
    verificar_disciplina,
)



BASE_DIR = Path(__file__).resolve().parent

ARQUIVO_DADOS = BASE_DIR / "disciplinas.json"
ARQUIVO_CSS = BASE_DIR / "estilos.css"
ARQUIVO_REGRAS_CURSO = BASE_DIR / "regras_curso.json"


st.set_page_config(
    page_title="Planejamento Acadêmico Ciência da Computação",
    page_icon="🎓",
    layout="wide",
)



@st.cache_data
def carregar_disciplinas() -> dict[str, dict[str, Any]]:
    if not ARQUIVO_DADOS.exists():
        st.error(
            f"Arquivo não encontrado: {ARQUIVO_DADOS}"
        )
        st.stop()

    try:
        with ARQUIVO_DADOS.open(
            "r",
            encoding="utf-8",
        ) as arquivo:
            disciplinas = json.load(arquivo)

    except json.JSONDecodeError as erro:
        st.error(
            "Erro de formatação no arquivo disciplinas.json."
        )

        st.code(
            str(erro),
            language="text",
        )

        st.stop()

    except OSError as erro:
        st.error(
            f"Não foi possível abrir disciplinas.json: {erro}"
        )
        st.stop()

    if not isinstance(disciplinas, dict):
        st.error(
            "O arquivo disciplinas.json deve conter um objeto JSON."
        )
        st.stop()

    return disciplinas


@st.cache_data
def carregar_regras_curso() -> dict[str, Any]:
    try:
        with ARQUIVO_REGRAS_CURSO.open("r", encoding="utf-8") as arquivo:
            regras = json.load(arquivo)
    except FileNotFoundError:
        st.error(f"Arquivo nao encontrado: {ARQUIVO_REGRAS_CURSO}")
        st.stop()
    except (json.JSONDecodeError, OSError) as erro:
        st.error(f"Nao foi possivel carregar regras_curso.json: {erro}")
        st.stop()

    requisitos = regras.get("requisitos_integralizacao")
    if not isinstance(requisitos, dict) or "carga_horaria_total" not in regras:
        st.error("O arquivo regras_curso.json possui uma estrutura invalida.")
        st.stop()

    return regras


def carregar_css() -> None:
    if not ARQUIVO_CSS.exists():
        st.warning(
            f"Arquivo de estilos não encontrado: {ARQUIVO_CSS}"
        )
        return

    try:
        css = ARQUIVO_CSS.read_text(
            encoding="utf-8"
        )

    except OSError as erro:
        st.warning(
            f"Não foi possível carregar estilos.css: {erro}"
        )
        return

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True,
    )



def inicializar_estado() -> None:
    if "aprovadas" not in st.session_state:
        st.session_state.aprovadas = set()

    if "disciplina_detalhada" not in st.session_state:
        st.session_state.disciplina_detalhada = None

    for chave in (
        "horas_complementares",
        "horas_extensao_curso",
        "horas_extensao_livre",
    ):
        if chave not in st.session_state:
            st.session_state[chave] = 0



def obter_status_disciplina(
    codigo: str,
    liberadas: set[str],
) -> str:
    if codigo in st.session_state.aprovadas:
        return "aprovada"

    if codigo in liberadas:
        return "liberada"

    return "bloqueada"


def obter_texto_cartao(
    codigo: str,
    disciplina: dict[str, Any],
    liberadas: set[str],
) -> str:
    nome = str(
        disciplina.get(
            "nome",
            "Disciplina sem nome",
        )
    )

    codigo_oficial = str(
        disciplina.get(
            "codigo_oficial",
            "",
        )
    ).strip()

    status = obter_status_disciplina(
        codigo=codigo,
        liberadas=liberadas,
    )

    partes = [nome]

    if codigo_oficial:
        partes.append(codigo_oficial)

    if status == "aprovada":
        partes.append("✅ Aprovada")

    elif status == "liberada":
        partes.append("Clique para marcar")

    else:
        partes.append("🔒 Bloqueada")

    return "\n\n".join(partes)


def limpar_detalhes() -> None:
    st.session_state.disciplina_detalhada = None



def clicar_disciplina(
    codigo: str,
    liberadas_no_clique: set[str],
) -> None:
    if codigo in st.session_state.aprovadas:
        st.session_state.aprovadas.remove(codigo)
        st.session_state.disciplina_detalhada = None
        return

    if codigo in liberadas_no_clique:
        st.session_state.aprovadas.add(codigo)
        st.session_state.disciplina_detalhada = None
        return

    st.session_state.disciplina_detalhada = codigo


def mostrar_status_requisito(feito: float, exigido: float) -> None:
    exigido_arredondado = math.ceil(exigido - 1e-9)
    st.progress(min(feito / exigido, 1.0) if exigido else 1.0)

    if feito >= exigido - 1e-9:
        excedente = feito - exigido_arredondado
        texto = f"✅ {exigido_arredondado} de {exigido_arredondado} h"
        if excedente > 0:
            texto += f" (excedente: {excedente:.0f} h)"
        st.caption(texto)
    else:
        st.caption(f"{feito:.0f} de {exigido_arredondado} h")



def mostrar_legenda() -> None:
    st.html(
        """
        <div class="legenda">
            <span class="legenda-item">
                <span
                    class="legenda-cor"
                    style="background-color:#d8f3c8;">
                </span>
                Aprovada
            </span>

            <span class="legenda-item">
                <span
                    class="legenda-cor"
                    style="background-color:#657b5d;">
                </span>
                Disponível e não marcada
            </span>

            <span class="legenda-item">
                <span
                    class="legenda-cor"
                    style="background-color:#555555;">
                </span>
                Bloqueada
            </span>
        </div>
        """
    )



def mostrar_detalhes(
    codigo: str,
    disciplinas: dict[str, dict[str, Any]],
    carga_concluida: int,
) -> None:
    if codigo not in disciplinas:
        return

    disciplina = disciplinas[codigo]

    resultado = verificar_disciplina(
        codigo=codigo,
        disciplinas=disciplinas,
        aprovadas=st.session_state.aprovadas,
        selecionadas=set(),
        carga_horaria_concluida=carga_concluida,
    )

    st.divider()

    titulo_coluna, fechar_coluna = st.columns(
        [8, 1]
    )

    with titulo_coluna:
        st.subheader(
            disciplina.get(
                "nome",
                "Disciplina",
            )
        )

    with fechar_coluna:
        st.button(
            "✕",
            key=f"fechar_detalhes_{codigo}",
            help="Fechar detalhes",
            use_container_width=True,
            on_click=limpar_detalhes,
        )

    coluna1, coluna2, coluna3 = st.columns(3)

    periodo = disciplina.get(
        "periodo",
        0,
    )

    carga_horaria = disciplina.get(
        "carga_horaria",
        0,
    )

    carga_minima = disciplina.get(
        "carga_horaria_minima",
        0,
    )

    coluna1.metric(
        "Período",
        f"{periodo}º",
    )

    coluna2.metric(
        "Carga horária",
        f"{carga_horaria} h/a",
    )

    coluna3.metric(
        "Carga mínima exigida",
        f"{carga_minima} h/a",
    )

    codigo_oficial = str(
        disciplina.get(
            "codigo_oficial",
            "",
        )
    ).strip()

    if codigo_oficial:
        st.write(
            f"**Código:** {codigo_oficial}"
        )

    pre_requisitos_pendentes = obter_nomes(
        resultado[
            "pre_requisitos_pendentes"
        ],
        disciplinas,
    )

    co_requisitos_pendentes = obter_nomes(
        resultado[
            "co_requisitos_pendentes"
        ],
        disciplinas,
    )

    if codigo in st.session_state.aprovadas:
        st.success(
            "Esta disciplina está marcada como aprovada."
        )

    elif resultado["liberada"]:
        st.success(
            "Todos os requisitos foram atendidos. "
            "O aluno pode cursar esta disciplina."
        )

    else:
        st.warning(
            "O aluno ainda não pode cursar esta disciplina."
        )

    if pre_requisitos_pendentes:
        st.error(
            "**Pré-requisitos pendentes:** "
            + ", ".join(
                pre_requisitos_pendentes
            )
        )

    if co_requisitos_pendentes:
        st.info(
            "**Co-requisitos pendentes:** "
            + ", ".join(
                co_requisitos_pendentes
            )
        )

    nao_cadastrados = resultado.get("requisitos_nao_cadastrados", [])

    if nao_cadastrados:
        st.warning(
            "**Requisito(s) citado(s) no PPC que não existem na matriz:** "
            + ", ".join(nao_cadastrados)
            + ". Não estão bloqueando a disciplina; aguardam validação da coordenação."
        )

    observacao = str(disciplina.get("observacao", "")).strip()

    if observacao:
        st.caption(f"Observação: {observacao}")

    carga_pendente = int(
        resultado.get(
            "carga_horaria_pendente",
            0,
        )
    )

    if carga_pendente > 0:
        st.warning(
            f"Faltam {carga_pendente} h/a para atingir "
            "a carga horária mínima exigida."
        )



def mostrar_matriz(
    disciplinas: dict[str, dict[str, Any]],
    liberadas: set[str],
) -> None:
    for periodo in range(1, 9):
        st.subheader(
            f"{periodo}º período"
        )

        disciplinas_periodo = [
            (codigo, dados)
            for codigo, dados in disciplinas.items()
            if int(
                dados.get(
                    "periodo",
                    0,
                )
            ) == periodo
        ]

        disciplinas_periodo.sort(
            key=lambda item: (
                int(
                    item[1].get(
                        "ordem",
                        999,
                    )
                ),
                str(
                    item[1].get(
                        "nome",
                        "",
                    )
                ),
            )
        )

        if not disciplinas_periodo:
            st.caption(
                "Nenhuma disciplina cadastrada."
            )
            continue

        quantidade_colunas = len(
            disciplinas_periodo
        )

        colunas = st.columns(
            quantidade_colunas
        )

        for coluna, (
            codigo,
            disciplina,
        ) in zip(
            colunas,
            disciplinas_periodo,
        ):
            status = obter_status_disciplina(
                codigo=codigo,
                liberadas=liberadas,
            )

            categoria = str(
                disciplina.get(
                    "categoria",
                    "humanas",
                )
            )

            texto_cartao = obter_texto_cartao(
                codigo=codigo,
                disciplina=disciplina,
                liberadas=liberadas,
            )

            chave_container = (
                f"cartao_{status}_{categoria}_{codigo}"
            )

            with coluna:
                with st.container(
                    key=chave_container
                ):
                    st.button(
                        texto_cartao,
                        key=f"botao_disciplina_{codigo}",
                        use_container_width=True,
                        on_click=clicar_disciplina,
                        args=(
                            codigo,
                            set(liberadas),
                        ),
                    )

        st.write("")



disciplinas = carregar_disciplinas()
regras_curso = carregar_regras_curso()

carregar_css()

inicializar_estado()



carga_concluida = calcular_carga_horaria(
    disciplinas=disciplinas,
    aprovadas=st.session_state.aprovadas,
)

liberadas = obter_disciplinas_liberadas(
    disciplinas=disciplinas,
    aprovadas=st.session_state.aprovadas,
    selecionadas=set(),
)

MINUTOS_HORA_AULA = int(regras_curso.get("minutos_hora_aula", 50))

extensao = calcular_extensao(
    horas_no_curso=st.session_state.horas_extensao_curso,
    horas_livres=st.session_state.horas_extensao_livre,
    regras_curso=regras_curso,
)

integralizacao = calcular_integralizacao(
    disciplinas=disciplinas,
    aprovadas=st.session_state.aprovadas,
    regras_curso=regras_curso,
    atividades_complementares=round(
        horas_para_hora_aula(
            st.session_state.horas_complementares, MINUTOS_HORA_AULA
        )
    ),
    extensao=round(horas_para_hora_aula(extensao["validas"], MINUTOS_HORA_AULA)),
)



st.markdown(
    """
    <h1 class="main-title">
        Planejamento Acadêmico — Ciência da Computação
    </h1>

    <p class="subtitle">
        Bacharelado em Inteligência Artificial
    </p>
    """,
    unsafe_allow_html=True,
)



coluna1, coluna2, coluna3, coluna4 = st.columns(4)

coluna1.metric(
    "Disciplinas aprovadas",
    len(st.session_state.aprovadas),
)

coluna2.metric(
    "Carga horária concluída",
    f"{carga_concluida} h/a",
)

coluna3.metric(
    "Disciplinas disponíveis",
    len(liberadas),
)

coluna4.metric(
    "Integralização do curso",
    f"{integralizacao['percentual']:.1f}%",
)

st.progress(
    min(integralizacao["percentual"] / 100, 1.0),
    text=(
        f"{integralizacao['total_concluido']} de "
        f"{integralizacao['total_exigido']} horas-aula integralizadas"
    ),
)


mostrar_legenda()



with st.sidebar:
    st.header("Ações")

    requisitos = regras_curso["requisitos_integralizacao"]

    st.subheader("Outros requisitos")
    st.caption(
        "Informe em **horas** (60 min), como aparece nos certificados. "
        "O app converte para horas-aula."
    )

    exigido_comp = hora_aula_para_horas(
        requisitos["atividades_complementares"], MINUTOS_HORA_AULA
    )
    horas_comp = st.number_input(
        "Atividades complementares (h)",
        min_value=0,
        step=1,
        key="horas_complementares",
    )
    mostrar_status_requisito(horas_comp, exigido_comp)

    st.markdown("**Extensão**")
    st.number_input(
        "Em atividades do curso (h)",
        min_value=0,
        step=1,
        key="horas_extensao_curso",
        help=(
            "Projeto de extensão registrado no curso, instrutor de cursos "
            "de computação ou organização de eventos (PPC, seção 15.6)."
        ),
    )
    st.number_input(
        "De livre escolha (h)",
        min_value=0,
        step=1,
        key="horas_extensao_livre",
        help=(
            "Outros programas, projetos, cursos/oficinas, eventos ou "
            "prestação de serviços. Contam no máximo "
            f"{extensao['maximo_livre']:.0f} h."
        ),
    )
    mostrar_status_requisito(extensao["validas"], extensao["exigido"])

    if extensao["falta_no_curso"] > 0 and extensao["validas"] > 0:
        st.warning(
            f"Faltam {extensao['falta_no_curso']:.0f} h de extensão em "
            f"atividades do curso (mínimo de {extensao['minimo_no_curso']:.0f} h)."
        )

    if extensao["livres_desconsideradas"] > 0:
        st.info(
            f"{extensao['livres_desconsideradas']:.0f} h de livre escolha "
            "não contam: o limite é "
            f"{extensao['maximo_livre']:.0f} h."
        )

    st.caption(
        f"PPC: {regras_curso['versao_ppc']} | "
        f"Frequência mínima: {regras_curso['frequencia_minima_percentual']}%"
    )

    st.divider()

    if st.button(
        "Limpar disciplinas aprovadas",
        key="limpar_disciplinas",
        use_container_width=True,
    ):
        st.session_state.aprovadas = set()
        st.session_state.disciplina_detalhada = None
        st.rerun()

    st.divider()

    st.subheader(
        "Disciplinas aprovadas"
    )

    aprovadas_ordenadas = sorted(
        st.session_state.aprovadas,
        key=lambda codigo: disciplinas[
            codigo
        ].get(
            "nome",
            "",
        ),
    )

    if aprovadas_ordenadas:
        for codigo in aprovadas_ordenadas:
            nome = disciplinas[codigo].get(
                "nome",
                codigo,
            )

            st.write(
                f"✅ {nome}"
            )

    else:
        st.caption(
            "Nenhuma disciplina foi marcada."
        )



mostrar_matriz(
    disciplinas=disciplinas,
    liberadas=liberadas,
)



if st.session_state.disciplina_detalhada:
    mostrar_detalhes(
        codigo=(
            st.session_state.disciplina_detalhada
        ),
        disciplinas=disciplinas,
        carga_concluida=carga_concluida,
    )
