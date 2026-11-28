# Roteiro da apresentação presencial — Coffee & Health

Apresentação em **30/11**, UC Análise de Dados e Big Data. Este roteiro acompanha o notebook
`notebooks/analise_coffee_health_v1.ipynb` e o documento impresso em `docs/documento/`.

**Como usar**

1. Todos leem a [seção 2](#2-conhecimento-comum-todos-precisam-saber) inteira. O professor pode perguntar qualquer coisa dela a qualquer integrante.
2. Cada um estuda o próprio bloco na [seção 3](#3-roteiro-por-integrante): células do notebook, fala sugerida, números e perguntas.
3. No ensaio de 29/11, cada um apresenta o bloco em voz alta e faz a alteração de código indicada ([seção 4](#4-plano-de-ensaio-2911)).

> **Pendência a decidir antes do ensaio:** as hipóteses dos slides não são as mesmas do notebook v1 e do documento impresso. Veja a [seção 5](#5-pendência-hipóteses-dos-slides--hipóteses-do-notebook-v1).

---

## 1. Distribuição da apresentação

Os blocos seguem a ordem do notebook e crescem em complexidade: o primeiro é descritivo (ler e mostrar os dados) e o último exige estatística inferencial. Os tempos supõem **15 minutos** no total; se o professor der outro tempo, mantenha a proporção.

| Ordem | Integrante | Bloco | Notebook v1 | Slides (título) | Tempo | Complexidade |
|---|---|---|---|---|---|---|
| 1 | Otávio Lorenzo de Freitas Siqueira | Abertura, dataset e Q1 | Seções 1 a 4 (células 0 a 21) | Capa · "Do arquivo CSV às hipóteses" · "synthetic_coffee_health_10000.csv" · "16 colunas, 6 tipos de dado" · "A caixa de ferramentas em Python" | 2 min 30 | Descritivo: mostrar e ler os dados |
| 2 | Gabriel Strapasson Correa | Qualidade/ETL (Q2), perfil (Q3) e consumo (Q4) | Seção 5 e Q3, Q4 (células 22 a 53) | "O original nunca é alterado" · "Uma coluna esconde quase 60% do mistério" · "Quem são essas 10 mil pessoas?" · "O café não tem pátria" | 3 min | Limpeza, contagens e médias por grupo |
| 3 | Pedro Henrique de Lima Gasquez | Relações entre variáveis: Q5, Q6, Q7 e Q9 | Células 54 a 71 e 81 a 86 | "Uma xícara = 95 mg" · "Mais café, menos sono" · "Estresse rouba horas de sono" · "A pista que mudou a análise" | 3 min | Correlação, agrupamento duplo, boxplot e mapa de calor |
| 4 | Pedro Henrique Nicolotti Marcondes da Silveira | Machine Learning (Q8), saúde (Q10) e LGPD | Células 72 a 80 e 87 a 106 | "Problemas de saúde: o culpado não é o café" · cartão "LGPD e ética" de "Antes de tirar conclusões" | 3 min 30 | Árvore de Decisão, *overfitting*, causalidade e k-anonimato |
| 5 | Rodriggo Miranda | Hipóteses H1 a H4, cuidados e conclusão | Seções 8 e 9 (células 107 a 121) | "Quatro hipóteses postas à prova" e seguintes · "Antes de tirar conclusões" · slide final | 3 min | Testes estatísticos, regressão e mediação |

**Por que essa divisão**

- O bloco 1 não tem cálculo novo: é `shape`, `dtypes`, `head()` e `describe()`. Dá para dominar em pouco tempo e abre a apresentação com segurança.
- O bloco 2 acrescenta uma ideia por vez (ausente, duplicado, cópia, média por grupo), sempre com resultado fácil de conferir na tela.
- Os blocos 3, 4 e 5 concentram o que gera mais pergunta difícil: correlação, modelo de classificação, LGPD e p-valor.
- Quem apresenta o bloco 5 também é o **apoio técnico**: se alguém travar numa pergunta de código, `.env` ou Git, ele complementa.

**Regra de passagem:** cada um termina com uma frase que entrega a palavra ao próximo (está no fim de cada roteiro). Evita silêncio e mostra que o grupo conhece o trabalho inteiro.

---

## 2. Conhecimento comum (todos precisam saber)

### 2.1 O projeto em 30 segundos

> "Analisamos um conjunto de dados **sintético** com 10 mil pessoas para investigar como o consumo de café se relaciona com sono, estresse e saúde. Fizemos a carga do CSV, verificamos a qualidade dos dados, tratamos os valores ausentes num fluxo ETL, respondemos às dez questões do enunciado com análise exploratória, avaliamos os riscos de LGPD e testamos quatro hipóteses. A conclusão é que mais café acompanha menos sono, mas o café sozinho não explica os problemas de saúde. E, por serem dados sintéticos, falamos em associação, nunca em causa."

### 2.2 O dataset

- Arquivo: `data/synthetic_coffee_health_10000.csv`. **10.000 registros**, **16 colunas**, cada linha é uma pessoa.
- **Sintético:** foi gerado por computador; nenhuma linha é uma pessoa real. Por isso os resultados mostram como o gerador foi programado, não evidência clínica.
- O CSV **nunca é alterado**. `df_original` guarda a leitura e `df` é a cópia de trabalho.

| Coluna | O que é | Tipo estatístico |
|---|---|---|
| `ID` | Identificador do registro | Identificador (removido no ETL) |
| `Age` | Idade em anos (18 a 80) | Numérica discreta |
| `Gender` | `Male`, `Female`, `Other` | Categórica nominal |
| `Country` | País (20 países) | Categórica nominal |
| `Coffee_Intake` | Consumo de café; a unidade não está no arquivo | Numérica contínua |
| `Caffeine_mg` | Cafeína em miligramas | Numérica contínua |
| `Sleep_Hours` | Horas de sono (3 a 10) | Numérica contínua |
| `Sleep_Quality` | `Poor` < `Fair` < `Good` < `Excellent` | Categórica ordinal |
| `BMI` | Índice de Massa Corporal (IMC) | Numérica contínua |
| `Heart_Rate` | Frequência cardíaca (bpm) | Numérica discreta |
| `Stress_Level` | `Low` < `Medium` < `High` | Categórica ordinal |
| `Physical_Activity_Hours` | Horas de atividade física; período não informado | Numérica contínua |
| `Health_Issues` | `Mild` < `Moderate` < `Severe`; **59,41% ausentes** | Categórica ordinal |
| `Occupation` | `Office`, `Service`, `Student`, `Healthcare`, `Other` | Categórica nominal |
| `Smoking` | 0 = não, 1 = sim | Binária |
| `Alcohol_Consumption` | 0 = não, 1 = sim | Binária |

Contagem por tipo: 5 contínuas, 2 discretas, 3 nominais, 3 ordinais, 2 binárias e 1 identificador.

### 2.3 Bibliotecas Python

| Biblioteca | Para que serve | Onde aparece no notebook |
|---|---|---|
| `pandas` | Ler o CSV e manipular tabelas (DataFrame) | Tudo: `read_csv`, `groupby`, `value_counts`, `describe`, `corr`, `crosstab`, `cut` |
| `matplotlib` | Base dos gráficos: figura, eixos, títulos, rótulos | `plt.subplots`, `ax.bar`, `ax.hist`, `ax.set_title` |
| `seaborn` | Gráficos estatísticos prontos, construídos sobre o matplotlib | `regplot` (Q5), `boxplot` (Q6, Q7), `heatmap` (Q9), `set_theme` |
| `scikit-learn` | Machine Learning | `train_test_split`, `DecisionTreeClassifier`, `accuracy_score` (Q8), `LinearRegression` (H1) |
| `scipy` | Testes estatísticos | `pearsonr`, `spearmanr`, `ttest_ind`, `chi2_contingency`, `f_oneway` (hipóteses) |
| `python-dotenv` | Ler o arquivo `.env` | `load_dotenv` na célula de configuração |
| `os` e `pathlib` | Variáveis de ambiente e caminhos de arquivo | `os.getenv`, `Path` |

Frase para decorar: **"pandas manipula, matplotlib e seaborn desenham, scikit-learn treina o modelo, scipy testa as hipóteses e o dotenv guarda as configurações."**

### 2.4 Conceitos

**Dados e pandas**

- **DataFrame:** tabela do pandas, com linhas e colunas. **Series:** uma coluna só.
- **`df.shape`:** (linhas, colunas). **`df.dtypes`:** tipo de cada coluna. **`df.head()`:** cinco primeiras linhas. **`df.describe()`:** contagem, média, desvio padrão, mínimo, quartis e máximo das colunas numéricas.
- **Tipo no pandas × tipo estatístico:** `int64` é número inteiro, `float64` é decimal e `str` é texto. Isso diz como o dado está guardado, não o que ele significa. `Smoking` é `int64`, mas é uma variável binária, não uma medida.
- **`groupby`:** separa os registros em grupos e calcula algo em cada um. `df.groupby("Gender")["Age"].mean()` é "média de idade em cada gênero".
- **`value_counts()`:** conta quantas vezes cada valor aparece.

**Estatística descritiva**

- **Média:** soma dividida pela quantidade. Sensível a valores extremos.
- **Mediana:** valor do meio quando os dados estão ordenados. Não é puxada por extremos.
- **Média ≈ mediana** indica distribuição equilibrada, sem distorção forte por *outliers*. É o que acontece em quase todo o dataset.
- **Desvio padrão:** quanto os valores se afastam da média, em geral.
- **Outlier:** valor muito distante dos demais.

**Qualidade e ETL**

- **Valor ausente (`NaN`):** informação não registrada. **Não significa zero nem "sem problema".**
- **ETL:** *Extract, Transform, Load*. Extração (ler o CSV), transformação (cópia, duplicados, ausentes, ordinais, remoção do `ID`) e carga (o DataFrame limpo `df`).
- **EDA:** análise exploratória de dados; conhecer os dados com tabelas e gráficos antes de concluir qualquer coisa.

**Relações entre variáveis**

- **Correlação de Pearson (`r`):** vai de −1 a +1. Perto de +1, as duas sobem juntas; perto de −1, uma sobe e a outra desce; perto de 0, não há relação linear.
- **Correlação não é causalidade:** duas coisas variarem juntas não prova que uma causa a outra. Pode haver uma terceira variável por trás, que é o que a H3 mostra com o sono.
- **p-valor:** probabilidade de ver uma diferença daquele tamanho se, na verdade, não existisse associação. Abaixo de 0,05, dizemos que é estatisticamente significativa. Com 10 mil registros, diferenças pequenas já ficam significativas, então significativo não quer dizer importante.

**Machine Learning (Q8)**

- **Classificação:** prever uma categoria. Aqui, a qualidade do sono.
- **Treino e teste:** 80% dos dados ensinam o modelo e 20% ficam escondidos para avaliar.
- **Acurácia:** percentual de acertos no teste.
- **Overfitting:** o modelo decora o treino (100% de acerto) e erra em dados novos (38,9%).

**LGPD**

- **Dado pessoal:** relacionado a pessoa identificada ou identificável. **Dado sensível:** entre outros, dado de saúde.
- **Anonimização:** impedir que o dado seja ligado à pessoa. Tirar o `ID` não basta.

**Boas práticas do projeto**

- **Números fixos ficam no `.env`** (semente aleatória, tamanho do teste, top 5, limites das faixas), não espalhados no código. Muda-se num lugar só.
- **`RANDOM_STATE=42`:** semente que faz o sorteio de treino e teste dar sempre o mesmo resultado.
- **Git com branch e pull request:** cada etapa foi feita numa branch `feat/` ou `fix/` e revisada antes de entrar na `main`.

### 2.5 Números que todos devem saber de cor

| O quê | Valor |
|---|---|
| Registros e colunas | 10.000 e 16 |
| Ausentes em `Health_Issues` | 5.941 (59,41%); as outras 15 colunas estão completas |
| Duplicados | Nenhum |
| Gênero | `Female` 50,01% · `Male` 47,73% · `Other` 2,26% |
| Idade média | cerca de 35 anos |
| Consumo médio de café | 2,51 (mínimo 0, máximo 8,2) |
| Sono médio | 6,6 horas |
| Fumantes e consumo de álcool | 20% e 30% |
| Café × cafeína | r = 0,9998; cerca de 95 mg por unidade |
| Café por qualidade do sono | `Poor` 2,98 · `Excellent` 2,05 |
| Sono por estresse | `Low` 7,25 h · `Medium` 5,58 h · `High` 4,45 h |
| Acurácia da árvore (Q8) | 56,40%, igual a chutar sempre `Good` (56,37%) |
| Café × horas de sono (H1) | r = −0,19; cerca de 10 minutos a menos por unidade |

### 2.6 O fio da história

1. Os dados estão limpos, exceto por uma coluna com quase 60% de vazios.
2. As pessoas e os países são muito parecidos entre si no consumo de café.
3. Café e cafeína são quase a mesma informação.
4. Quem dorme pior e quem está mais estressado bebe mais café.
5. Estresse e qualidade do sono, neste dataset, são a mesma informação escrita de dois jeitos.
6. O modelo de ML não consegue prever o sono só com café e dados corporais.
7. O café não explica os problemas de saúde; o que aparece é o sono no meio do caminho.
8. Tudo isso vale para dados sintéticos, com cuidado ético e de LGPD.

### 2.7 Perguntas que qualquer integrante pode receber

| Pergunta | Resposta |
|---|---|
| O que quer dizer "dataset sintético"? | Foi gerado por computador, não coletado de pessoas. Serve para estudo; os padrões refletem as regras do gerador. |
| Então o café causa problema de saúde? | Não dá para afirmar. A análise é exploratória, mostra associação, os dados são sintéticos e o grupo `Severe` até consome menos café que os outros. |
| Por que não preencheram os vazios de `Health_Issues`? | Porque são quase 60% da coluna. Preencher com `Mild` ou tratar como "sem problema" inventaria informação. Rotulamos como `Não informado` e, na Q10, filtramos só os preenchidos. |
| Como garantem que o arquivo original não foi alterado? | O CSV só é lido. Trabalhamos em `df`, cópia de `df_original`, e no fim conferimos que o original continua com os 5.941 ausentes. |
| Qual a diferença entre média e mediana? | A média soma e divide; a mediana é o valor central. A mediana não é puxada por extremos. Quando as duas são próximas, não há distorção por *outliers*. |
| Para que serve o `.env`? | Guarda os valores fixos do projeto, como a semente e o tamanho do teste, fora do código. |
| Qual a unidade de `Coffee_Intake`? | O arquivo não informa. Como cada unidade equivale a cerca de 95 mg de cafeína, é compatível com xícaras, mas tratamos como "unidade de consumo". |
| Quem fez o quê? | Cada um responde pelo próprio bloco, e todos revisaram o notebook inteiro pelos pull requests. |
| Usaram inteligência artificial? | Sim, como apoio, e isso está declarado na seção do documento impresso sobre IA generativa. O grupo revisou e sabe explicar cada trecho. |

### 2.8 Se o professor pedir para alterar o código

O enunciado avisa que isso pode acontecer. Regras para não se perder:

- Antes da apresentação, rode **Restart & Run All** e confirme que não há erro.
- Para testar algo, **crie uma célula nova** abaixo da original em vez de editar a que funciona.
- Depois de alterar, rode a célula e leia o resultado em voz alta.
- Os valores vêm do `.env`. Se mudar o `.env`, é preciso **reiniciar o kernel**, porque o `load_dotenv` não sobrescreve o que já foi carregado. Na hora, é mais rápido redefinir a variável numa célula, por exemplo `TOP_N_PAISES = 10`.
- Ao agrupar por `Sleep_Quality`, `Stress_Level` ou `Health_Issues`, use `observed=True`.

Alterações que todos devem conseguir fazer:

```python
df.head(10)                                   # dez primeiras linhas
df["Age"].describe()                          # resumo de uma coluna
df["Occupation"].value_counts()               # contagem por categoria
df.groupby("Occupation")["Coffee_Intake"].mean()   # média por grupo
df["Coffee_Intake"].corr(df["Sleep_Hours"])   # correlação entre duas colunas
```

---

## 3. Roteiro por integrante

### 3.1 Otávio Lorenzo de Freitas Siqueira — Abertura, dataset e Q1

**O que você apresenta:** quem somos, qual é o tema, o que há no arquivo e as ferramentas usadas. Seu bloco é o cartão de visitas do trabalho.

**O que estudar no notebook:** células 0 a 21. São seis comandos curtos; rode um por um e veja o que aparece.

| Comando | O que mostra | Resultado |
|---|---|---|
| `pd.read_csv(DATA_PATH)` | Lê o arquivo CSV e cria a tabela | `df_original` |
| `df_original.copy()` | Faz uma cópia para trabalhar | `df` |
| `df.shape` | Linhas e colunas | (10000, 16) |
| `df.dtypes` | Tipo de cada coluna | 5 inteiras, 5 decimais, 6 de texto |
| `df.head()` | Cinco primeiras linhas | Já aparece `NaN` em `Health_Issues` |
| `df.describe()` | Resumo estatístico das colunas numéricas | Idade média 35, café 2,5, sono 6,6 h |

**Conceitos do seu bloco**

- **CSV:** arquivo de texto em que cada linha é um registro e as colunas são separadas por vírgula.
- **DataFrame:** a tabela do pandas.
- **Tipos de variável:** numérica (contínua ou discreta), categórica (nominal ou ordinal), binária e identificador. Exemplos para citar: `Coffee_Intake` é contínua, `Age` é discreta, `Country` é nominal, `Sleep_Quality` é ordinal e `Smoking` é binária.
- **Nominal × ordinal:** país não tem ordem; qualidade do sono tem (`Poor` é pior que `Good`).
- **Média de uma coluna 0/1 é uma proporção:** a média de `Smoking` é 0,20, ou seja, 20% fumam.

**Fala sugerida (cerca de 2 min 30)**

> "Bom dia. Somos o grupo do projeto Coffee & Health: Gabriel, Pedro Gasquez, Pedro Nicolotti, Rodriggo e eu, Otávio.
>
> Nosso trabalho investiga como o consumo de café se relaciona com sono, estresse e saúde. Usamos o arquivo `synthetic_coffee_health_10000.csv`. É um conjunto de dados sintético, ou seja, gerado por computador. Por isso, tudo o que vamos mostrar são associações nos dados, e não prova de causa e efeito.
>
> O arquivo tem 10 mil registros e 16 colunas, e cada linha representa uma pessoa. Carregamos o arquivo com o pandas, usando `read_csv`, e logo fizemos uma cópia, para nunca alterar o original.
>
> Com `shape` vimos o tamanho, com `dtypes` os tipos, com `head` as cinco primeiras linhas e com `describe` o resumo estatístico. A idade média é de cerca de 35 anos, o consumo médio de café é 2,5 e a média de sono é de 6,6 horas.
>
> Também classificamos cada coluna pelo tipo de dado: 5 numéricas contínuas, como o consumo de café; 2 discretas, como a idade; 3 categóricas nominais, como o país; 3 ordinais, como a qualidade do sono; 2 binárias, que são fumo e álcool; e 1 identificador.
>
> As ferramentas foram todas em Python: pandas para manipular os dados, matplotlib e seaborn para os gráficos, scikit-learn para o modelo de Machine Learning e scipy para os testes estatísticos.
>
> Já nas primeiras linhas notamos valores vazios na coluna de problemas de saúde. O Gabriel vai mostrar como tratamos isso."

**Cola de bolso:** 10.000 linhas · 16 colunas · idade 35 · café 2,5 · sono 6,6 h · 20% fumam · 30% bebem.

**Perguntas prováveis**

| Pergunta | Resposta |
|---|---|
| O que o `describe()` mostra? | Contagem, média, desvio padrão, mínimo, os quartis (25%, 50%, 75%) e o máximo de cada coluna numérica. |
| O que é o 50% do `describe()`? | É a mediana, o valor do meio. |
| Faz sentido a média do `ID`? | Não. O `ID` só identifica o registro; não é uma medida. Por isso ele é removido depois. |
| Por que `Age` é discreta e `BMI` é contínua? | A idade está em anos inteiros; o IMC aceita casas decimais. |
| Qual a diferença entre `int64`, `float64` e `str`? | Inteiro, decimal e texto. É como o pandas guarda o dado. |
| `Smoking` é número. Por que não é numérica? | Porque 0 e 1 são códigos para "não" e "sim". É uma variável binária. |
| Por que fizeram uma cópia do DataFrame? | Para preservar os dados originais e poder comparar antes e depois da limpeza. |
| O que é `NaN`? | É como o pandas representa um valor ausente. |

**Alteração de código para treinar**

```python
df.head(10)                    # mostrar 10 linhas em vez de 5
df.tail()                      # cinco últimas linhas
df["Sleep_Hours"].describe()   # resumo de uma coluna só
df["Country"].nunique()        # quantos países diferentes (20)
```

**Passagem:** "O Gabriel vai mostrar como tratamos isso."

---

### 3.2 Gabriel Strapasson Correa — Qualidade/ETL (Q2), perfil (Q3) e consumo (Q4)

**O que você apresenta:** como verificamos e limpamos os dados, quem são as pessoas e quanto café consomem.

**O que estudar no notebook:** células 22 a 53.

| Trecho | Função | O que faz |
|---|---|---|
| Q2 | `df_original.isnull().sum()` | Conta os vazios de cada coluna |
| Q2 | `df_original.isnull().mean() * 100` | Percentual de vazios |
| Q2 | `df_original.duplicated().sum()` | Conta linhas repetidas |
| ETL | `drop_duplicates()` | Remove repetidas, se houver |
| ETL | `fillna("Não informado")` | Rotula os vazios de `Health_Issues` |
| ETL | `pd.Categorical(..., ordered=True)` | Define a ordem das categorias ordinais |
| ETL | `drop(columns="ID")` | Remove o identificador |
| Q3 | `value_counts(normalize=True)` | Proporção de cada gênero |
| Q3 e Q4 | `groupby(...).agg(["count", "mean", "median", "std"])` | Várias estatísticas por grupo de uma vez |
| Q4 | `sort_values("Média", ascending=False).head(TOP_N_PAISES)` | Ordena e pega os cinco maiores |
| Gráficos | `ax.bar`, `ax.hist`, `ax.barh`, `ax.axhline` | Barras, histograma, barras horizontais e linha de referência |

**Conceitos do seu bloco**

- **ETL** em três fases: extração (ler o CSV), transformação (cinco passos) e carga (`df` limpo).
- **Os cinco passos da transformação:** cópia → duplicados → ausentes → ordinais → remoção do `ID`.
- **Três verificações de duplicados:** linha inteira repetida, linha repetida ignorando o `ID` (a mesma pessoa cadastrada duas vezes) e `ID` repetido. As três deram zero.
- **Por que ordenar as categorias:** sem isso, gráficos e tabelas saem em ordem alfabética (`Excellent`, `Fair`, `Good`, `Poor`), o que atrapalha a leitura.
- **Histograma:** mostra quantos registros caem em cada faixa de valor.
- **Média × mediana:** se forem próximas, não há distorção por valores extremos.

**Fala sugerida (cerca de 3 min)**

> "Antes de analisar, verificamos a qualidade dos dados. Com `isnull().sum()` contamos os valores ausentes em cada coluna. Das 16 colunas, 15 estão completas. Só `Health_Issues` tem vazios: 5.941 registros, ou 59,41%.
>
> Também procuramos duplicados de três formas: linhas inteiras repetidas, linhas iguais com `ID` diferente e `ID` repetido. Não encontramos nenhum.
>
> O tratamento seguiu um fluxo ETL. Na extração, lemos o CSV. Na transformação, trabalhamos numa cópia e fizemos cinco passos: cópia, remoção de duplicados, rótulo `Não informado` nos vazios, ordenação das categorias ordinais e remoção do `ID`. Na carga, ficamos com o DataFrame limpo, usado em todo o restante.
>
> Um ponto importante: vazio não significa que a pessoa não tem problema de saúde. Significa só que a informação não foi registrada. Por isso não preenchemos com a categoria mais comum, o que alteraria quase 60% da coluna.
>
> Sobre o perfil das pessoas: 50% são do gênero feminino, 47,7% do masculino e 2,3% estão em `Other`. A idade média é praticamente a mesma nos três grupos, em torno de 35 anos, e a mediana fica muito próxima da média.
>
> Sobre o consumo de café: a média é 2,51, o mínimo é zero e o máximo é 8,2. Os cinco países com maior média são Espanha, Noruega, Reino Unido, China e Estados Unidos. Mas a diferença é mínima: entre os 20 países, a média vai de 2,41 a 2,60. Neste dataset, o país não muda o consumo.
>
> Se perfil e país não diferenciam as pessoas, o que diferencia? O Pedro Gasquez mostra as relações entre as variáveis."

**Números-chave:** 5.941 ausentes (59,41%) · 0 duplicados · `Female` 5.001 · `Male` 4.773 · `Other` 226 · café 2,51 (0 a 8,2) · 558 pessoas (5,58%) com consumo zero · Espanha 2,60 e Bélgica 2,41.

**Perguntas prováveis**

| Pergunta | Resposta |
|---|---|
| Por que não excluíram as linhas com valor ausente? | Perderíamos quase 60% dos registros em análises que nem usam essa coluna. Com o rótulo, mantemos os 10 mil e só filtramos quando a pergunta exige, como na Q10. |
| Por que não preencheram com a moda (`Mild`)? | Seria inventar um diagnóstico para 5.941 pessoas e distorceria qualquer comparação. |
| No CSV está escrito `None`. Como virou ausente? | O `read_csv` reconhece o texto `None` como valor ausente e converte para `NaN`. |
| O que `isnull()` devolve? | `True` onde está vazio e `False` onde está preenchido. O `.sum()` soma os `True`, que valem 1. |
| Por que remover o `ID`? | Ele não é usado nas análises e identifica o registro. É uma medida de minimização de dados. |
| O que é `pd.Categorical` com `ordered=True`? | Transforma a coluna em categórica e define a ordem das categorias, como `Poor` < `Fair` < `Good` < `Excellent`. |
| `Health_Issues` também ficou ordenada? | Ela ficou com as categorias na sequência certa, mas sem `ordered=True`, porque `Não informado` não é maior nem menor que as outras. |
| O grupo `Other` tem 226 pessoas. Isso importa? | Sim. Com grupo pequeno, a média oscila mais, então comparamos com cautela. |
| Espanha é o país que mais consome café? | Neste dataset, tem a maior média, mas por 0,01 de diferença. Na prática, os países empatam. |
| Para que serve o `TOP_N_PAISES`? | É a quantidade de países no ranking, definida no `.env`. Mudando o valor, o ranking muda sem mexer no código. |

**Alteração de código para treinar**

```python
# Top 10 em vez de top 5
consumo_por_pais.head(10)

# Os cinco países com MENOR média
consumo_por_pais.tail(5)

# Trocar gênero por ocupação na Q3
df["Occupation"].value_counts()
df.groupby("Occupation")["Age"].mean().round(2)

# Média de sono por gênero
df.groupby("Gender")["Sleep_Hours"].mean().round(2)
```

**Passagem:** "O Pedro Gasquez mostra as relações entre as variáveis."

---

### 3.3 Pedro Henrique de Lima Gasquez — Relações entre variáveis (Q5, Q6, Q7 e Q9)

**O que você apresenta:** como café, cafeína, sono e estresse se relacionam, e a descoberta que muda a leitura do dataset.

**O que estudar no notebook:** células 54 a 71 (Q5, Q6, Q7) e 81 a 86 (Q9).

| Questão | Função | O que faz |
|---|---|---|
| Q5 | `df["Coffee_Intake"].corr(df["Caffeine_mg"])` | Correlação de Pearson entre duas colunas |
| Q5 | `sns.regplot` | Dispersão com a reta de tendência |
| Q6, Q7 | `groupby(..., observed=True).agg([...])` | Estatísticas por categoria, só as que existem |
| Q6, Q7 | `sns.boxplot` | Distribuição de cada grupo |
| Q9 | `groupby(["Stress_Level", "Sleep_Quality"])` | Agrupamento por duas colunas |
| Q9 | `agg(Pessoas=("Coffee_Intake", "count"), ...)` | Agregação nomeada: uma estatística por coluna |
| Q9 | `pivot_table` e `sns.heatmap` | Tabela cruzada e mapa de calor |

**Conceitos do seu bloco**

- **Correlação de Pearson:** mede relação **linear**, de −1 a +1. Referência prática: abaixo de 0,3 é fraca, de 0,3 a 0,7 é moderada, acima de 0,7 é forte.
- **Gráfico de dispersão:** cada ponto é uma pessoa; se os pontos formam uma reta, a correlação é forte.
- **Boxplot:** a caixa cobre os 50% centrais dos dados (do 1º ao 3º quartil), a linha dentro é a mediana, as hastes mostram a faixa típica e os pontos soltos são *outliers*.
- **Mapa de calor:** tabela em que a cor representa o valor; quanto mais escuro, maior a média.
- **Variável redundante:** duas colunas que carregam a mesma informação (`Coffee_Intake` e `Caffeine_mg`).
- **Tamanho do grupo:** uma média de grupo pequeno é menos confiável; por isso o gráfico mostra o `n`.

**Fala sugerida (cerca de 3 min)**

> "Começamos pela relação entre café e cafeína. A correlação de Pearson é 0,9998, praticamente perfeita. No gráfico de dispersão os pontos formam uma reta. Cada unidade de café equivale a cerca de 95 miligramas de cafeína, valor próximo ao de uma xícara. Na prática, as duas colunas trazem a mesma informação.
>
> Depois, café e qualidade do sono. Agrupamos por `Sleep_Quality` e calculamos a média de consumo. Quem tem sono `Poor` consome em média 2,98; quem tem sono `Excellent`, 2,05. A média cai de forma contínua conforme o sono melhora, e a mediana acompanha, então não é efeito de valores extremos.
>
> Em seguida, sono e estresse. Com estresse baixo, a média é de 7,25 horas de sono; com estresse médio, 5,58; com estresse alto, 4,45. São quase três horas de diferença. E, pelos boxplots, as faixas quase não se sobrepõem.
>
> Isso nos levou à análise conjunta. Cruzamos estresse com qualidade do sono, o que daria 12 combinações. Só 4 existem nos dados: estresse alto sempre com sono `Poor`, médio sempre com `Fair` e baixo com `Good` ou `Excellent`.
>
> Ou seja, neste dataset sintético, estresse e qualidade do sono são a mesma informação escrita de duas formas, e ambas derivam das horas de sono. O maior consumo de café está no grupo estresse alto com sono ruim, 2,98, que também é o menor grupo, com menos de 10% das pessoas.
>
> Essa descoberta explica o resultado do modelo de Machine Learning, que o Pedro Nicolotti apresenta agora."

**Números-chave:** r = 0,9998 · 95 mg por unidade · café por sono: 2,98 / 2,76 / 2,45 / 2,05 · sono por estresse: 7,25 / 5,58 / 4,45 h · 4 de 12 combinações · `High`×`Poor` 961 pessoas (9,61%) · `Low`×`Good` 5.637 (56,37%).

**Faixas de horas de sono (explicam as 4 combinações):** `Poor` de 3 a 5 h · `Fair` de 5 a 6 h · `Good` de 6 a 8 h · `Excellent` de 8 a 10 h. O estresse segue os mesmos cortes: `High` de 3 a 5 h, `Medium` de 5 a 6 h e `Low` de 6 a 10 h.

**Perguntas prováveis**

| Pergunta | Resposta |
|---|---|
| O que significa r = 0,9998? | Relação linear positiva quase perfeita: sabendo o consumo de café, sabemos a cafeína. |
| Correlação alta prova que café causa cafeína? | Aqui a relação é por construção: a cafeína foi calculada a partir do consumo. Em geral, correlação sozinha não prova causa. |
| Então o café causa sono ruim? | Não podemos afirmar. Pode ser o contrário: quem dorme mal toma mais café para ficar acordado. A análise só mostra que andam juntos. |
| Por que só 4 combinações? | Porque o gerador definiu estresse e qualidade do sono pelas mesmas faixas de horas de sono. |
| O que é o `observed=True`? | Faz o `groupby` mostrar só as categorias e combinações que existem nos dados; sem ele, apareceriam as 12, oito delas vazias. |
| Como se lê um boxplot? | A linha do meio é a mediana, a caixa tem metade dos dados e os pontos fora das hastes são valores atípicos. |
| Por que mostrar o `n` de cada grupo? | Porque o enunciado pede para interpretar considerando a quantidade de registros; média de grupo pequeno é menos estável. |
| Por que a correlação café × sono é fraca (−0,19) se as médias por grupo são tão diferentes? | A correlação mede a relação pessoa a pessoa, com muita variação individual. As médias por grupo escondem essa variação. As duas leituras são verdadeiras. |
| Qual a diferença entre `groupby` e `pivot_table`? | O `groupby` devolve uma lista de grupos; a `pivot_table` organiza o mesmo resultado em linhas e colunas, formato que o mapa de calor precisa. |

**Alteração de código para treinar**

```python
# Correlação entre outras duas colunas
df["Coffee_Intake"].corr(df["Sleep_Hours"])        # cerca de -0,19
df["Coffee_Intake"].corr(df["Heart_Rate"])         # cerca de 0,06

# Matriz de correlação de várias colunas
df[["Coffee_Intake", "Sleep_Hours", "BMI", "Heart_Rate"]].corr().round(2)

# Trocar a variável analisada na Q7
df.groupby("Stress_Level", observed=True)["Coffee_Intake"].mean().round(2)

# Tabela cruzada das combinações da Q9
pd.crosstab(df["Stress_Level"], df["Sleep_Quality"])
```

**Passagem:** "Essa descoberta explica o resultado do modelo de Machine Learning, que o Pedro Nicolotti apresenta agora."

---

### 3.4 Pedro Henrique Nicolotti Marcondes da Silveira — Machine Learning (Q8), saúde (Q10) e LGPD

**O que você apresenta:** o modelo de classificação e por que ele não funciona, a análise dos problemas de saúde e o tratamento ético dos dados.

**O que estudar no notebook:** células 72 a 80 (Q8), 87 a 94 (Q10) e 95 a 106 (LGPD).

| Trecho | Função | O que faz |
|---|---|---|
| Q8 | `train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)` | Separa 8.000 registros para treino e 2.000 para teste, mantendo a proporção das classes |
| Q8 | `DecisionTreeClassifier(max_depth=3)` e `.fit` | Cria e treina a árvore |
| Q8 | `.predict` e `accuracy_score` | Prevê e mede o percentual de acerto |
| Q8 | `classification_report`, `ConfusionMatrixDisplay` | Acerto por classe e matriz de confusão |
| Q8 | `feature_importances_` | Peso de cada atributo na decisão |
| Q10 | `df[df["Health_Issues"] != "Não informado"]` | Filtra só os registros preenchidos |
| Q10 | `pd.crosstab(..., normalize="index") * 100` | Percentual de fumantes dentro de cada categoria |
| LGPD | `groupby(colunas).size()` | Tamanho de cada grupo de quase-identificadores |
| LGPD | `pd.cut(df["Age"], bins=FAIXAS_ETARIAS)` | Transforma idade exata em faixa etária |

**Conceitos do seu bloco**

- **Árvore de Decisão:** sequência de perguntas do tipo "cafeína maior que X?", que termina numa classe prevista.
- **Atributos (X) e alvo (y):** X são as seis colunas usadas para prever; y é `Sleep_Quality`.
- **`stratify=y`:** garante a mesma proporção de `Poor`, `Fair`, `Good` e `Excellent` no treino e no teste.
- **Overfitting:** a árvore sem limite de profundidade acerta 100% no treino e 38,90% no teste; ela decorou em vez de aprender.
- **Poda (`max_depth=3`):** limitar a profundidade reduz o overfitting.
- **Baseline:** o resultado de um "modelo" trivial. Prever sempre `Good` acerta 56,37%. Um modelo só é útil se superar isso.
- **Matriz de confusão:** linhas são as classes reais, colunas são as previstas; a diagonal são os acertos.
- **Quase-identificador:** dado que sozinho não identifica, mas combinado identifica (`Age`, `Gender`, `Country`, `Occupation`).
- **k-anonimato:** cada combinação de quase-identificadores deve aparecer em pelo menos k registros. Usamos k = 5.
- **Generalização e supressão:** trocar o valor exato por uma faixa; retirar os registros que continuam em grupos pequenos.

**Fala sugerida (cerca de 3 min 30)**

> "Na questão 8, criamos uma Árvore de Decisão para prever a qualidade do sono a partir de seis atributos: consumo de café, cafeína, idade, IMC, frequência cardíaca e atividade física. O `ID` ficou de fora.
>
> Separamos 80% dos dados para treino e 20% para teste, de forma estratificada. A árvore sem limite de profundidade acertou 100% no treino e só 38,9% no teste, um caso claro de overfitting. Limitando a profundidade a 3, a acurácia no teste foi de 56,40%.
>
> Parece razoável, mas não é: prever sempre `Good`, a classe mais comum, já acerta 56,37%. Nosso modelo empata com o chute. O motivo é o que o Pedro mostrou: a qualidade do sono depende das horas de sono, que não estão entre os seis atributos pedidos no enunciado.
>
> Na questão 10, analisamos só os 4.059 registros com `Health_Issues` preenchido. São 3.579 `Mild`, 463 `Moderate` e apenas 17 `Severe`. O IMC sobe com a gravidade, de 24,4 para 27,3 e 32,0. A frequência cardíaca e a proporção de fumantes sobem pouco. Já o café não segue esse padrão: o grupo `Severe` consome menos, 2,49, do que o `Mild`, 2,69.
>
> Então não podemos afirmar que o café causa problemas de saúde. Associação não é causalidade, não há tendência crescente, o grupo `Severe` tem só 17 pessoas e os dados são sintéticos.
>
> Por fim, a LGPD. Oito das 16 colunas são dados sensíveis de saúde. Remover o `ID` não anonimiza: combinando idade, gênero, país e ocupação, 89% dos registros ficam em grupos com menos de cinco pessoas, e 3.084 são únicos.
>
> Aplicamos duas medidas: generalização, trocando a idade exata por faixas etárias, e supressão dos registros que continuavam em grupos pequenos. O risco caiu de 89% para zero, preservando 97,6% dos registros.
>
> Com os dados tratados, o Rodriggo apresenta as hipóteses que testamos."

**Números-chave:** treino 8.000 e teste 2.000 · árvore livre 100% / 38,90% · podada 56,51% / 56,40% · baseline 56,37% · `Caffeine_mg` com 88,38% da importância · 4.059 preenchidos: 3.579 / 463 / 17 · IMC 24,36 / 27,26 / 31,98 · fumantes 19,22% / 22,89% / 23,53% · café 2,69 / 2,80 / 2,49 · risco de reidentificação 89,1% → 2,37% → 0% · 9.763 registros preservados.

**Perguntas prováveis**

| Pergunta | Resposta |
|---|---|
| Por que separar treino e teste? | Para avaliar o modelo em dados que ele nunca viu. Avaliar no próprio treino mede memória, não aprendizado. |
| O que é overfitting? | O modelo se ajusta demais ao treino, inclusive ao ruído, e erra em dados novos. Vimos 100% no treino e 38,9% no teste. |
| Uma acurácia de 56% é boa? | Não. É igual à de prever sempre `Good`. O modelo não aprendeu nada útil. |
| Como melhorar o modelo? | Incluindo `Sleep_Hours`: a acurácia no teste vai para cerca de 97%. Não usamos porque o enunciado define os seis atributos, e porque seria quase "entregar a resposta". |
| Por que `random_state=42`? | Fixa o sorteio para o resultado ser reproduzível. O 42 é convenção; qualquer número serviria. |
| Por que `Caffeine_mg` e `Coffee_Intake` juntos, se são redundantes? | O enunciado pede os dois. A árvore usa praticamente só um deles, por isso a importância se concentra na cafeína. |
| Por que não usar o `ID` como atributo? | É um número sequencial sem relação com o sono; o modelo poderia decorar registros por ele. |
| O percentual de fumantes em `Severe` é confiável? | Pouco. Com 17 pessoas, um fumante a mais muda o percentual em quase 6 pontos. |
| Por que tratar LGPD se os dados são sintéticos? | Porque a mesma estrutura, coletada de pessoas reais, estaria sujeita à lei. Mostramos como o projeto se comportaria. |
| Qual a diferença entre anonimização e pseudonimização? | Na pseudonimização, troca-se o identificador por um código e ainda é possível voltar à pessoa com uma chave. Na anonimização, isso não é mais possível, e o dado deixa de ser pessoal (art. 12). |
| Qual base legal permitiria tratar esses dados? | Por serem dados de saúde, uma das hipóteses do art. 11, como consentimento específico do titular ou estudo por órgão de pesquisa, com anonimização sempre que possível. |
| Por que a última faixa etária vai de 45 a 80? | Há só 185 registros acima de 60 anos. Com uma faixa separada, a supressão eliminava todos os idosos. Juntar reduz a precisão, mas não apaga um grupo. |
| Por que k = 5? | É um valor de referência comum e está no `.env`. Aumentar o k protege mais e descarta mais registros. |

**Alteração de código para treinar**

```python
# Mudar a profundidade da árvore
modelo = DecisionTreeClassifier(max_depth=5, random_state=RANDOM_STATE).fit(X_train, y_train)
accuracy_score(y_test, modelo.predict(X_test))          # cerca de 0,558

# Incluir Sleep_Hours nos atributos
X2 = df[ATRIBUTOS_Q8 + ["Sleep_Hours"]]
X2_train, X2_test, y2_train, y2_test = train_test_split(
    X2, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
)
modelo2 = DecisionTreeClassifier(max_depth=3, random_state=RANDOM_STATE).fit(X2_train, y2_train)
accuracy_score(y2_test, modelo2.predict(X2_test))       # cerca de 0,97

# Q10 com outra coluna
df_saude.groupby("Health_Issues", observed=True)["Age"].mean().round(2)

# Risco de reidentificação com outro k
medir_risco(df, QUASE_IDENTIFICADORES, k=10)
```

**Passagem:** "Com os dados tratados, o Rodriggo apresenta as hipóteses que testamos."

---

### 3.5 Rodriggo Miranda — Hipóteses H1 a H4, cuidados e conclusão

**O que você apresenta:** as quatro hipóteses do grupo, cada uma com enunciado, análise, resultado e conclusão, e o fechamento do trabalho. Você também é o apoio técnico nas perguntas de código.

**O que estudar no notebook:** células 107 a 121.

| Hipótese | Função | O que faz |
|---|---|---|
| H1 | `stats.pearsonr`, `stats.spearmanr` | Correlação com p-valor |
| H1 | `LinearRegression().fit(X, y)` e `.coef_` | Regressão linear múltipla e coeficiente de cada preditor |
| H1, H2, H3 | `pd.cut(coluna, bins=..., labels=...)` | Divide uma variável contínua em faixas |
| H2, H4 | `stats.ttest_ind(a, b)` | Compara a média de dois grupos |
| H2, H4 | `stats.chi2_contingency(pd.crosstab(a, b))` | Testa associação entre duas variáveis categóricas |
| H3 | `pivot_table(index="Sleep_Quality", columns="Consumo", ...)` | Taxa de problemas dentro de cada estrato |
| H4 | `stats.f_oneway(grupo1, grupo2, grupo3, ...)` | ANOVA: compara a média de três ou mais grupos |

**Conceitos do seu bloco**

- **Hipótese:** afirmação testável. Estrutura usada: enunciado → dados → análise → resultado → conclusão.
- **p-valor:** probabilidade de observar uma diferença daquele tamanho se não houvesse associação. Abaixo de 0,05, a diferença é estatisticamente significativa.
- **Significância × relevância:** com 10 mil registros, uma diferença de 1 bpm dá p < 0,001. É real nos dados, mas pequena na prática.
- **Pearson × Spearman:** Pearson mede relação linear; Spearman usa a ordem dos valores e capta relações crescentes ou decrescentes que não são retas. Deram quase o mesmo, o que reforça o resultado.
- **R²:** parcela da variação de uma variável explicada pela outra. r = −0,19 dá R² = 3,62%.
- **Regressão múltipla e controle:** o coeficiente do café é o efeito associado a uma unidade a mais, mantendo fixos idade, IMC, atividade física, fumo e álcool.
- **Teste *t*:** duas médias. **ANOVA:** três ou mais médias. **Qui-quadrado:** duas variáveis categóricas.
- **Variável mediadora e estratificação:** na H3, o sono fica entre o café e a saúde. Ao comparar pessoas com a mesma qualidade de sono, a diferença por consumo de café some.
- **Efeito de limiar × efeito contínuo:** degrau (piora de uma vez ao passar de um valor) ou rampa (piora aos poucos).

**Fala sugerida (cerca de 3 min)**

> "Com base na análise exploratória, formulamos quatro hipóteses e testamos cada uma com a mesma estrutura: enunciado, dados, análise, resultado e conclusão.
>
> Hipótese 1: mais café está associado a menos horas de sono. A correlação é −0,19, com p menor que 0,001. Na regressão, controlando idade, IMC, atividade física, fumo e álcool, cada unidade a mais de café corresponde a cerca de 10 minutos a menos de sono. A média cai de 6,96 horas, em quem consome até uma unidade, para 6,12, em quem passa de cinco. Hipótese confirmada, mas com efeito pequeno: o café explica só 3,6% da variação do sono.
>
> Hipótese 2: passar de 400 miligramas de cafeína por dia marca uma piora clara. Quem passa de 400 dorme menos, 6,24 contra 6,69 horas, e tem mais registros de problemas de saúde, 49,7% contra 39,3%. Mas, olhando por faixas, a piora é gradual: é uma rampa, não um degrau. Hipótese parcialmente confirmada.
>
> Hipótese 3: o café só se associa à saúde por meio do sono. Sem controle, a taxa de problemas sobe de 37% para 46% entre quem consome menos e mais de três unidades. Mas, comparando pessoas com a mesma qualidade de sono, a diferença desaparece: em `Good`, 14,9% contra 14,2%. Hipótese confirmada: a associação entre café e saúde passa pelo sono.
>
> Hipótese 4: tabagismo, álcool e atividade física influenciam a saúde. Aqui, o resultado surpreende: fumantes e não fumantes têm praticamente a mesma taxa de problemas, 39,8% contra 40,8%, com p de 0,45. O mesmo vale para álcool e atividade física. Hipótese rejeitada. Isso contraria o conhecimento médico e mostra um limite do dataset: o gerador sintético não modelou esses efeitos.
>
> Antes de concluir, os cuidados: os dados são sintéticos, correlação não é causa, quase 60% da coluna de saúde está vazia, alguns grupos são muito pequenos e a unidade do consumo de café não é informada.
>
> Nossa conclusão: mais café acompanha menos sono e mais estresse, mas o café, sozinho, não explica os problemas de saúde. E o próprio trabalho mostra por que é preciso conhecer a origem dos dados antes de confiar no que eles dizem. Obrigado. Estamos à disposição para perguntas."

**Números-chave**

| Hipótese | Resultado | Veredito |
|---|---|---|
| H1 — café e duração do sono | r = −0,1903 (Spearman −0,1901); R² = 3,62%; −0,16 h por unidade (cerca de 10 min); 6,96 h → 6,12 h | Confirmada, com efeito pequeno |
| H2 — limite de 400 mg | 1.246 pessoas (12,46%) acima; sono 6,24 × 6,69 h; FC 71,48 × 70,49 bpm; problemas 49,68% × 39,30%; todos com p < 0,001 | Parcialmente confirmada: piora gradual |
| H3 — mediação pelo sono | Geral: 37,11% × 46,44%; em `Good`: 14,92% × 14,17%; em `Excellent`: 16,67% × 15,68%; `Fair` e `Poor`: 100% nos dois | Confirmada |
| H4 — hábitos de vida | Fumo 39,82% × 40,78% (p = 0,4477); álcool 39,81% × 40,93% (p = 0,3062); atividade física F = 0,89 (p = 0,4451) | Rejeitada |

**Cuidado com as palavras:** diga "associado a", "acompanha" ou "corresponde a". Evite "o café reduz" e "o café causa". Se o professor notar a palavra "efeito" no notebook, explique que é efeito no sentido estatístico (coeficiente da regressão), não causal.

**Perguntas prováveis**

| Pergunta | Resposta |
|---|---|
| O que é p-valor? | A probabilidade de ver um resultado tão extremo quanto o observado se não existisse associação. Quanto menor, mais difícil atribuir ao acaso. |
| Por que 0,05? | É uma convenção. Aceita-se até 5% de chance de apontar uma associação que não existe. |
| Se r = −0,19 é fraco, por que confirmaram a H1? | A hipótese era sobre a direção da associação, que é consistente: aparece em Pearson, em Spearman, na regressão com controles e em todas as faixas etárias. Deixamos claro que a intensidade é pequena. |
| Por que usar Pearson e Spearman? | Para conferir se o resultado depende de a relação ser uma reta. Como os dois coincidem, não depende. |
| O que significa "controlar" variáveis na regressão? | Estimar a associação do café com o sono comparando pessoas com a mesma idade, IMC, atividade, fumo e álcool. |
| Quando usar teste *t*, ANOVA e qui-quadrado? | Teste *t* para a média de dois grupos, ANOVA para três ou mais e qui-quadrado quando as duas variáveis são categóricas. |
| De onde vem o limite de 400 mg? | É a referência de consumo diário seguro para adultos saudáveis citada por agências de saúde. Está no `.env` como `LIMITE_CAFEINA_MG`. |
| Na H3, por que `Fair` e `Poor` têm 100% de problemas? | É uma regra do gerador sintético: todo registro com sono ruim tem problema registrado. Isso mostra que a saúde foi gerada a partir do sono, não do café. |
| A H3 prova que o café prejudica a saúde pelo sono? | Não prova causa. Mostra que, nos dados, a associação entre café e saúde desaparece quando se compara gente com o mesmo sono. |
| A H4 quer dizer que fumar não faz mal? | Não. Quer dizer que este dataset não contém esse efeito. É uma limitação dos dados sintéticos, e por isso ele não serve para estudar esses hábitos. |
| Por que quatro hipóteses, se o notebook completo tem dez? | O enunciado pede quatro. Testamos dez e escolhemos as que contam a história do trabalho; as outras ficaram no notebook completo. |
| Fizeram muitos testes. Isso não aumenta a chance de falso positivo? | Aumenta, e por isso não tiramos conclusão de um p-valor isolado. Olhamos também o tamanho da diferença. |
| O que fariam diferente com dados reais? | Buscaríamos a unidade das medidas, a origem dos ausentes, uma base legal para os dados de saúde e um desenho de estudo que permitisse discutir causa. |

**Alteração de código para treinar**

```python
# H2 com outro limite de cafeína
acima = df["Caffeine_mg"] > 300
df.groupby(acima)["Sleep_Hours"].mean().round(2)

# Teste t entre fumantes e não fumantes para outra variável
stats.ttest_ind(df.loc[df["Smoking"] == 1, "BMI"], df.loc[df["Smoking"] == 0, "BMI"])

# ANOVA do café entre níveis de estresse
stats.f_oneway(*[g["Coffee_Intake"] for _, g in df.groupby("Stress_Level", observed=True)])

# Correlação com p-valor entre outro par
stats.pearsonr(df["Coffee_Intake"], df["Heart_Rate"])
```

**Fechamento:** "Obrigado. Estamos à disposição para perguntas."

---

## 4. Plano de ensaio (29/11)

1. **Notebook:** rodar Restart & Run All no computador que será usado na apresentação e confirmar que o `.env` existe.
2. **Leitura individual (antes do ensaio):** seção 2 inteira e o próprio bloco.
3. **Primeira rodada, cronometrada:** cada um apresenta o bloco com os slides. Anotar quem passou do tempo.
4. **Segunda rodada, perguntas:** quem acabou de apresentar responde a três perguntas do próprio bloco, feitas pelos colegas, e a uma da seção 2.7.
5. **Terceira rodada, código:** cada um faz uma das alterações indicadas no próprio bloco, em célula nova, e explica o resultado.
6. **Troca de blocos:** cada um explica em uma frase o resultado principal do bloco de outro colega. O professor pode perguntar fora da ordem.

**Se der branco:** leia o que está no slide, diga o número principal e passe a palavra. **Se não souber a resposta:** diga o que sabe e peça complemento a um colega pelo nome.

---

## 5. Pendência: hipóteses dos slides × hipóteses do notebook v1

Os slides em `apresentacao/apresentacao_coffee_health.html` foram montados antes do notebook v1 e trazem quatro hipóteses do notebook completo. O notebook v1 e o documento impresso trazem outras quatro. Só a dos 400 mg coincide.

| Slides | Notebook v1 e documento impresso |
|---|---|
| Mais café está associado a mais estresse | H1 — Mais café reduz a duração do sono |
| Ultrapassar 400 mg de cafeína marca uma piora clara | H2 — Ultrapassar 400 mg de cafeína marca uma piora clara |
| Após os 50 anos, o risco de problemas de saúde dispara | H3 — O café afeta a saúde apenas indiretamente, via sono |
| O perfil demográfico explica as diferenças de consumo | H4 — Tabagismo, álcool e atividade física influenciam a saúde |

O bloco 5 deste roteiro segue o notebook v1 e o documento. O grupo precisa escolher:

- **Atualizar os slides** para H1 a H4 do v1, se o arquivo entregue no Classroom ainda puder ser o mesmo da apresentação; ou
- **Manter os slides** e apresentar as hipóteses deles. Nesse caso, use o resumo abaixo, tirado de `notebooks/analise_coffee_health.ipynb` (H3, H5, H7 e H10), e avise que o documento impresso detalha outras quatro.

| Hipótese dos slides | Resultado | Veredito |
|---|---|---|
| Mais café, mais estresse | Consumo médio de 2,37 (`Low`), 2,76 (`Medium`) e 2,98 (`High`); ANOVA com F = 117,09 e p < 0,001. Ressalva: `Stress_Level` repete a informação de `Sleep_Quality`. | Confirmada, com ressalva |
| Limite de 400 mg | Igual à H2 do v1. | Parcialmente confirmada |
| Após os 50 anos | Até 50 anos, 34,55% têm problema registrado; a partir de 51, 100%. Idade média de 36,62 (`Mild`), 48,09 (`Moderate`) e 56,59 (`Severe`). | Confirmada: regra rígida do gerador |
| Perfil demográfico | Médias quase iguais entre países (p = 0,6894), gêneros (p = 0,6916) e ocupações (p = 0,8016). | Rejeitada |
