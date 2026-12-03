# 🎓 Academic Planner — UNIFEI

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![JSON](https://img.shields.io/badge/JSON-000000?style=for-the-badge&logo=json&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)
![Status](https://img.shields.io/badge/Status-Em%20desenvolvimento-yellow?style=for-the-badge)

## 📖 Sobre o projeto

O **Academic Planner** é uma aplicação web interativa desenvolvida para auxiliar estudantes no planejamento acadêmico e no acompanhamento da integralização curricular do curso de Ciência da Computação da Universidade Federal de Itajubá (UNIFEI) — Campus Itabira.

A ferramenta permite visualizar a matriz curricular, acompanhar disciplinas concluídas, identificar componentes curriculares disponíveis e verificar requisitos necessários para a conclusão do curso.

O sistema utiliza como referência o Projeto Pedagógico do Curso (PPC 2026 — ICT/Itabira, versão 2.1).

## 🎯 Objetivos

- Facilitar o planejamento da trajetória acadêmica dos estudantes.
- Disponibilizar uma representação interativa da matriz curricular.
- Automatizar a verificação de pré-requisitos e co-requisitos cadastrados.
- Auxiliar no acompanhamento da carga horária e da integralização curricular.
- Facilitar a identificação de pendências acadêmicas.

## ✨ Funcionalidades

- Matriz curricular interativa organizada por período.
- Marcação e desmarcação de disciplinas aprovadas.
- Identificação automática de disciplinas disponíveis e bloqueadas.
- Verificação de pré-requisitos e co-requisitos.
- Verificação de carga horária mínima.
- Acompanhamento do percentual de integralização curricular.
- Controle de atividades complementares.
- Controle de atividades de extensão.
- Acompanhamento de disciplinas optativas e Trabalho de Conclusão de Curso (TCC).
- Conversão automática entre horas e horas-aula.
- Interface gráfica com identificação visual das categorias curriculares.

## 📊 Estrutura curricular

A configuração atual considera uma matriz curricular distribuída em oito períodos, com 49 componentes cadastrados e carga horária total de 3.840 horas-aula.

| Componente curricular | Carga horária (h/a) |
|---|---:|
| Disciplinas obrigatórias | 2.304 |
| Disciplinas optativas | 256 |
| Trabalho de Conclusão de Curso | 360 |
| Atividades complementares | 536 |
| Atividades de extensão | 384 |
| **Total** | **3.840** |

## 🛠️ Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python | Desenvolvimento e implementação das regras acadêmicas |
| Streamlit | Desenvolvimento da aplicação web |
| JSON | Armazenamento da matriz curricular e das regras do curso |
| CSS | Estilização e personalização da interface |

## 📂 Estrutura do projeto

```text
academic-planner-unifei/
├── app.py
├── regras.py
├── disciplinas.json
├── regras_curso.json
├── estilos.css
├── requirements.txt
└── README.md
```

A arquitetura separa a interface gráfica, as regras de negócio e os dados curriculares, facilitando a manutenção, atualização e futura expansão para outros cursos de graduação.

## 🚀 Instalação e execução

### 1. Clone o repositório

```bash
git clone https://github.com/SEU-USUARIO/academic-planner-unifei.git
cd academic-planner-unifei
```

### 2. Instale as dependências

```bash
pip install -r requirements.txt
```

### 3. Execute a aplicação

```bash
streamlit run app.py
```

A aplicação estará disponível no navegador, normalmente no endereço:

```text
http://localhost:8501
```

## 📌 Como utilizar

1. Acesse a aplicação.
2. Selecione as disciplinas nas quais obteve aprovação.
3. Verifique as disciplinas liberadas automaticamente pelo sistema.
4. Consulte os requisitos das disciplinas bloqueadas.
5. Informe as horas de atividades complementares e de extensão.
6. Acompanhe seu progresso de integralização curricular.

## 🔄 Melhorias futuras

- Exportação do planejamento acadêmico em PDF.
- Importação e exportação do histórico de disciplinas.
- Persistência do progresso acadêmico.
- Simulação de matrícula por semestre.
- Visualização de dependências por meio de grafos.
- Suporte a diferentes matrizes curriculares.
- Suporte a outros cursos de graduação.
- Implementação de testes automatizados.

## 🤝 Contribuições

Sugestões, correções e propostas de melhorias são bem-vindas.

As contribuições podem ser realizadas por meio de Issues e Pull Requests no GitHub.

## ⚠️ Aviso

Esta aplicação possui caráter auxiliar e informativo, não substituindo os sistemas acadêmicos oficiais da UNIFEI ou as orientações da coordenação do curso.

As informações curriculares estão sujeitas a atualizações e validações institucionais. O progresso informado é mantido apenas durante a sessão de utilização da aplicação na versão atual.

## 👨‍💻 Autor

**André Brito**

Universidade Federal de Itajubá — UNIFEI  
Instituto de Ciências Tecnológicas — ICT  
Campus Itabira — Minas Gerais, Brasil
