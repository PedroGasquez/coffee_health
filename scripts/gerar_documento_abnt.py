"""Gera o documento de análise impresso (A3) no padrão ABNT.

Uso, a partir da raiz do repositório:

    python scripts/gerar_documento_abnt.py          # gera o .docx
    python scripts/gerar_documento_abnt.py --pdf    # atualiza sumário/listas e exporta o PDF (Windows + Word)

Os resultados descritos vêm de notebooks/analise_coffee_health_v1.ipynb; as figuras
de docs/documento/figuras/ são as saídas desse notebook.
"""

import os
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from abnt import RAIZ, TAMANHO_TABELA_LARGA, TAMANHO_TABELA_MEDIA, DocumentoABNT

# Identificação do trabalho (pode ser redefinida no .env)
INSTITUICAO = os.getenv("DOC_INSTITUICAO", "Centro Universitário Curitiba - UniCuritiba")
CURSO = os.getenv("DOC_CURSO", "Engenharia de Software")
UNIDADE_CURRICULAR = os.getenv("DOC_UNIDADE_CURRICULAR", "Análise de Dados e Big Data")
PROFESSOR = os.getenv("DOC_PROFESSOR", "Flavio Henrique da Silva")
CIDADE = os.getenv("DOC_CIDADE", "Curitiba/PR")
ANO = os.getenv("DOC_ANO", "2026")
DATA_ACESSO = os.getenv("DOC_DATA_ACESSO", "28 nov. 2026")
AUTORES = [
    autor.strip()
    for autor in os.getenv(
        "DOC_AUTORES",
        "Gabriel Strapasson Correa – RA 172514058;"
        "Otávio Lorenzo de Freitas Siqueira – RA 172516411;"
        "Pedro Henrique de Lima Gasquez – RA 172514130;"
        "Pedro Henrique Nicolotti Marcondes da Silveira – RA 172616316;"
        "Rodriggo Miranda – RA 172512065",
    ).split(";")
]

# Espaços verticais da capa e da folha de rosto, em pontos
CAPA_ANTES_AUTORES_PT = float(os.getenv("DOC_CAPA_ANTES_AUTORES_PT", "54"))
CAPA_ANTES_TITULO_PT = float(os.getenv("DOC_CAPA_ANTES_TITULO_PT", "108"))
CAPA_ANTES_LOCAL_PT = float(os.getenv("DOC_CAPA_ANTES_LOCAL_PT", "290"))
ROSTO_ANTES_TITULO_PT = float(os.getenv("DOC_ROSTO_ANTES_TITULO_PT", "108"))
ROSTO_ANTES_NATUREZA_PT = float(os.getenv("DOC_ROSTO_ANTES_NATUREZA_PT", "54"))
ROSTO_ANTES_PROFESSOR_PT = float(os.getenv("DOC_ROSTO_ANTES_PROFESSOR_PT", "12"))
ROSTO_ANTES_LOCAL_PT = float(os.getenv("DOC_ROSTO_ANTES_LOCAL_PT", "245"))

# Diagrama do fluxo ETL
ETL_LARGURA_POL = float(os.getenv("DOC_ETL_LARGURA_POL", "10"))
ETL_ALTURA_POL = float(os.getenv("DOC_ETL_ALTURA_POL", "3.2"))
ETL_DPI = int(os.getenv("DOC_ETL_DPI", "200"))
ETL_LARGURA_CAIXA = float(os.getenv("DOC_ETL_LARGURA_CAIXA", "0.27"))
ETL_ALTURA_CAIXA = float(os.getenv("DOC_ETL_ALTURA_CAIXA", "0.8"))
ETL_FONTE_TITULO = float(os.getenv("DOC_ETL_FONTE_TITULO", "12"))
ETL_FONTE_TEXTO = float(os.getenv("DOC_ETL_FONTE_TEXTO", "9.5"))
FORMATO_PDF_WORD = int(os.getenv("DOC_FORMATO_PDF_WORD", "17"))  # wdExportFormatPDF

TITULO = "COFFEE & HEALTH"
SUBTITULO = "análise exploratória de dados sobre consumo de café, sono, estresse e saúde"
PASTA_SAIDA = RAIZ / "docs" / "documento"
PASTA_FIGURAS = PASTA_SAIDA / "figuras"
ARQUIVO_DOCX = PASTA_SAIDA / "Coffee_Health_Documento_ABNT.docx"
ARQUIVO_PDF = ARQUIVO_DOCX.with_suffix(".pdf")
FONTE_AUTORES = f"elaborada pelos autores ({ANO})."
FONTE_AUTORES_QUADRO = f"elaborado pelos autores ({ANO})."
FONTE_ENUNCIADO = f"adaptado de Estudo [...] ({ANO})."


def desenhar_fluxo_etl(caminho):
    """Desenha o fluxo de extração, transformação e carga descrito na seção 3.2."""
    etapas = [
        ("EXTRAÇÃO", "Leitura do arquivo CSV\ncom pd.read_csv\n\ndf_original preserva os\ndados como foram lidos", "#dbe9f6"),
        (
            "TRANSFORMAÇÃO",
            "1. Cópia de trabalho (df)\n2. Remoção de duplicados\n3. Ausentes: \"Não informado\"\n4. Ordenação dos ordinais\n5. Remoção do ID",
            "#fdebd0",
        ),
        ("CARGA", "DataFrame limpo (df)\n10.000 registros e 15 colunas\n\nBase de todas as\nanálises seguintes", "#dcefdc"),
    ]
    fig, ax = plt.subplots(figsize=(ETL_LARGURA_POL, ETL_ALTURA_POL))
    ax.set_axis_off()
    espaco = (1 - len(etapas) * ETL_LARGURA_CAIXA) / (len(etapas) - 1)
    base = (1 - ETL_ALTURA_CAIXA) / 2
    for indice, (nome, descricao, cor) in enumerate(etapas):
        x = indice * (ETL_LARGURA_CAIXA + espaco)
        ax.add_patch(
            FancyBboxPatch(
                (x, base), ETL_LARGURA_CAIXA, ETL_ALTURA_CAIXA,
                boxstyle="round,pad=0,rounding_size=0.02", facecolor=cor, edgecolor="#333333",
            )
        )
        centro = x + ETL_LARGURA_CAIXA / 2
        ax.text(centro, base + ETL_ALTURA_CAIXA * 0.86, nome, ha="center", va="center", fontsize=ETL_FONTE_TITULO, fontweight="bold")
        ax.text(centro, base + ETL_ALTURA_CAIXA * 0.40, descricao, ha="center", va="center", fontsize=ETL_FONTE_TEXTO)
        if indice < len(etapas) - 1:
            ax.annotate(
                "", xy=(x + ETL_LARGURA_CAIXA + espaco, 0.5), xytext=(x + ETL_LARGURA_CAIXA, 0.5),
                arrowprops={"arrowstyle": "-|>", "color": "#333333", "lw": 1.8},
            )
    ax.set_xlim(-0.01, 1.01)
    ax.set_ylim(0, 1)
    fig.savefig(caminho, dpi=ETL_DPI, bbox_inches="tight")
    plt.close(fig)


def elementos_pre_textuais(d):
    # Capa
    d.linha(INSTITUICAO.upper(), negrito=True)
    d.linha(CURSO.upper())
    for posicao, autor in enumerate(AUTORES):
        d.linha(autor.upper(), antes_pt=CAPA_ANTES_AUTORES_PT if posicao == 0 else 0)
    d.linha(f"{TITULO}:", negrito=True, antes_pt=CAPA_ANTES_TITULO_PT)
    d.linha(SUBTITULO)
    d.linha(CIDADE.upper(), antes_pt=CAPA_ANTES_LOCAL_PT)
    d.linha(ANO)

    # Folha de rosto
    for posicao, autor in enumerate(AUTORES):
        d.linha(autor.upper(), nova_pagina=posicao == 0)
    d.linha(f"{TITULO}:", negrito=True, antes_pt=ROSTO_ANTES_TITULO_PT)
    d.linha(SUBTITULO)
    d.natureza(
        f"Documento de análise do conjunto de dados apresentado à Unidade Curricular {UNIDADE_CURRICULAR}, "
        f"do curso de {CURSO} do {INSTITUICAO}, como requisito parcial da Avaliação A3 do 2º semestre "
        f"de {ANO}.",
        antes_pt=ROSTO_ANTES_NATUREZA_PT,
    )
    d.natureza(f"Professor: {PROFESSOR}.", antes_pt=ROSTO_ANTES_PROFESSOR_PT)
    d.linha(CIDADE.upper(), antes_pt=ROSTO_ANTES_LOCAL_PT)
    d.linha(ANO)

    # Resumo
    d.titulo_centralizado("RESUMO")
    d.bloco_simples(
        "Este trabalho apresenta a análise exploratória de um conjunto de dados sintético com 10.000 registros "
        "e 16 variáveis sobre consumo de café, sono, estresse e indicadores de saúde, desenvolvida como projeto "
        "semestral da Unidade Curricular Análise de Dados e Big Data. O objetivo foi descrever o conjunto de "
        "dados, responder às dez questões propostas no estudo de caso, formular e validar quatro novas hipóteses "
        "e avaliar a conformidade do tratamento com a Lei Geral de Proteção de Dados Pessoais (LGPD). A análise "
        "foi implementada em Python, em um Jupyter Notebook, com as bibliotecas pandas, matplotlib, seaborn, "
        "SciPy e scikit-learn, e organizada em um fluxo de extração, transformação e carga que preserva o arquivo "
        "original. Verificou-se que apenas a variável Health_Issues possui valores ausentes (59,41%) e que não há "
        "registros duplicados. O consumo de café e a quantidade de cafeína são praticamente redundantes "
        "(r = 0,9998); o consumo médio de café diminui à medida que a qualidade do sono melhora (2,98 no sono "
        "ruim contra 2,05 no excelente); e a média de horas de sono cai de 7,25 h no estresse baixo para 4,45 h "
        "no estresse alto. A árvore de decisão construída para prever a qualidade do sono obteve acurácia de "
        "56,40% e F1 macro de 0,18, equivalentes aos da classe majoritária, e nenhum outro classificador testado "
        "superou 32% de revocação macro. Quanto às hipóteses, confirmou-se a "
        "associação negativa, "
        "fraca e consistente, entre café e duração do sono; confirmou-se parcialmente a piora dos indicadores "
        "acima de 400 mg diários de cafeína, sem efeito de limiar; confirmou-se que a associação entre café e "
        "problemas de saúde desaparece quando se controla a qualidade do sono; e rejeitou-se a influência de "
        "tabagismo, álcool e atividade física sobre a saúde nesses dados. Conclui-se que os resultados descrevem "
        "associações próprias de dados sintéticos, sem valor de evidência clínica ou causal, e que a generalização "
        "da idade combinada à supressão de registros garante k-anonimato igual a 5 com a preservação de 97,63% "
        "da base."
    )
    d.palavras_chave(
        "Palavras-chave",
        "análise exploratória de dados; ETL; consumo de café; qualidade do sono; LGPD.",
    )

    # Abstract
    d.titulo_centralizado("ABSTRACT")
    d.bloco_simples(
        "This work presents the exploratory analysis of a synthetic dataset with 10,000 records and 16 variables "
        "on coffee consumption, sleep, stress and health indicators, developed as the semester project of the "
        "Data Analysis and Big Data course. The objective was to describe the dataset, answer the ten questions "
        "proposed in the case study, formulate and validate four new hypotheses and assess the compliance of the "
        "data processing with the Brazilian General Data Protection Law (LGPD). The analysis was implemented in "
        "Python, in a Jupyter Notebook, with the pandas, matplotlib, seaborn, SciPy and scikit-learn libraries, "
        "and organized as an extract, transform and load flow that preserves the original file. Only the "
        "Health_Issues variable has missing values (59.41%) and there are no duplicate records. Coffee intake "
        "and caffeine amount are practically redundant (r = 0.9998); mean coffee intake decreases as sleep "
        "quality improves (2.98 for poor sleep versus 2.05 for excellent sleep); and mean sleep duration drops "
        "from 7.25 h under low stress to 4.45 h under high stress. The decision tree built to predict sleep "
        "quality reached an accuracy of 56.40%, equivalent to that of the majority class. Regarding the "
        "hypotheses, the weak and consistent negative association between coffee and sleep duration was "
        "confirmed; the worsening of indicators above 400 mg of caffeine per day was partially confirmed, with "
        "no threshold effect; the association between coffee and health issues was shown to vanish when sleep "
        "quality is controlled; and the influence of smoking, alcohol and physical activity on health was "
        "rejected for these data. The results describe associations that are specific to synthetic data, with "
        "no clinical or causal value, and age generalization combined with record suppression ensures "
        "5-anonymity while preserving 97.63% of the dataset."
    )
    d.palavras_chave("Keywords", "exploratory data analysis; ETL; coffee consumption; sleep quality; LGPD.")

    # Listas e sumário
    d.titulo_centralizado("LISTA DE FIGURAS")
    d.lista_de("Figura")
    d.titulo_centralizado("LISTA DE QUADROS")
    d.lista_de("Quadro")
    d.titulo_centralizado("LISTA DE TABELAS")
    d.lista_de("Tabela")
    d.titulo_centralizado("SUMÁRIO")
    d.sumario()


def introducao(d):
    d.titulo("1 INTRODUÇÃO")
    d.paragrafo(
        "O café está entre as bebidas mais consumidas no mundo, e a cafeína, seu principal componente ativo, é "
        "frequentemente relacionada à duração e à qualidade do sono, ao estresse e a outros indicadores de saúde. "
        "Investigar essas relações em um conjunto de dados é uma oportunidade de aplicar, de forma integrada, os "
        "conceitos de análise exploratória de dados, de tratamento de dados e de proteção de dados pessoais "
        "estudados na Unidade Curricular Análise de Dados e Big Data."
    )
    d.paragrafo(
        "A análise exploratória de dados, proposta por Tukey (1977), consiste em examinar os dados por meio de "
        "medidas-resumo e de representações gráficas antes de qualquer modelagem formal, com o propósito de "
        "reconhecer padrões, valores atípicos e relações entre variáveis. É essa a abordagem adotada neste "
        "trabalho, que utiliza o arquivo synthetic_coffee_health_10000.csv, fornecido no estudo de caso da "
        "disciplina (Estudo [...], 2026)."
    )
    d.paragrafo(
        "O conjunto de dados é sintético, isto é, foi gerado artificialmente e nenhum de seus registros "
        "corresponde a uma pessoa real. Por essa razão, todos os resultados apresentados neste documento devem "
        "ser lidos como associações existentes nos dados analisados, e não como relações de causa e efeito nem "
        "como evidência clínica."
    )
    d.paragrafo(
        "O objetivo geral do trabalho é realizar a análise exploratória do conjunto de dados Coffee & Health. "
        "Os objetivos específicos são:"
    )
    d.alineas([
        "descrever as características, as variáveis e a qualidade do conjunto de dados;",
        "desenhar e executar o fluxo de extração, transformação e carga necessário para preparar os dados;",
        "responder às dez questões propostas no estudo de caso;",
        "formular quatro novas hipóteses e validá-las com evidências estatísticas;",
        "identificar os riscos éticos do tratamento e descrever a adequação do projeto à LGPD.",
    ])
    d.paragrafo(
        "O documento está organizado em sete seções. Após esta introdução, a seção 2 descreve o conjunto de "
        "dados; a seção 3 detalha os procedimentos realizados; a seção 4 apresenta a resolução das questões; a "
        "seção 5 formula e valida as hipóteses; a seção 6 trata da conformidade legal e ética; e a seção 7 reúne "
        "as conclusões."
    )


def descricao_do_dataset(d):
    d.titulo("2 DESCRIÇÃO DO CONJUNTO DE DADOS")
    d.titulo("2.1 CARACTERÍSTICAS GERAIS", 2)
    d.paragrafo(
        "O arquivo synthetic_coffee_health_10000.csv contém 10.000 registros e 16 colunas. Cada registro "
        "representa uma pessoa fictícia e reúne informações demográficas (idade, gênero, país e ocupação), "
        "comportamentais (consumo de café, cafeína, atividade física, tabagismo e consumo de álcool) e "
        "relacionadas à saúde (horas e qualidade do sono, índice de massa corporal, frequência cardíaca, nível "
        "de estresse e problemas de saúde)."
    )
    d.paragrafo(
        "Duas limitações de documentação, apontadas no próprio enunciado, condicionam a interpretação dos "
        "resultados: a unidade de Coffee_Intake não é explicitada no arquivo, embora os valores sejam "
        "compatíveis com xícaras por dia, e o período de referência de Physical_Activity_Hours não é informado "
        "(Estudo [...], 2026)."
    )

    d.titulo("2.2 VARIÁVEIS", 2)
    d.paragrafo(
        "O Quadro 1 apresenta o dicionário de dados. Além do tipo de armazenamento atribuído pela biblioteca "
        "pandas, cada variável foi classificada segundo o tipo de dado estatístico, pois é essa classificação "
        "que determina as medidas e os gráficos adequados a cada análise (Morettin; Bussab, 2017)."
    )
    d.quadro(
        "Dicionário de dados e classificação das variáveis",
        ["Variável", "Descrição", "Tipo no pandas", "Valores distintos", "Classificação"],
        [
            ["ID", "Identificador do registro", "int64", "10.000", "Identificador"],
            ["Age", "Idade, em anos", "int64", "59", "Numérica discreta"],
            ["Gender", "Gênero: Male, Female ou Other", "str", "3", "Categórica nominal"],
            ["Country", "País associado ao registro", "str", "20", "Categórica nominal"],
            ["Coffee_Intake", "Consumo de café (unidade não documentada)", "float64", "78", "Numérica contínua"],
            ["Caffeine_mg", "Cafeína, em miligramas", "float64", "4.277", "Numérica contínua"],
            ["Sleep_Hours", "Horas de sono", "float64", "71", "Numérica contínua"],
            ["Sleep_Quality", "Qualidade do sono: Poor, Fair, Good ou Excellent", "str", "4", "Categórica ordinal"],
            ["BMI", "Índice de massa corporal (IMC)", "float64", "220", "Numérica contínua"],
            ["Heart_Rate", "Frequência cardíaca, em batimentos por minuto", "int64", "58", "Numérica discreta"],
            ["Stress_Level", "Nível de estresse: Low, Medium ou High", "str", "3", "Categórica ordinal"],
            ["Physical_Activity_Hours", "Horas de atividade física (período não documentado)", "float64", "151", "Numérica contínua"],
            ["Health_Issues", "Problemas de saúde: Mild, Moderate ou Severe; possui valores ausentes", "str", "3", "Categórica ordinal"],
            ["Occupation", "Ocupação: Other, Service, Office, Student ou Healthcare", "str", "5", "Categórica nominal"],
            ["Smoking", "Indicador de tabagismo (0 = não; 1 = sim)", "int64", "2", "Binária"],
            ["Alcohol_Consumption", "Indicador de consumo de álcool (0 = não; 1 = sim)", "int64", "2", "Binária"],
        ],
        [3.9, 5.3, 1.8, 1.8, 3.2],
        FONTE_ENUNCIADO,
        tamanho=TAMANHO_TABELA_MEDIA,
        esquerda=(0, 1, 4),
    )
    d.paragrafo(
        "Quanto ao armazenamento, cinco colunas são inteiras (int64), cinco são decimais (float64) e seis são "
        "textuais. Quanto à natureza estatística, há cinco variáveis numéricas contínuas, duas numéricas "
        "discretas, três categóricas nominais, três categóricas ordinais, duas binárias e um identificador. As "
        "variáveis ordinais possuem ordem natural entre as categorias: Poor < Fair < Good < Excellent, em "
        "Sleep_Quality; Low < Medium < High, em Stress_Level; e Mild < Moderate < Severe, em Health_Issues."
    )


def procedimentos(d):
    d.titulo("3 PROCEDIMENTOS REALIZADOS")
    d.titulo("3.1 FERRAMENTAS E AMBIENTE", 2)
    d.paragrafo(
        "A solução foi desenvolvida na linguagem Python e é executada em um arquivo Jupyter Notebook, conforme "
        "as orientações do projeto. O Quadro 2 relaciona as bibliotecas utilizadas e a finalidade de cada uma."
    )
    d.quadro(
        "Bibliotecas utilizadas no projeto",
        ["Biblioteca", "Finalidade no projeto", "Referência"],
        [
            ["pandas", "Leitura do arquivo CSV e manipulação dos dados em *DataFrames*", "McKinney (2010)"],
            ["matplotlib", "Construção dos gráficos", "Hunter (2007)"],
            ["seaborn", "Gráficos estatísticos sobre o matplotlib", "Waskom (2021)"],
            ["SciPy", "Testes de correlação, teste *t*, qui-quadrado e análise de variância", "Virtanen *et al.* (2020)"],
            ["scikit-learn", "Separação entre treino e teste, árvore de decisão e regressão linear", "Pedregosa *et al.* (2011)"],
        ],
        [3.0, 9.0, 4.0],
        FONTE_AUTORES_QUADRO,
    )
    d.paragrafo(
        "Como boa prática de desenvolvimento, os valores fixos da análise, tais como a semente aleatória, a "
        "proporção de teste, os limites das faixas de consumo e o tamanho mínimo dos grupos no k-anonimato, "
        "ficam reunidos em uma célula de configuração no início do *notebook*, e não espalhados pelo código. O código é versionado em um "
        "repositório Git, e cada alteração é integrada por meio de *pull request*, o que mantém o histórico das "
        "decisões tomadas pelo grupo."
    )

    d.titulo("3.2 FLUXO DE EXTRAÇÃO, TRANSFORMAÇÃO E CARGA", 2)
    d.paragrafo(
        "A preparação dos dados seguiu um fluxo de extração, transformação e carga (ETL, do inglês *extract, "
        "transform, load*), no qual os dados são lidos da fonte, submetidos a regras de limpeza e de "
        "conformação e, por fim, disponibilizados para uso (Kimball; Caserta, 2004). A Figura 1 representa o "
        "fluxo adotado, e o Quadro 3 descreve cada passo."
    )
    d.figura(PASTA_FIGURAS / "fluxo_etl.png", "Fluxo de extração, transformação e carga dos dados", FONTE_AUTORES)
    d.quadro(
        "Etapas do fluxo de extração, transformação e carga",
        ["Fase", "Passo", "Procedimento"],
        [
            ["Extração", "Leitura", "A função pd.read_csv lê o arquivo para df_original. O arquivo CSV nunca é regravado."],
            ["Transformação", "1. Cópia", "Todas as alterações são feitas em df, cópia de df_original."],
            ["Transformação", "2. Duplicados", "O método drop_duplicates remove linhas repetidas, caso existam."],
            ["Transformação", "3. Ausentes", "Os valores ausentes de Health_Issues recebem o rótulo \"Não informado\"."],
            ["Transformação", "4. Ordinais", "Sleep_Quality, Stress_Level e Health_Issues passam a ter as categorias na ordem correta."],
            ["Transformação", "5. Anonimização", "A coluna ID é removida, pois identifica o registro e não é utilizada nas análises."],
            ["Carga", "*DataFrame* limpo", "O resultado fica em df, com 10.000 registros e 15 colunas, utilizado em todas as análises."],
        ],
        [3.0, 3.2, 9.8],
        FONTE_AUTORES_QUADRO,
    )
    d.paragrafo(
        "A higienização dos dados sensíveis para compartilhamento, que complementa a remoção do identificador "
        "com a generalização da idade e a supressão de registros raros, é apresentada na seção 6."
    )

    d.titulo("3.3 ANÁLISE EXPLORATÓRIA E TÉCNICAS ESTATÍSTICAS", 2)
    d.paragrafo(
        "Com os dados preparados, cada questão foi respondida por meio de contagens, de medidas-resumo "
        "calculadas por grupo e de gráficos adequados ao tipo das variáveis: gráficos de barras para comparar "
        "categorias, histograma para a distribuição de uma variável numérica, diagrama de dispersão para a "
        "relação entre duas variáveis numéricas, diagramas de caixa (*boxplots*) para comparar distribuições e "
        "mapa de calor para o cruzamento de duas variáveis categóricas."
    )
    d.paragrafo(
        "Sempre que pertinente, a média foi comparada à mediana. Como a média é sensível a valores extremos e "
        "a mediana não, a proximidade entre as duas indica que os resultados não são distorcidos por valores "
        "atípicos (Morettin; Bussab, 2017)."
    )
    d.paragrafo("Na validação das hipóteses, foram empregadas as seguintes técnicas, com nível de significância de 5%:")
    d.alineas([
        "coeficientes de correlação de Pearson e de Spearman, para medir a associação entre duas variáveis numéricas;",
        "regressão linear múltipla, para estimar a associação entre duas variáveis mantidas constantes as demais;",
        "teste *t* de Student para amostras independentes, para comparar as médias de dois grupos;",
        "teste qui-quadrado de independência, para verificar a associação entre duas variáveis categóricas;",
        "análise de variância (ANOVA) de um fator, para comparar as médias de três ou mais grupos;",
        "estratificação, para verificar se uma associação se mantém dentro de cada nível de uma terceira variável.",
    ])
    d.paragrafo(
        "Os procedimentos estão implementados no arquivo analise_coffee_health_v1.ipynb, do qual foram "
        "extraídas todas as tabelas e figuras deste documento."
    )

    d.titulo("3.4 USO DE INTELIGÊNCIA ARTIFICIAL GENERATIVA", 2)
    d.paragrafo(
        "Em atenção à transparência acadêmica, registra-se que ferramentas de inteligência artificial "
        "generativa, entre elas o assistente Claude (Anthropic, 2026), foram utilizadas como apoio em três "
        "atividades do projeto:"
    )
    d.alineas([
        "modelagem da apresentação em formato HTML, a partir das informações e dos achados elaborados pela equipe no *notebook*;",
        "busca de fontes bibliográficas para fundamentar as análises;",
        "apoio à redação e à formatação deste documento segundo as normas da ABNT, a partir dos resultados registrados no *notebook*.",
    ])
    d.paragrafo(
        "As análises, os achados e as hipóteses apresentados resultam do trabalho da equipe, desenvolvido no "
        "arquivo analise_coffee_health_v1.ipynb. Todo o conteúdo produzido com o apoio dessas ferramentas foi "
        "revisado pelos integrantes, que conferiram os números com as saídas do *notebook* e respondem "
        "integralmente pelo texto e pelas conclusões deste documento."
    )


def questoes(d):
    d.titulo("4 RESOLUÇÃO DAS QUESTÕES")
    d.paragrafo(
        "Esta seção responde às dez questões do estudo de caso (Estudo [...], 2026). Para cada questão, "
        "descrevem-se as ações realizadas, os resultados obtidos e a respectiva interpretação."
    )

    # ---------------------------------------------------------------- Q1
    d.titulo("4.1 QUESTÃO 1: CONHECENDO O CONJUNTO DE DADOS", 2)
    d.paragrafo(
        "A dimensão do conjunto de dados foi obtida com o atributo shape, e os tipos de armazenamento, com o "
        "atributo dtypes. O conjunto possui 10.000 registros e 16 colunas, cujos tipos e classificações constam "
        "do Quadro 1. As cinco primeiras linhas, exibidas pelo método head, estão reproduzidas na Tabela 1, "
        "transposta em razão da largura da página: cada coluna da tabela corresponde a um registro."
    )
    d.tabela(
        "Cinco primeiras linhas do conjunto de dados, com as variáveis dispostas em linhas",
        ["Variável", "Registro 1", "Registro 2", "Registro 3", "Registro 4", "Registro 5"],
        [
            ["ID", "1", "2", "3", "4", "5"],
            ["Age", "40", "33", "42", "53", "32"],
            ["Gender", "Male", "Male", "Male", "Male", "Female"],
            ["Country", "Germany", "Germany", "Brazil", "Germany", "Spain"],
            ["Coffee_Intake", "3,5", "1,0", "5,3", "2,6", "3,1"],
            ["Caffeine_mg", "328,1", "94,1", "503,7", "249,2", "298,0"],
            ["Sleep_Hours", "7,5", "6,2", "5,9", "7,3", "5,3"],
            ["Sleep_Quality", "Good", "Good", "Fair", "Good", "Fair"],
            ["BMI", "24,9", "20,0", "22,7", "24,7", "24,1"],
            ["Heart_Rate", "78", "67", "59", "71", "76"],
            ["Stress_Level", "Low", "Low", "Medium", "Low", "Medium"],
            ["Physical_Activity_Hours", "14,5", "11,0", "11,2", "6,6", "8,5"],
            ["Health_Issues", "NaN", "NaN", "Mild", "Mild", "Mild"],
            ["Occupation", "Other", "Service", "Office", "Other", "Student"],
            ["Smoking", "0", "0", "0", "0", "0"],
            ["Alcohol_Consumption", "0", "0", "0", "0", "1"],
        ],
        [4.5, 2.3, 2.3, 2.3, 2.3, 2.3],
        FONTE_AUTORES,
    )
    d.paragrafo(
        "O resumo estatístico das colunas numéricas, produzido pelo método describe, é apresentado na Tabela 2. "
        "A coluna ID foi omitida porque, sendo apenas um identificador, suas medidas não têm significado."
    )
    d.tabela(
        "Resumo estatístico das variáveis numéricas",
        ["Variável", "Média", "Desvio padrão", "Mínimo", "1º quartil", "Mediana", "3º quartil", "Máximo"],
        [
            ["Age", "34,95", "11,16", "18,00", "26,00", "34,00", "43,00", "80,00"],
            ["Coffee_Intake", "2,51", "1,45", "0,00", "1,50", "2,50", "3,50", "8,20"],
            ["Caffeine_mg", "238,41", "137,75", "0,00", "138,75", "235,40", "332,03", "780,30"],
            ["Sleep_Hours", "6,64", "1,22", "3,00", "5,80", "6,60", "7,50", "10,00"],
            ["BMI", "23,99", "3,91", "15,00", "21,30", "24,00", "26,60", "38,20"],
            ["Heart_Rate", "70,62", "9,82", "50,00", "64,00", "71,00", "77,00", "109,00"],
            ["Physical_Activity_Hours", "7,49", "4,32", "0,00", "3,70", "7,50", "11,20", "15,00"],
            ["Smoking", "0,20", "0,40", "0,00", "0,00", "0,00", "0,00", "1,00"],
            ["Alcohol_Consumption", "0,30", "0,46", "0,00", "0,00", "0,00", "1,00", "1,00"],
        ],
        [3.9, 1.6, 1.9, 1.6, 1.8, 1.7, 1.8, 1.7],
        FONTE_AUTORES,
        tamanho=TAMANHO_TABELA_MEDIA,
    )
    d.paragrafo(
        "A idade média é de aproximadamente 35 anos, o consumo médio de café é de 2,51 e a duração média do "
        "sono é de 6,64 horas. Nas variáveis binárias, a média equivale à proporção de registros com valor 1: "
        "cerca de 20% dos registros são de fumantes e 30% são de pessoas que consomem álcool. Em todas as "
        "variáveis contínuas, a média e a mediana são próximas, o que indica distribuições aproximadamente "
        "simétricas."
    )

    # ---------------------------------------------------------------- Q2
    d.titulo("4.2 QUESTÃO 2: QUALIDADE DOS DADOS", 2)
    d.paragrafo(
        "O diagnóstico de qualidade foi realizado sobre os dados exatamente como lidos do arquivo. Os valores "
        "ausentes foram contados com a combinação dos métodos isnull e sum, e os registros duplicados, com o "
        "método duplicated, em três verificações: linhas inteiras repetidas, linhas repetidas quando o "
        "identificador é desconsiderado e identificadores repetidos. A Tabela 3 resume os valores ausentes."
    )
    d.tabela(
        "Valores ausentes por coluna",
        ["Coluna", "Valores ausentes", "Percentual do total (%)"],
        [["Health_Issues", "5.941", "59,41"], ["Demais 15 colunas", "0", "0,00"]],
        [6.0, 4.0, 5.0],
        FONTE_AUTORES,
    )
    d.paragrafo(
        "Apenas a coluna Health_Issues possui valores ausentes: 5.941 registros, ou 59,41% do total. No arquivo "
        "CSV, esses campos trazem o texto None, que a biblioteca pandas converte automaticamente em valor "
        "ausente no momento da leitura. Nas três verificações de duplicidade, o resultado foi zero, de modo que "
        "não há registros duplicados. Conferiu-se, ainda, que as colunas textuais contêm somente as categorias "
        "previstas no dicionário de dados, sem variações de grafia."
    )
    d.paragrafo(
        "Para tratar os valores ausentes sem modificar o arquivo original, o arquivo CSV é apenas lido, e todas "
        "as alterações são feitas em uma cópia dos dados mantida em memória. Duas alternativas foram adotadas, "
        "conforme a análise:"
    )
    d.alineas([
        "rotular os valores ausentes como \"Não informado\", o que mantém os 10.000 registros nas análises que não dependem dessa coluna;",
        "filtrar somente os registros preenchidos, como exige a Questão 10.",
    ])
    d.paragrafo(
        "Não seria adequado preencher os valores ausentes com a categoria mais frequente (Mild) nem tratá-los "
        "como ausência de problemas de saúde. O dicionário de dados orienta expressamente a não presumir que a "
        "ausência do dado signifique ausência de problema, e alterar quase 60% da coluna distorceria qualquer "
        "comparação. A Tabela 4 mostra a distribuição da variável após o tratamento."
    )
    d.tabela(
        "Distribuição de Health_Issues após o tratamento dos valores ausentes",
        ["Categoria", "Registros", "Percentual do total (%)"],
        [
            ["Não informado", "5.941", "59,41"],
            ["Mild", "3.579", "35,79"],
            ["Moderate", "463", "4,63"],
            ["Severe", "17", "0,17"],
        ],
        [6.0, 4.0, 5.0],
        FONTE_AUTORES,
    )

    # ---------------------------------------------------------------- Q3
    d.titulo("4.3 QUESTÃO 3: PERFIL DAS PESSOAS", 2)
    d.paragrafo(
        "A distribuição por gênero foi obtida com o método value_counts, e as medidas de idade em cada gênero, "
        "com o agrupamento groupby seguido de funções de agregação. Os resultados constam da Tabela 5 e da "
        "Figura 2."
    )
    d.tabela(
        "Distribuição dos registros e idade por gênero",
        ["Gênero", "Registros", "% do total", "Idade média", "Mediana", "Desvio padrão", "Mínima", "Máxima"],
        [
            ["Female", "5.001", "50,01", "35,03", "35,0", "11,24", "18", "80"],
            ["Male", "4.773", "47,73", "34,89", "34,0", "11,09", "18", "80"],
            ["Other", "226", "2,26", "34,50", "34,0", "10,75", "18", "64"],
        ],
        [2.0, 2.0, 2.0, 2.2, 1.9, 2.3, 1.8, 1.8],
        FONTE_AUTORES,
    )
    d.figura(PASTA_FIGURAS / "q3_genero.png", "Distribuição dos registros e idade média por gênero", FONTE_AUTORES)
    d.paragrafo(
        "O gênero Female reúne 5.001 registros (50,01%), seguido de perto por Male, com 4.773 (47,73%); a "
        "categoria Other representa uma parcela pequena, de 226 registros (2,26%). As médias de idade são "
        "muito próximas nos três grupos: 35,03 anos em Female, 34,89 em Male e 34,50 em Other, todas vizinhas "
        "da média geral de 34,95 anos. Como a mediana acompanha a média em todos os gêneros, a distribuição "
        "etária é equilibrada e não sofre distorção relevante por valores extremos."
    )

    # ---------------------------------------------------------------- Q4
    d.titulo("4.4 QUESTÃO 4: CONSUMO DE CAFÉ", 2)
    d.paragrafo(
        "As medidas de Coffee_Intake foram calculadas com os métodos mean, median, std, min e max. O consumo "
        "médio é de 2,51, a mediana é de 2,50 e o desvio padrão é de 1,45; o valor mínimo é 0,0, observado em "
        "558 registros (5,58%), e o valor máximo é 8,2. Para identificar os países de maior consumo, os "
        "registros foram agrupados por Country e ordenados pela média, como mostram a Tabela 6 e a Figura 3."
    )
    d.tabela(
        "Cinco países com maior média de consumo de café",
        ["Posição", "País", "Registros", "Média", "Mediana", "Desvio padrão"],
        [
            ["1º", "Spain", "486", "2,60", "2,55", "1,41"],
            ["2º", "Norway", "523", "2,59", "2,50", "1,50"],
            ["3º", "UK", "519", "2,58", "2,60", "1,36"],
            ["4º", "China", "521", "2,57", "2,60", "1,45"],
            ["5º", "USA", "448", "2,56", "2,50", "1,48"],
        ],
        [2.0, 3.0, 2.5, 2.2, 2.2, 3.0],
        FONTE_AUTORES,
        esquerda=(1,),
    )
    d.figura(PASTA_FIGURAS / "q4_consumo.png", "Distribuição do consumo de café e países com maior média", FONTE_AUTORES)
    d.paragrafo(
        "Os cinco países com maior média são Spain (2,60), Norway (2,59), UK (2,58), China (2,57) e USA (2,56). "
        "As médias dos 20 países variam em um intervalo estreito, de 2,41 (Belgium) a 2,60 (Spain), o que "
        "indica consumo semelhante entre os países e recomenda cautela na leitura do *ranking*: as diferenças "
        "entre posições são de centésimos e muito inferiores ao desvio padrão de cada país."
    )

    # ---------------------------------------------------------------- Q5
    d.titulo("4.5 QUESTÃO 5: CAFÉ E CAFEÍNA", 2)
    d.paragrafo(
        "A relação entre Coffee_Intake e Caffeine_mg foi medida pelo coeficiente de correlação de Pearson, "
        "calculado com o método corr, e representada no diagrama de dispersão da Figura 4."
    )
    d.figura(PASTA_FIGURAS / "q5_dispersao.png", "Relação entre o consumo de café e a quantidade de cafeína", FONTE_AUTORES)
    d.paragrafo(
        "O coeficiente obtido é r = 0,9998, o que caracteriza uma relação linear positiva praticamente "
        "perfeita: os pontos acompanham uma reta crescente, com dispersão mínima. Entre os registros com "
        "consumo maior que zero, cada unidade de Coffee_Intake corresponde, em média, a 95,02 mg de cafeína, "
        "valor próximo ao de uma xícara de café. Conclui-se que, nesse conjunto de dados, Caffeine_mg foi "
        "gerada de forma diretamente proporcional ao consumo de café, de modo que as duas variáveis carregam "
        "praticamente a mesma informação."
    )

    # ---------------------------------------------------------------- Q6
    d.titulo("4.6 QUESTÃO 6: CONSUMO DE CAFÉ E SONO", 2)
    d.paragrafo(
        "Os registros foram agrupados por Sleep_Quality, e as medidas de Coffee_Intake foram calculadas em "
        "cada categoria (Tabela 7 e Figura 5)."
    )
    d.tabela(
        "Consumo de café por qualidade do sono",
        ["Qualidade do sono", "Registros", "Média", "Mediana", "Desvio padrão", "Mínimo", "Máximo"],
        [
            ["Poor", "961", "2,98", "3,0", "1,49", "0,0", "7,6"],
            ["Fair", "2.050", "2,76", "2,8", "1,46", "0,0", "7,8"],
            ["Good", "5.637", "2,45", "2,4", "1,42", "0,0", "8,2"],
            ["Excellent", "1.352", "2,05", "2,0", "1,36", "0,0", "6,7"],
        ],
        [3.4, 2.2, 1.9, 2.0, 2.6, 1.9, 2.0],
        FONTE_AUTORES,
    )
    d.figura(PASTA_FIGURAS / "q6_cafe_sono.png", "Consumo de café por qualidade do sono", FONTE_AUTORES)
    d.paragrafo(
        "Os registros com sono Poor apresentam consumo médio maior do que aqueles com sono Excellent: 2,98 "
        "contra 2,05, uma diferença de 0,93 unidade. A média diminui de forma contínua à medida que a "
        "qualidade do sono melhora, e a mediana acompanha a média em todas as categorias, o que mostra que a "
        "diferença reflete o comportamento geral dos grupos, e não apenas valores extremos. Os diagramas de "
        "caixa revelam, contudo, grande sobreposição entre as distribuições."
    )

    # ---------------------------------------------------------------- Q7
    d.titulo("4.7 QUESTÃO 7: SONO E ESTRESSE", 2)
    d.paragrafo(
        "As horas de sono foram resumidas em cada nível de estresse por meio do agrupamento por Stress_Level "
        "(Tabela 8), e a comparação gráfica é apresentada na Figura 6."
    )
    d.tabela(
        "Horas de sono por nível de estresse",
        ["Nível de estresse", "Registros", "Média (h)", "Mediana (h)", "Desvio padrão", "Mínimo (h)", "Máximo (h)"],
        [
            ["Low", "6.989", "7,25", "7,1", "0,85", "6,0", "10,0"],
            ["Medium", "2.050", "5,58", "5,6", "0,28", "5,0", "6,0"],
            ["High", "961", "4,45", "4,6", "0,46", "3,0", "5,0"],
        ],
        [3.2, 2.1, 2.0, 2.2, 2.5, 2.0, 2.0],
        FONTE_AUTORES,
    )
    d.figura(PASTA_FIGURAS / "q7_sono_estresse.png", "Horas de sono por nível de estresse", FONTE_AUTORES)
    d.paragrafo(
        "Há uma associação inversa clara e acentuada: do nível Low para o nível High, a média de sono cai de "
        "7,25 h para 4,45 h, uma redução de 2,80 horas. Os valores mínimos e máximos mostram que os três "
        "níveis ocupam faixas praticamente separadas de horas de sono (de 6 a 10 h, de 5 a 6 h e de 3 a 5 h), "
        "o que sugere que, na geração dos dados, o nível de estresse foi definido a partir da duração do sono."
    )

    # ---------------------------------------------------------------- Q8
    d.titulo("4.8 QUESTÃO 8: CLASSIFICAÇÃO COM APRENDIZADO DE MÁQUINA", 2)
    d.paragrafo(
        "Construiu-se um modelo de árvore de decisão (DecisionTreeClassifier) para prever Sleep_Quality a "
        "partir de Coffee_Intake, Caffeine_mg, Age, BMI, Heart_Rate e Physical_Activity_Hours. O identificador "
        "não foi utilizado como atributo preditor. Os dados foram separados em 80% para treinamento (8.000 "
        "registros) e 20% para teste (2.000 registros), com estratificação pela variável-alvo e semente "
        "aleatória fixa, para que o resultado seja reproduzível."
    )
    d.paragrafo(
        "Como referência, calculou-se a acurácia de um classificador trivial, que sempre prevê a classe mais "
        "frequente (Good). Além da árvore sem limite de profundidade, treinou-se uma árvore com profundidade "
        "máxima igual a 3, a fim de observar o efeito do sobreajuste (*overfitting*). A Tabela 9 compara os "
        "modelos, e a Figura 7 apresenta a matriz de confusão e a importância dos atributos da árvore limitada."
    )
    d.paragrafo(
        "Além da acurácia, os modelos foram avaliados pelo F1-score, média harmônica entre precisão e "
        "revocação (*recall*). O F1 macro é a média simples do F1 das quatro classes, de modo que cada classe "
        "tem o mesmo peso e um modelo que ignora as classes minoritárias é penalizado; o F1 ponderado pondera "
        "o F1 de cada classe pelo número de registros. Como as classes de Sleep_Quality são desbalanceadas, o "
        "F1 é mais informativo que a acurácia neste problema."
    )
    d.tabela(
        "Acurácia e F1-score dos modelos de classificação da qualidade do sono",
        [
            "Modelo",
            "Acurácia no treino (%)",
            "Acurácia no teste (%)",
            "F1 macro no treino",
            "F1 macro no teste",
            "F1 ponderado no teste",
        ],
        [
            ["Referência (sempre prever Good)", "56,36", "56,40", "0,18", "0,18", "0,41"],
            ["Árvore de decisão sem limite de profundidade", "100,00", "38,90", "1,00", "0,26", "0,40"],
            ["Árvore de decisão com profundidade máxima 3", "56,51", "56,40", "0,19", "0,18", "0,41"],
        ],
        [5.0, 2.2, 2.2, 2.2, 2.2, 2.2],
        FONTE_AUTORES,
        tamanho=TAMANHO_TABELA_MEDIA,
    )
    d.figura(PASTA_FIGURAS / "q8_arvore.png", "Matriz de confusão e importância dos atributos da árvore de decisão", FONTE_AUTORES)
    d.paragrafo(
        "A árvore sem limite de profundidade atingiu 100,00% de acurácia no treino e apenas 38,90% no teste, "
        "o que evidencia sobreajuste: o modelo memorizou os dados de treinamento e não generaliza. Com a "
        "profundidade limitada, a acurácia no teste sobe para 56,40%, valor que apenas iguala o do "
        "classificador de referência. A matriz de confusão confirma que o modelo prevê quase sempre a classe "
        "Good, embora Caffeine_mg responda por 88,38% da importância dos atributos."
    )
    d.paragrafo(
        "O F1-score reforça essa leitura. A árvore limitada tem F1 macro de 0,18 e F1 ponderado de 0,41 no "
        "teste, valores idênticos aos do classificador de referência: seu F1 é de 0,72 na classe Good, nulo em "
        "Poor e Fair e de 0,01 em Excellent. A árvore sem limite obtém F1 macro maior no teste (0,26), apesar "
        "da acurácia menor, porque distribui as previsões entre as quatro classes; ainda assim, o valor é "
        "próximo do que se obteria sorteando as classes nas proporções observadas, e o F1 macro de 1,00 no "
        "treino confirma o sobreajuste."
    )
    d.paragrafo(
        "Para verificar se outro algoritmo alcançaria uma revocação (*recall*) macro de 75%, isto é, se "
        "encontraria em média três quartos dos registros de cada classe, compararam-se as árvores com outros "
        "classificadores treinados nos mesmos seis atributos e na mesma divisão: árvore de decisão e regressão "
        "logística com pesos balanceados entre as classes, k vizinhos mais próximos (KNN, k = 15), Naive Bayes "
        "e uma rede neural do tipo perceptron multicamadas. A Tabela 10 apresenta a revocação macro, a "
        "ponderada (igual à acurácia) e a de cada classe no conjunto de teste."
    )
    d.tabela(
        "Revocação (%) dos classificadores da qualidade do sono no conjunto de teste",
        ["Modelo", "Macro", "Ponderada", "Poor", "Fair", "Good", "Excellent"],
        [
            ["Regressão logística balanceada", "31,94", "21,15", "46,88", "15,61", "10,82", "54,44"],
            ["Árvore de decisão balanceada (profundidade 3)", "30,63", "19,70", "10,94", "51,22", "0,00", "60,37"],
            ["Árvore de decisão sem limite de profundidade", "25,93", "38,90", "9,38", "22,44", "55,23", "16,67"],
            ["Naive Bayes", "25,48", "55,70", "3,65", "0,24", "98,05", "0,00"],
            ["KNN (k = 15)", "25,46", "53,75", "0,52", "7,80", "92,02", "1,48"],
            ["Rede neural (perceptron multicamadas)", "25,18", "56,20", "0,00", "1,71", "99,02", "0,00"],
            ["Árvore de decisão com profundidade máxima 3", "25,07", "56,40", "0,00", "0,00", "99,91", "0,37"],
            ["Referência (sempre prever Good)", "25,00", "56,40", "0,00", "0,00", "100,00", "0,00"],
        ],
        [5.2, 1.8, 1.8, 1.8, 1.8, 1.8, 1.8],
        FONTE_AUTORES,
        tamanho=TAMANHO_TABELA_MEDIA,
    )
    d.paragrafo(
        "Nenhum modelo se aproxima da meta. O melhor resultado, da regressão logística balanceada, é de "
        "31,94%, 43 pontos percentuais abaixo de 75%. O balanceamento das classes apenas desloca o erro: esse "
        "modelo encontra 46,88% dos registros Poor e 54,44% dos Excellent, mas somente 10,82% dos Good, e sua "
        "revocação ponderada cai para 21,15%. Os demais classificadores repetem o comportamento da referência, "
        "com revocação macro entre 25,07% e 25,48%, porque preveem quase sempre a classe Good. Como "
        "referência fora do enunciado, uma árvore com profundidade 1 que inclui Sleep_Hours atinge 75,10% de "
        "revocação ponderada, mas apenas 47,80% de revocação macro; com profundidade 2, a revocação macro "
        "chega a 96,76%. Os algoritmos de conjunto (*ensemble*), como floresta aleatória, não foram avaliados, "
        "pois a biblioteca correspondente foi bloqueada pelo controle de aplicativos do sistema operacional."
    )
    d.paragrafo(
        "Conclui-se que os seis atributos indicados não permitem prever a qualidade do sono nesse conjunto de "
        "dados. As Questões 7 e 9 indicam o motivo: Sleep_Quality está ligada principalmente a Sleep_Hours, "
        "variável que não integra a lista de preditores, enquanto os atributos utilizados se sobrepõem "
        "fortemente entre as quatro classes."
    )

    # ---------------------------------------------------------------- Q9
    d.titulo("4.9 QUESTÃO 9: ANÁLISE CONJUNTA DE CONSUMO, SONO E ESTRESSE", 2)
    d.paragrafo(
        "Os registros foram agrupados simultaneamente por Stress_Level e Sleep_Quality e, para cada "
        "combinação, calcularam-se a quantidade de pessoas, a média de Coffee_Intake e a média de Sleep_Hours "
        "(Tabela 11 e Figura 8)."
    )
    d.tabela(
        "Consumo de café e horas de sono por nível de estresse e qualidade do sono",
        ["Estresse", "Qualidade do sono", "Pessoas", "% do total", "Café (média)", "Café (mediana)", "Sono (média, h)", "Sono (mediana, h)"],
        [
            ["High", "Poor", "961", "9,61", "2,98", "3,0", "4,45", "4,6"],
            ["Medium", "Fair", "2.050", "20,50", "2,76", "2,8", "5,58", "5,6"],
            ["Low", "Good", "5.637", "56,37", "2,45", "2,4", "6,92", "6,9"],
            ["Low", "Excellent", "1.352", "13,52", "2,05", "2,0", "8,59", "8,5"],
        ],
        [1.7, 2.3, 1.7, 1.8, 1.9, 2.1, 2.1, 2.4],
        FONTE_AUTORES,
        tamanho=TAMANHO_TABELA_MEDIA,
        esquerda=(0, 1),
    )
    d.figura(PASTA_FIGURAS / "q9_conjunta.png", "Consumo médio de café por nível de estresse e qualidade do sono", FONTE_AUTORES)
    d.paragrafo(
        "Das doze combinações possíveis, apenas quatro existem nos dados. O maior consumo médio de café ocorre "
        "na combinação High e Poor (2,98), seguida de Medium e Fair (2,76); o menor ocorre em Low e Excellent "
        "(2,05). A interpretação deve considerar o tamanho dos grupos: o grupo de maior consumo é o menor dos "
        "quatro, com menos de 10% da amostra, ao passo que mais da metade das pessoas (56,37%) se concentra em "
        "Low e Good."
    )
    d.paragrafo(
        "As outras oito combinações têm contagem zero porque Stress_Level e Sleep_Quality seguem as mesmas "
        "faixas de Sleep_Hours: o estresse alto corresponde sempre ao sono ruim; o médio, ao sono razoável; e "
        "o baixo, ao sono bom ou excelente. Trata-se de uma característica da geração sintética dos dados, que "
        "torna as duas variáveis quase redundantes e impede separar o efeito de uma do efeito da outra."
    )

    # ---------------------------------------------------------------- Q10
    d.titulo("4.10 QUESTÃO 10: ASSOCIAÇÕES COM PROBLEMAS DE SAÚDE", 2)
    d.paragrafo(
        "Conforme o enunciado, foram considerados somente os 4.059 registros em que Health_Issues está "
        "preenchido (40,59% do total). Para cada categoria, calcularam-se a quantidade de registros, as médias "
        "das variáveis indicadas e a distribuição percentual de Smoking (Tabela 12 e Figura 9)."
    )
    d.tabela(
        "Indicadores por categoria de problemas de saúde",
        ["Categoria", "Registros", "% dos preenchidos", "Café (média)", "Cafeína (mg)", "IMC (média)", "Frequência cardíaca", "Fumantes (%)", "Não fumantes (%)"],
        [
            ["Mild", "3.579", "88,17", "2,69", "255,65", "24,36", "70,80", "19,22", "80,78"],
            ["Moderate", "463", "11,41", "2,80", "266,47", "27,26", "71,34", "22,89", "77,11"],
            ["Severe", "17", "0,42", "2,49", "236,06", "31,98", "72,94", "23,53", "76,47"],
        ],
        [1.7, 1.6, 2.3, 1.4, 1.6, 1.4, 2.0, 1.8, 2.2],
        FONTE_AUTORES,
        tamanho=TAMANHO_TABELA_LARGA,
    )
    d.figura(PASTA_FIGURAS / "q10_saude.png", "Consumo de café, IMC e tabagismo por categoria de problemas de saúde", FONTE_AUTORES)
    d.paragrafo(
        "Observa-se que o IMC médio cresce de forma contínua com a gravidade (24,36, 27,26 e 31,98), assim "
        "como a frequência cardíaca (70,80, 71,34 e 72,94 batimentos por minuto). A proporção de fumantes "
        "também aumenta, de 19,22% em Mild para 22,89% em Moderate e 23,53% em Severe. Já o consumo de café e "
        "a cafeína não seguem tendência crescente: sobem levemente de Mild (2,69; 255,65 mg) para Moderate "
        "(2,80; 266,47 mg), mas caem em Severe (2,49; 236,06 mg), ficando abaixo até do valor de Mild."
    )
    d.paragrafo("Essas diferenças não permitem afirmar que o consumo de café causa problemas de saúde, por quatro razões:")
    d.alineas([
        "associação não implica causalidade: a análise exploratória apenas descreve padrões observados, sem desenho experimental nem controle de fatores externos;",
        "não há padrão crescente para o café: o grupo Severe consome, em média, menos café do que os grupos Mild e Moderate;",
        "o grupo Severe tem apenas 17 registros, de modo que um único fumante altera o percentual em quase seis pontos, e 59,41% da base não tem a informação de saúde preenchida;",
        "os dados são sintéticos, gerados artificialmente para fins de estudo, e não constituem evidência clínica.",
    ])


def hipoteses(d):
    d.titulo("5 FORMULAÇÃO E VALIDAÇÃO DE HIPÓTESES")
    d.paragrafo(
        "Com base nos padrões identificados na análise exploratória, o grupo formulou quatro novas hipóteses. "
        "Cada uma é apresentada com o enunciado, os dados utilizados, a análise realizada, os resultados e a "
        "conclusão. Nas hipóteses que envolvem problemas de saúde, o indicador empregado é a proporção de "
        "registros com Health_Issues preenchido, isto é, com algum problema registrado."
    )
    d.paragrafo(
        "Esse indicador exige uma ressalva: como não se pode presumir que a ausência do dado signifique "
        "ausência de problema, ele mede o registro de um problema de saúde, e não a sua ocorrência real. As "
        "conclusões desta seção estão sujeitas a essa limitação."
    )

    # ---------------------------------------------------------------- H1
    d.titulo("5.1 HIPÓTESE 1: MAIOR CONSUMO DE CAFÉ ESTÁ ASSOCIADO A MENOR DURAÇÃO DO SONO", 2)
    d.paragrafo(
        "Enunciado: quanto maior o consumo de café (Coffee_Intake), menor tende a ser a duração do sono "
        "(Sleep_Hours), mesmo quando se controlam fatores demográficos e comportamentais."
    )
    d.paragrafo(
        "Dados e análise: calcularam-se as correlações de Pearson e de Spearman entre as duas variáveis; "
        "ajustou-se uma regressão linear múltipla de Sleep_Hours sobre Coffee_Intake, com Age, BMI, "
        "Physical_Activity_Hours, Smoking e Alcohol_Consumption como variáveis de controle; comparou-se a "
        "média de sono em quatro faixas de consumo (Tabela 13); e repetiu-se a correlação em três faixas etárias "
        "(Tabela 14). A Figura 10 ilustra os dois resultados."
    )
    d.tabela(
        "Horas de sono por faixa de consumo de café",
        ["Faixa de Coffee_Intake", "Registros", "Sono médio (h)", "Sono mediano (h)"],
        [
            ["0 a 1", "1.702", "6,96", "7,00"],
            ["Mais de 1 a 3", "4.800", "6,71", "6,70"],
            ["Mais de 3 a 5", "3.034", "6,41", "6,40"],
            ["Mais de 5", "464", "6,12", "6,05"],
        ],
        [5.0, 3.0, 4.0, 4.0],
        FONTE_AUTORES,
    )
    d.tabela(
        "Correlação entre consumo de café e horas de sono por faixa etária",
        ["Faixa etária (anos)", "Registros", "Correlação de Pearson (r)"],
        [["18 a 29", "3.388", "-0,1999"], ["30 a 44", "4.598", "-0,1864"], ["45 a 80", "2.014", "-0,1827"]],
        [5.0, 4.0, 6.0],
        FONTE_AUTORES,
    )
    d.figura(PASTA_FIGURAS / "h1_cafe_sono.png", "Hipótese 1: sono por faixa de consumo e correlação por faixa etária", FONTE_AUTORES)
    d.paragrafo(
        "Resultados: a correlação de Pearson é r = -0,1903 (p < 0,001), e a de Spearman, -0,1901 (p < 0,001). "
        "O coeficiente de determinação mostra que o consumo de café explica cerca de 3,62% da variação das "
        "horas de sono. Na regressão com as variáveis de controle, cada unidade adicional de café está "
        "associada a 0,1604 hora a menos de sono, o equivalente a cerca de 10 minutos. A média de sono cai de "
        "6,96 h, na faixa de 0 a 1, para 6,12 h, na faixa acima de 5, e a correlação mantém-se estável nas "
        "três faixas etárias, entre -0,1827 e -0,1999."
    )
    d.paragrafo(
        "Conclusão: a hipótese foi confirmada. A associação negativa entre café e duração do sono é "
        "estatisticamente significativa, mantém-se em todas as idades e independe das variáveis de controle. "
        "Sua magnitude, porém, é fraca, pois mais de 96% da variação do sono não é explicada pelo consumo de "
        "café."
    )

    # ---------------------------------------------------------------- H2
    d.titulo("5.2 HIPÓTESE 2: ACIMA DE 400 MG DIÁRIOS DE CAFEÍNA, OS INDICADORES PIORAM DE FORMA ABRUPTA", 2)
    d.paragrafo(
        "Enunciado: acima de 400 mg de cafeína por dia, quantidade apontada como segura para adultos saudáveis "
        "pela Autoridade Europeia para a Segurança dos Alimentos (EFSA, 2015), os indicadores de sono, de "
        "frequência cardíaca e de problemas de saúde pioram de forma abrupta, caracterizando um efeito de "
        "limiar."
    )
    d.paragrafo(
        "Dados e análise: os registros foram divididos em dois grupos, até 400 mg e acima de 400 mg de "
        "Caffeine_mg, comparados por meio do teste *t* (Sleep_Hours e Heart_Rate) e do teste qui-quadrado "
        "(problema de saúde registrado). Em seguida, os indicadores foram calculados em seis faixas de "
        "cafeína, para verificar se existe um salto na marca de 400 mg (Tabelas 15 e 16 e Figura 11)."
    )
    d.tabela(
        "Indicadores nos grupos até 400 mg e acima de 400 mg de cafeína",
        ["Grupo", "Registros", "% da amostra", "Sono médio (h)", "Frequência cardíaca (bpm)", "Com problema registrado (%)"],
        [
            ["Até 400 mg", "8.754", "87,54", "6,69", "70,49", "39,30"],
            ["Acima de 400 mg", "1.246", "12,46", "6,24", "71,48", "49,68"],
            ["Valor de p", "–", "–", "< 0,001", "< 0,001", "< 0,001"],
        ],
        [3.2, 2.0, 2.3, 2.5, 3.0, 3.0],
        FONTE_AUTORES,
    )
    d.tabela(
        "Sono e problemas de saúde por faixa de cafeína",
        ["Faixa de cafeína (mg)", "Registros", "Sono médio (h)", "Com problema registrado (%)"],
        [
            ["0 a 100", "1.709", "6,96", "33,18"],
            ["Mais de 100 a 200", "2.312", "6,81", "37,24"],
            ["Mais de 200 a 300", "2.753", "6,60", "40,50"],
            ["Mais de 300 a 400", "1.980", "6,45", "45,30"],
            ["Mais de 400 a 500", "903", "6,30", "47,29"],
            ["Mais de 500", "343", "6,10", "55,98"],
        ],
        [5.0, 3.0, 3.5, 4.5],
        FONTE_AUTORES,
    )
    d.figura(PASTA_FIGURAS / "h2_cafeina.png", "Hipótese 2: sono e problemas de saúde ao longo das faixas de cafeína", FONTE_AUTORES)
    d.paragrafo(
        "Resultados: o grupo acima de 400 mg, que corresponde a 12,46% da amostra, dorme menos (6,24 h contra "
        "6,69 h), tem frequência cardíaca ligeiramente maior (71,48 contra 70,49 batimentos por minuto) e "
        "maior proporção de problemas registrados (49,68% contra 39,30%); as três diferenças são "
        "estatisticamente significativas (p < 0,001). As curvas por faixa, entretanto, variam de modo "
        "contínuo e progressivo desde as faixas mais baixas, sem salto na marca de 400 mg."
    )
    d.paragrafo(
        "Conclusão: a hipótese foi parcialmente confirmada. Quem ultrapassa 400 mg diários apresenta "
        "indicadores piores, mas o comportamento observado é o de uma associação gradual, e não o de um limiar "
        "rígido. Cabe lembrar que, nesses dados, Caffeine_mg e Coffee_Intake são praticamente redundantes "
        "(r = 0,9998), de modo que este resultado reproduz, em outra escala, o da Hipótese 1."
    )

    # ---------------------------------------------------------------- H3
    d.titulo("5.3 HIPÓTESE 3: A ASSOCIAÇÃO ENTRE CAFÉ E PROBLEMAS DE SAÚDE É INDIRETA E PASSA PELO SONO", 2)
    d.paragrafo(
        "Enunciado: a associação aparente entre maior consumo de café e problemas de saúde desaparece quando "
        "se controla a qualidade do sono (Sleep_Quality)."
    )
    d.paragrafo(
        "Dados e análise: calculou-se a proporção de registros com problema de saúde por nível de consumo de "
        "café, primeiro na amostra completa e depois dentro de cada categoria de Sleep_Quality. O consumo foi "
        "dividido em dois grupos, abaixo de 3 e a partir de 3 unidades, e também nas quatro faixas utilizadas "
        "na Hipótese 1 (Tabela 17 e Figura 12)."
    )
    d.tabela(
        "Proporção de registros com problema de saúde por consumo de café e qualidade do sono",
        ["Estrato", "Coffee_Intake menor que 3 (%)", "Coffee_Intake a partir de 3 (%)"],
        [
            ["Amostra completa", "37,11", "46,44"],
            ["Sleep_Quality = Poor", "100,00", "100,00"],
            ["Sleep_Quality = Fair", "100,00", "100,00"],
            ["Sleep_Quality = Good", "14,92", "14,17"],
            ["Sleep_Quality = Excellent", "16,67", "15,68"],
        ],
        [5.0, 5.5, 5.5],
        FONTE_AUTORES,
    )
    d.figura(PASTA_FIGURAS / "h3_mediacao.png", "Hipótese 3: problemas de saúde sem e com controle da qualidade do sono", FONTE_AUTORES)
    d.paragrafo(
        "Resultados: sem o controle do sono, a proporção de registros com problema de saúde sobe de 33,20%, na "
        "faixa de 0 a 1, para 55,39%, na faixa acima de 5; na divisão em dois grupos, passa de 37,11% para "
        "46,44%. Dentro de cada categoria de Sleep_Quality, a diferença praticamente desaparece: 14,92% contra "
        "14,17% em Good e 16,67% contra 15,68% em Excellent. Nas categorias Fair e Poor, todos os registros "
        "têm problema de saúde registrado, qualquer que seja o consumo."
    )
    d.paragrafo(
        "Conclusão: a hipótese foi confirmada. Nesse conjunto de dados, o consumo de café não apresenta "
        "associação direta com os problemas de saúde: a associação aparente decorre de quem consome mais café "
        "estar mais concentrado nas categorias de pior sono, nas quais o registro de problemas é universal. O "
        "fato de a proporção ser exatamente 100% em Fair e Poor indica, mais uma vez, uma regra do gerador "
        "sintético, e não um fenômeno clínico."
    )

    # ---------------------------------------------------------------- H4
    d.titulo("5.4 HIPÓTESE 4: TABAGISMO, ÁLCOOL E ATIVIDADE FÍSICA INFLUENCIAM A SAÚDE", 2)
    d.paragrafo(
        "Enunciado: hábitos de vida como o tabagismo (Smoking), o consumo de álcool (Alcohol_Consumption) e a "
        "atividade física (Physical_Activity_Hours) estão associados à ocorrência de problemas de saúde, à "
        "duração do sono, ao IMC e à frequência cardíaca."
    )
    d.paragrafo(
        "Dados e análise: aplicou-se o teste qui-quadrado de independência entre cada hábito binário e o "
        "registro de problema de saúde; o teste *t* comparou as horas de sono de quem tem e de quem não tem "
        "cada hábito; a análise de variância comparou as horas de atividade física entre as categorias de "
        "Health_Issues; e calcularam-se as correlações de Pearson da atividade física com BMI, Heart_Rate e "
        "Sleep_Hours. Os resultados dos hábitos binários constam da Tabela 18 e da Figura 13."
    )
    d.tabela(
        "Problemas de saúde e horas de sono por tabagismo e consumo de álcool",
        ["Hábito", "Com problema: sim (%)", "Com problema: não (%)", "Valor de p", "Sono: sim (h)", "Sono: não (h)", "Valor de p"],
        [
            ["Tabagismo", "39,82", "40,78", "0,4477", "6,66", "6,63", "0,4263"],
            ["Consumo de álcool", "39,81", "40,93", "0,3062", "6,63", "6,64", "0,7358"],
        ],
        [3.2, 2.4, 2.4, 2.0, 2.0, 2.0, 2.0],
        FONTE_AUTORES,
        tamanho=TAMANHO_TABELA_MEDIA,
    )
    d.figura(PASTA_FIGURAS / "h4_habitos.png", "Hipótese 4: problemas de saúde por tabagismo e consumo de álcool", FONTE_AUTORES)
    d.paragrafo(
        "Resultados: nas colunas da Tabela 18, \"sim\" e \"não\" indicam a presença e a ausência do hábito. Não "
        "há diferença estatisticamente significativa: os problemas de saúde aparecem em 39,82% dos fumantes e "
        "em 40,78% dos não fumantes (p = 0,4477), e em 39,81% de quem consome álcool contra 40,93% de quem não "
        "consome (p = 0,3062). As horas de sono também não diferem (p = 0,4263 e p = 0,7358). A atividade "
        "física não varia entre as categorias de Health_Issues (F = 0,89; p = 0,4451) e tem correlação "
        "praticamente nula com BMI (r = 0,0020), Heart_Rate (r = -0,0029) e Sleep_Hours (r = -0,0112)."
    )
    d.paragrafo(
        "Conclusão: a hipótese foi rejeitada. O resultado contraria o conhecimento consolidado sobre esses "
        "hábitos e evidencia que o gerador sintético não modelou os efeitos do tabagismo, do álcool e da "
        "atividade física sobre a saúde, o sono ou o IMC. O conjunto de dados, portanto, não deve ser usado "
        "para inferências sobre esses hábitos. A leve tendência de aumento da proporção de fumantes com a "
        "gravidade, descrita na Questão 10, não se sustenta diante do teste estatístico."
    )

    d.titulo("5.5 SÍNTESE DAS HIPÓTESES", 2)
    d.paragrafo("O Quadro 4 resume a evidência principal e a conclusão de cada hipótese.")
    d.quadro(
        "Síntese da validação das hipóteses",
        ["Hipótese", "Evidência principal", "Conclusão"],
        [
            ["H1: mais café, menos sono", "r = -0,1903 (p < 0,001); cerca de 10 minutos a menos de sono por unidade de café", "Confirmada, com efeito fraco"],
            ["H2: limiar de 400 mg de cafeína", "Indicadores piores acima de 400 mg (p < 0,001), mas com variação contínua entre as faixas", "Parcialmente confirmada"],
            ["H3: associação indireta, via sono", "A diferença de 37,11% para 46,44% desaparece dentro de cada categoria de qualidade do sono", "Confirmada"],
            ["H4: hábitos de vida e saúde", "Nenhuma diferença significativa (p > 0,30) e correlações próximas de zero", "Rejeitada"],
        ],
        [4.2, 8.0, 3.8],
        FONTE_AUTORES_QUADRO,
    )


def lgpd(d):
    d.titulo("6 CONFORMIDADE LEGAL E ÉTICA")
    d.paragrafo(
        "Embora o conjunto de dados seja sintético, a análise tratou os dados como se fossem reais, pois a "
        "mesma estrutura de colunas, se coletada de pessoas naturais, estaria sujeita à Lei nº 13.709, de 14 "
        "de agosto de 2018, a Lei Geral de Proteção de Dados Pessoais (LGPD) (Brasil, 2018)."
    )
    d.titulo("6.1 CLASSIFICAÇÃO DOS DADOS", 2)
    d.paragrafo(
        "A LGPD define dado pessoal como a informação relacionada a pessoa natural identificada ou "
        "identificável e dado pessoal sensível como aquele que se refere, entre outros aspectos, à saúde "
        "(Brasil, 2018, art. 5º, I e II). O Quadro 5 classifica as 16 colunas segundo esses conceitos e "
        "distingue os quase-identificadores, que isoladamente não identificam ninguém, mas podem fazê-lo "
        "quando combinados."
    )
    d.quadro(
        "Classificação das colunas segundo a LGPD",
        ["Categoria", "Colunas", "Quantidade"],
        [
            ["Identificador direto", "ID", "1"],
            ["Dado pessoal (quase-identificador)", "Age, Gender, Country e Occupation", "4"],
            ["Dado pessoal (hábito)", "Coffee_Intake, Caffeine_mg e Physical_Activity_Hours", "3"],
            ["Dado pessoal sensível (saúde)", "Sleep_Hours, Sleep_Quality, Stress_Level, BMI, Heart_Rate, Health_Issues, Smoking e Alcohol_Consumption", "8"],
        ],
        [5.0, 8.8, 2.2],
        FONTE_AUTORES_QUADRO,
        esquerda=(0, 1),
    )

    d.titulo("6.2 RISCO DE REIDENTIFICAÇÃO E MEDIDAS DE PROTEÇÃO", 2)
    d.paragrafo(
        "A remoção do identificador, realizada no fluxo ETL, não basta para anonimizar os dados. Quem conhece "
        "a idade, o gênero, o país e a ocupação de uma pessoa pode localizar o registro correspondente se essa "
        "combinação for rara e, assim, ter acesso aos dados de saúde. Para medir esse risco, adotou-se o "
        "modelo de k-anonimato, segundo o qual cada combinação de quase-identificadores deve ser compartilhada "
        "por, no mínimo, k registros (Sweeney, 2002). Neste trabalho, utilizou-se k = 5."
    )
    d.paragrafo(
        "Duas técnicas de anonimização foram aplicadas a uma versão dos dados destinada ao compartilhamento, e "
        "a Tabela 19 compara o risco antes e depois de cada uma:"
    )
    d.alineas([
        "generalização: a idade exata foi substituída por três faixas etárias (de 18 a 29, de 30 a 44 e de 45 a 80 anos);",
        "supressão: os registros que, mesmo com as faixas, permaneciam em grupos com menos de cinco pessoas foram retirados.",
    ])
    d.tabela(
        "Risco de reidentificação antes e depois das medidas de proteção",
        ["Indicador", "Idade exata", "Faixa etária", "Faixa etária e supressão"],
        [
            ["Registros", "10.000", "10.000", "9.763"],
            ["Combinações distintas de quase-identificadores", "5.622", "755", "596"],
            ["Registros únicos na combinação", "3.084", "105", "0"],
            ["Registros em grupos com menos de 5", "8.910", "237", "0"],
            ["Registros em risco (%)", "89,10", "2,37", "0,00"],
        ],
        [7.0, 2.6, 2.6, 3.8],
        FONTE_AUTORES,
    )
    d.paragrafo(
        "Com a idade exata, 3.084 registros são únicos na combinação de quase-identificadores e 8.910 (89,10%) "
        "pertencem a grupos com menos de cinco pessoas. Com as faixas etárias, os registros em risco caem para "
        "237 (2,37%). Retirados esses registros, todos os grupos passam a ter ao menos cinco pessoas, e 9.763 "
        "registros (97,63%) são preservados, sem que nenhuma faixa etária seja excluída. A última faixa reúne "
        "as idades de 45 a 80 anos porque há apenas 185 registros acima de 60 anos: uma faixa separada para "
        "eles ficaria inteiramente em grupos pequenos e seria eliminada pela supressão."
    )
    d.paragrafo(
        "As análises deste documento utilizam os dados com a idade exata, necessária a algumas questões; a "
        "versão generalizada é a que poderia deixar o ambiente de análise."
    )

    d.titulo("6.3 RISCOS ÉTICOS", 2)
    d.paragrafo("O Quadro 6 relaciona os riscos éticos identificados no tratamento dessas informações.")
    d.quadro(
        "Riscos éticos no tratamento dos dados",
        ["Risco", "Como poderia ocorrer"],
        [
            ["Reidentificação", "Cruzamento de idade, gênero, país e ocupação com outra fonte, de modo a chegar à pessoa e aos seus dados de saúde."],
            ["Discriminação", "Uso de BMI, Health_Issues, Smoking ou Alcohol_Consumption por seguradoras, planos de saúde ou empregadores para negar cobertura, elevar preços ou recusar candidatos."],
            ["Desvio de finalidade", "Uso, para publicidade ou perfilamento de consumo, de dados coletados para um estudo sobre café e sono."],
            ["Vazamento", "Acesso indevido ao arquivo, com exposição de dados sensíveis de milhares de pessoas."],
            ["Conclusões causais indevidas", "Apresentação de associações como relações de causa, com estigmatização de grupos."],
            ["Viés em modelos", "Uso de um modelo como o da Questão 8 para decidir sobre uma pessoa, reproduzindo distorções da amostra, como a baixa representação da categoria Other em Gender."],
        ],
        [4.2, 11.8],
        FONTE_AUTORES_QUADRO,
    )

    d.titulo("6.4 ADEQUAÇÃO AOS PRINCÍPIOS DA LGPD", 2)
    d.paragrafo(
        "Por envolver dados de saúde, um tratamento real exigiria uma das hipóteses legais do art. 11 da "
        "LGPD, como o consentimento específico e destacado do titular ou a realização de estudos por órgão de "
        "pesquisa, garantida, sempre que possível, a anonimização dos dados pessoais sensíveis. Os dados "
        "anonimizados não são considerados dados pessoais, salvo quando o processo de anonimização puder ser "
        "revertido (Brasil, 2018, art. 12). O Quadro 7 descreve como o projeto observa os princípios do art. "
        "6º da lei."
    )
    d.quadro(
        "Aplicação dos princípios da LGPD no projeto",
        ["Princípio (art. 6º)", "Aplicação no projeto"],
        [
            ["Finalidade", "Os dados são utilizados somente para a análise exploratória e acadêmica descrita no enunciado."],
            ["Adequação", "As análises têm relação direta com o tema do estudo: café, sono, estresse e saúde."],
            ["Necessidade", "O identificador é removido no fluxo ETL, e a idade é generalizada na versão compartilhável."],
            ["Livre acesso e transparência", "A documentação do repositório e o *notebook* registram quais dados são utilizados, como e para quê."],
            ["Qualidade dos dados", "O fluxo ETL verifica valores ausentes, duplicados e categorias sem alterar o arquivo original."],
            ["Segurança e prevenção", "Alterações no repositório restritas aos integrantes e compartilhamento apenas da versão anonimizada."],
            ["Não discriminação", "Os resultados são apresentados como associações em dados sintéticos, nunca como critério para decisões sobre pessoas."],
            ["Responsabilização e prestação de contas", "As decisões de tratamento ficam registradas no código, no histórico do Git e nos *pull requests*."],
        ],
        [4.6, 11.4],
        FONTE_AUTORES_QUADRO,
    )


def conclusao(d):
    d.titulo("7 CONCLUSÃO")
    d.paragrafo(
        "O trabalho cumpriu o objetivo de realizar a análise exploratória do conjunto de dados Coffee & "
        "Health. O conjunto foi descrito, preparado por um fluxo de extração, transformação e carga que "
        "preserva o arquivo original, e analisado para responder às dez questões do estudo de caso e validar "
        "quatro hipóteses formuladas pelo grupo."
    )
    d.paragrafo(
        "Quanto à qualidade, o conjunto de dados não possui registros duplicados, e apenas Health_Issues "
        "apresenta valores ausentes, em 59,41% dos registros, os quais foram rotulados como não informados em "
        "vez de presumidos como ausência de problema. Quanto aos padrões, o consumo de café e a cafeína são "
        "praticamente a mesma informação (r = 0,9998); o consumo médio de café diminui à medida que a "
        "qualidade do sono melhora; e a duração do sono cai 2,80 horas entre o estresse baixo e o alto. A "
        "árvore de decisão, com acurácia de 56,40% e F1 macro de 0,18, não superou a simples previsão da classe "
        "majoritária, e nenhum dos outros classificadores testados passou de 31,94% de revocação macro, diante "
        "de uma meta de 75%, o "
        "que mostra que os atributos indicados não permitem prever a qualidade do sono."
    )
    d.paragrafo(
        "As hipóteses permitiram ir além da descrição. O consumo de café está associado a menos horas de sono, "
        "mas com efeito fraco; não há um limiar em 400 mg de cafeína, e sim uma variação gradual; a associação "
        "entre café e problemas de saúde desaparece quando se controla a qualidade do sono; e os hábitos de "
        "tabagismo, álcool e atividade física não têm relação com a saúde nesses dados."
    )
    d.paragrafo(
        "A principal lição do trabalho é metodológica. Diversos resultados revelam mais sobre as regras do "
        "gerador sintético do que sobre a realidade: os níveis de estresse e de qualidade do sono ocupam "
        "faixas exatas de horas de sono, apenas quatro das doze combinações entre eles existem, e todos os "
        "registros com sono ruim ou razoável têm problema de saúde registrado. Por isso, e porque a análise "
        "exploratória não estabelece causalidade, nenhum resultado deste documento pode ser tomado como "
        "evidência clínica."
    )
    d.paragrafo(
        "No campo legal e ético, verificou-se que remover o identificador não anonimiza os dados, pois 89,10% "
        "dos registros permaneceriam em grupos com menos de cinco pessoas. A generalização da idade combinada "
        "à supressão de registros raros garantiu k-anonimato igual a 5 com a preservação de 97,63% da base, o "
        "que demonstra como o projeto se adequaria à LGPD caso os dados fossem reais."
    )
    d.paragrafo(
        "Como limitações, registram-se a natureza sintética dos dados, a falta de documentação da unidade de "
        "Coffee_Intake e do período de Physical_Activity_Hours, a elevada proporção de valores ausentes em "
        "Health_Issues e o reduzido número de registros na categoria Severe. Em trabalhos futuros, "
        "recomenda-se repetir a análise com dados reais e devidamente anonimizados, incluir Sleep_Hours entre "
        "os preditores do modelo de classificação e avaliar outros algoritmos de aprendizado de máquina."
    )


def referencias(d):
    d.titulo_centralizado("REFERÊNCIAS", no_sumario=True)
    for texto in [
        "ANTHROPIC. **Claude**. [*S. l.*]: Anthropic, 2026. Assistente de inteligência artificial generativa. "
        f"Disponível em: https://claude.ai. Acesso em: {DATA_ACESSO}.",
        "BRASIL. **Lei nº 13.709, de 14 de agosto de 2018**. Lei Geral de Proteção de Dados Pessoais (LGPD). "
        "Brasília, DF: Presidência da República, 2018. Disponível em: "
        f"https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm. Acesso em: {DATA_ACESSO}.",
        "EFSA. Scientific opinion on the safety of caffeine. **EFSA Journal**, Parma, v. 13, n. 5, 4102, 2015. "
        f"Disponível em: https://doi.org/10.2903/j.efsa.2015.4102. Acesso em: {DATA_ACESSO}.",
        "ESTUDO de caso: consumo de café, sono e saúde. [*S. l.*: *s. n.*], 2026. Enunciado e dicionário de "
        "dados do projeto semestral da Unidade Curricular Análise de Dados e Big Data, acompanhados do arquivo "
        "synthetic_coffee_health_10000.csv.",
        "HUNTER, John D. Matplotlib: a 2D graphics environment. **Computing in Science & Engineering**, "
        "Los Alamitos, v. 9, n. 3, p. 90-95, 2007.",
        "KIMBALL, Ralph; CASERTA, Joe. **The data warehouse ETL toolkit**: practical techniques for "
        "extracting, cleaning, conforming, and delivering data. Indianapolis: Wiley, 2004.",
        "MCKINNEY, Wes. Data structures for statistical computing in Python. *In*: PYTHON IN SCIENCE "
        "CONFERENCE, 9., 2010, Austin. **Proceedings** [...]. Austin: SciPy, 2010. p. 56-61.",
        "MORETTIN, Pedro Alberto; BUSSAB, Wilton de Oliveira. **Estatística básica**. 9. ed. São Paulo: "
        "Saraiva, 2017.",
        "PEDREGOSA, Fabian *et al*. Scikit-learn: machine learning in Python. **Journal of Machine Learning "
        "Research**, [*s. l.*], v. 12, p. 2825-2830, 2011.",
        "SWEENEY, Latanya. k-anonymity: a model for protecting privacy. **International Journal of "
        "Uncertainty, Fuzziness and Knowledge-Based Systems**, Singapore, v. 10, n. 5, p. 557-570, 2002.",
        "TUKEY, John Wilder. **Exploratory data analysis**. Reading: Addison-Wesley, 1977.",
        "VIRTANEN, Pauli *et al*. SciPy 1.0: fundamental algorithms for scientific computing in Python. "
        "**Nature Methods**, New York, v. 17, n. 3, p. 261-272, 2020.",
        "WASKOM, Michael L. seaborn: statistical data visualization. **Journal of Open Source Software**, "
        "[*s. l.*], v. 6, n. 60, 3021, 2021.",
    ]:
        d.referencia(texto)


def exportar_pdf():
    """Abre o .docx no Word para atualizar sumário, listas e numeração e exportar o PDF."""
    comandos = (
        "$word = New-Object -ComObject Word.Application; $word.Visible = $false; "
        f"$doc = $word.Documents.Open('{ARQUIVO_DOCX}'); "
        "$doc.Fields.Update() | Out-Null; "
        "foreach ($t in $doc.TablesOfContents) { $t.Update() }; "
        "foreach ($t in $doc.TablesOfFigures) { $t.Update() }; "
        "$doc.Save(); "
        f"$doc.ExportAsFixedFormat('{ARQUIVO_PDF}', {FORMATO_PDF_WORD}); "
        "$doc.Close(); $word.Quit()"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", comandos], check=True)


def main():
    desenhar_fluxo_etl(PASTA_FIGURAS / "fluxo_etl.png")

    d = DocumentoABNT()
    elementos_pre_textuais(d)
    d.iniciar_parte_textual()
    for secao in (introducao, descricao_do_dataset, procedimentos, questoes, hipoteses, lgpd, conclusao, referencias):
        secao(d)
    d.salvar(ARQUIVO_DOCX)
    print(f"Documento gerado: {ARQUIVO_DOCX}")

    if "--pdf" in sys.argv:
        exportar_pdf()
        print(f"PDF gerado: {ARQUIVO_PDF}")


if __name__ == "__main__":
    main()
