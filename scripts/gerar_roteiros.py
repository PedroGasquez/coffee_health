"""Gera o roteiro individual de cada integrante para a apresentação presencial.

Uso, a partir da raiz do repositório:

    python scripts/gerar_roteiros.py          # gera as páginas interativas (.html)
    python scripts/gerar_roteiros.py --pdf    # gera também a versão para imprimir (.pdf)

A fonte é apresentacao/roteiro_apresentacao.md: a tabela da seção 1 (distribuição), a
seção 2 (conhecimento comum) e uma subseção da seção 3 para cada integrante. Para mudar
uma fala, uma pergunta ou um tempo, edite o Markdown e rode o script de novo.

A opção --pdf imprime cada página com um navegador baseado em Chromium (Edge ou Chrome)
em modo headless. Os parâmetros ficam no .env (veja .env.example); o valor ao lado de
cada variável só é usado quando o .env não existe.
"""

import html
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

import mistune

try:
    from dotenv import load_dotenv
except ImportError:  # o .env é opcional: sem python-dotenv valem os padrões abaixo
    load_dotenv = None

RAIZ = Path(__file__).resolve().parent.parent
if load_dotenv:
    load_dotenv(RAIZ / ".env")

ARQUIVO_ROTEIRO = RAIZ / "apresentacao" / "roteiro_apresentacao.md"
PASTA_SAIDA = RAIZ / "apresentacao" / "roteiros"
MODELO_ROTEIRO = Path(__file__).with_name("modelo_roteiro.html")
MODELO_INDICE = Path(__file__).with_name("modelo_indice_roteiros.html")

# Ritmo máximo confortável de fala; acima dele o script avisa que a fala não cabe no tempo
PALAVRAS_POR_MINUTO = int(os.getenv("ROTEIRO_PALAVRAS_POR_MINUTO", "140"))
# Palavras de cada parágrafo que continuam visíveis no modo memória
PALAVRAS_DEIXA = int(os.getenv("ROTEIRO_PALAVRAS_DEIXA", "5"))
# Fração do tempo a partir da qual o cronômetro entra em atenção
LIMIAR_ATENCAO = float(os.getenv("ROTEIRO_LIMIAR_ATENCAO", "0.85"))
# Segundos de atraso tolerados em um parágrafo antes do aviso de ritmo
TOLERANCIA_RITMO_S = float(os.getenv("ROTEIRO_TOLERANCIA_RITMO_S", "5"))
# Intervalo de atualização do cronômetro, em milissegundos
INTERVALO_RELOGIO_MS = int(os.getenv("ROTEIRO_INTERVALO_RELOGIO_MS", "250"))
# Tempo máximo de espera pela impressão de cada PDF, em segundos
TEMPO_LIMITE_PDF_S = int(os.getenv("ROTEIRO_TEMPO_LIMITE_PDF_S", "90"))
# Caminho do navegador usado no --pdf; vazio para procurar Edge ou Chrome automaticamente
NAVEGADOR = os.getenv("ROTEIRO_NAVEGADOR", "")

SEGUNDOS_POR_MINUTO = 60
NAVEGADORES_CONHECIDOS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "msedge",
    "google-chrome",
    "chromium",
    "chromium-browser",
]
SUBSECOES = [
    "O que você apresenta",
    "O que estudar no notebook",
    "Conceitos do seu bloco",
    "Fala sugerida",
    "Números-chave",
    "Perguntas prováveis",
    "Código para treinar",
    "Passagem",
]
CHECKLIST = [
    "Li a aba “Todos precisam saber” inteira.",
    "Rodei no notebook as células do meu bloco: {notebook}.",
    "Ensaiei a fala em voz alta e fiquei dentro de {tempo}.",
    "Respondi sem olhar a todas as perguntas do meu bloco.",
    "Fiz uma alteração de código em célula nova e expliquei o resultado.",
    "Sei dizer a minha passagem de cor.",
]

markdown = mistune.create_markdown(plugins=["table", "strikethrough"])


def bloco_html(texto):
    """Converte um trecho de Markdown em HTML, com tabelas roláveis e botão de copiar no código."""
    saida = markdown(texto.strip())
    saida = saida.replace("<table>", '<div class="tabela"><table>').replace("</table>", "</table></div>")
    saida = saida.replace(
        "<pre>", '<div class="bloco-codigo"><button class="copiar so-tela" type="button">Copiar</button><pre>'
    )
    return saida.replace("</pre>", "</pre></div>")


def linha_html(texto):
    """Converte uma linha de Markdown (negrito, código) em HTML, sem o parágrafo em volta."""
    saida = markdown(texto.strip()).strip()
    if saida.startswith("<p>") and saida.endswith("</p>") and saida.count("<p>") == 1:
        saida = saida[3:-4]
    return saida


def linhas_da_tabela(texto):
    """Devolve as linhas de dados da primeira tabela Markdown do texto, cada uma como lista de células."""
    linhas = [linha for linha in texto.splitlines() if linha.startswith("|")]
    return [[celula.strip() for celula in linha.strip("|").split("|")] for linha in linhas[2:]]


def segundos(tempo):
    """Converte '1 min 30' ou '2 min' em segundos."""
    partes = re.fullmatch(r"(\d+) min(?: (\d+))?", tempo.strip())
    if not partes:
        raise ValueError(f"Tempo fora do padrão 'N min' ou 'N min SS': {tempo!r}")
    return int(partes.group(1)) * SEGUNDOS_POR_MINUTO + int(partes.group(2) or 0)


def relogio(total_segundos):
    """Formata segundos como m:ss."""
    return f"{total_segundos // SEGUNDOS_POR_MINUTO}:{total_segundos % SEGUNDOS_POR_MINUTO:02d}"


def por_extenso(total_segundos):
    """Formata segundos como 'N min' ou 'N min SS'."""
    minutos, resto = divmod(total_segundos, SEGUNDOS_POR_MINUTO)
    return f"{minutos} min {resto:02d}" if resto else f"{minutos} min"


def slug(texto):
    """Nome de arquivo sem acentos, em minúsculas e com sublinhado no lugar dos espaços."""
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "_", sem_acento.lower()).strip("_")


def maiuscula_inicial(texto):
    return texto[:1].upper() + texto[1:]


def contar_palavras(texto):
    return len(re.findall(r"\w+", texto.replace("`", "")))


def ler_roteiro():
    """Lê o Markdown e devolve (integrantes, seções do conhecimento comum)."""
    texto = ARQUIVO_ROTEIRO.read_text(encoding="utf-8").replace("\r\n", "\n")
    parte1, resto = texto.split("\n## 2. ", 1)
    parte2, resto = resto.split("\n## 3. ", 1)
    parte3 = resto.split("\n## 4. ", 1)[0]

    integrantes = []
    for linha in linhas_da_tabela(parte1[parte1.index("## 1. ") :]):
        ordem, nome, apelido, bloco, notebook, slides, tempo, termina, _ = linha
        integrantes.append({
            "ordem": int(ordem),
            "nome": nome,
            "apelido": apelido,
            "slug": slug(apelido),
            "bloco": bloco,
            "notebook": notebook,
            "slides": [titulo.strip().strip('"') for titulo in slides.split(" · ")],
            "tempo": segundos(tempo),
            "fim": sum(int(parte) * peso for parte, peso in zip(termina.split(":"), (SEGUNDOS_POR_MINUTO, 1))),
        })

    secoes = re.split(r"(?m)^### 3\.\d+ ", parte3)[1:]
    if len(secoes) != len(integrantes):
        raise ValueError("A seção 3 precisa ter uma subseção para cada linha da tabela da seção 1.")
    for integrante, secao in zip(integrantes, secoes):
        secao = secao.split("\n---\n")[0]
        if not secao.startswith(integrante["nome"]):
            raise ValueError(f"A subseção de {integrante['nome']} está fora da ordem da tabela.")
        partes = re.split(r"(?m)^#### (.+)$", secao)[1:]
        subsecoes = {titulo.strip(): corpo.strip() for titulo, corpo in zip(partes[::2], partes[1::2])}
        for esperado in SUBSECOES:
            achado = [titulo for titulo in subsecoes if titulo.startswith(esperado)]
            if len(achado) != 1:
                raise ValueError(f"{integrante['nome']}: falta a subseção '#### {esperado}'.")
            integrante[esperado] = subsecoes[achado[0]]

    comum = re.split(r"(?m)^### (2\.\d+ .+)$", parte2)[1:]
    return integrantes, list(zip(comum[::2], comum[1::2]))


def paragrafos_da_fala(fala):
    """Tira a marcação de citação e as aspas e devolve os parágrafos da fala."""
    texto = "\n".join(re.sub(r"^> ?", "", linha) for linha in fala.splitlines())
    return [paragrafo.strip().strip('"') for paragrafo in texto.split("\n\n") if paragrafo.strip()]


def fala_html(paragrafos, tempo):
    """Cada parágrafo vira um item com a deixa (primeiras palavras) separada do restante."""
    total = sum(contar_palavras(paragrafo) for paragrafo in paragrafos)
    itens = []
    for numero, paragrafo in enumerate(paragrafos, start=1):
        palavras = paragrafo.split(" ")
        deixa, restante = " ".join(palavras[:PALAVRAS_DEIXA]), " ".join(palavras[PALAVRAS_DEIXA:])
        duracao = round(tempo * contar_palavras(paragrafo) / total)
        itens.append(
            f'<li><span class="meta">Parágrafo {numero} · cerca de {duracao} s</span>'
            f'<span class="deixa">{linha_html(deixa)}</span>'
            f'<span class="resto"> {linha_html(restante)}</span></li>'
        )
    return "".join(itens)


def cartas(integrante, comum):
    """Monta os três baralhos: perguntas do bloco, perguntas comuns e números de cor."""
    perguntas_comuns = next(corpo for titulo, corpo in comum if titulo.startswith("2.7"))
    numeros = next(corpo for titulo, corpo in comum if titulo.startswith("2.5"))
    baralhos = [
        ("bloco", linhas_da_tabela(integrante["Perguntas prováveis"])),
        ("todos", linhas_da_tabela(perguntas_comuns)),
        ("numeros", [[f"Qual é o valor? <b>{item}</b>", valor] for item, valor in linhas_da_tabela(numeros)]),
    ]
    return [
        {"id": f"{baralho}-{indice}", "baralho": baralho, "p": linha_html(pergunta), "r": linha_html(resposta)}
        for baralho, linhas in baralhos
        for indice, (pergunta, resposta) in enumerate(linhas)
    ]


def comum_html(comum):
    """Cada subseção do conhecimento comum vira uma dobra que abre e fecha."""
    dobras = []
    for indice, (titulo, corpo) in enumerate(comum):
        aberto = indice == 0
        dobras.append(
            f'<div class="dobra"><button type="button" aria-expanded="{str(aberto).lower()}">{html.escape(titulo)}</button>'
            f'<div class="dobra-corpo"{"" if aberto else " hidden"}>{bloco_html(corpo)}</div></div>'
        )
    return "".join(dobras)


def preencher(modelo, valores):
    for chave, valor in valores.items():
        modelo = modelo.replace("{{" + chave + "}}", str(valor))
    sobras = re.findall(r"\{\{[A-Z_]+\}\}", modelo)
    if sobras:
        raise ValueError(f"Marcadores sem valor no modelo: {sorted(set(sobras))}")
    return modelo


def gerar_pagina(integrante, integrantes, comum):
    """Monta a página interativa de um integrante e devolve o caminho do arquivo."""
    posicao = integrantes.index(integrante)
    inicio = integrantes[posicao - 1]["fim"] if posicao else 0
    paragrafos = paragrafos_da_fala(integrante["Fala sugerida"])
    palavras = [contar_palavras(paragrafo) for paragrafo in paragrafos]
    ritmo = round(sum(palavras) / integrante["tempo"] * SEGUNDOS_POR_MINUTO)
    if ritmo > PALAVRAS_POR_MINUTO:
        print(f"  Atenção: a fala de {integrante['apelido']} exige {ritmo} palavras por minuto (limite {PALAVRAS_POR_MINUTO}).")

    tempo = por_extenso(integrante["tempo"])
    dados = {
        "slug": integrante["slug"],
        "tempo": integrante["tempo"],
        "palavras": palavras,
        "limiarAtencao": LIMIAR_ATENCAO,
        "toleranciaRitmo": TOLERANCIA_RITMO_S,
        "intervaloRelogio": INTERVALO_RELOGIO_MS,
        "cartas": cartas(integrante, comum),
    }
    pagina = preencher(MODELO_ROTEIRO.read_text(encoding="utf-8"), {
        "PRIMEIRO_NOME": html.escape(integrante["apelido"]),
        "NOME": html.escape(integrante["nome"]),
        "BLOCO": html.escape(integrante["bloco"]),
        "ORDEM": integrante["ordem"],
        "TOTAL": len(integrantes),
        "TEMPO": tempo,
        "TEMPO_RELOGIO": relogio(integrante["tempo"]),
        "INICIO": relogio(inicio),
        "FIM": relogio(integrante["fim"]),
        "ANTERIOR": html.escape(integrantes[posicao - 1]["apelido"]) if posicao else "ninguém, você abre",
        "PROXIMO": html.escape(integrantes[posicao + 1]["apelido"]) if posicao + 1 < len(integrantes) else "perguntas do professor",
        "TEMPO_TOTAL": por_extenso(integrantes[-1]["fim"]),
        "APRESENTA": bloco_html(maiuscula_inicial(integrante["O que você apresenta"])),
        "SLIDES": "".join(f"<li>{html.escape(titulo)}</li>" for titulo in integrante["slides"]),
        "NOTEBOOK": html.escape(integrante["notebook"]),
        "PASSAGEM": linha_html(integrante["Passagem"]),
        "CHECKLIST": "".join(
            f'<li><label><input type="checkbox"><span>{html.escape(item.format(notebook=integrante["notebook"], tempo=tempo))}</span></label></li>'
            for item in CHECKLIST
        ),
        "FALA": fala_html(paragrafos, integrante["tempo"]),
        "PALAVRAS": sum(palavras),
        "PPM": ritmo,
        "ESTUDAR": bloco_html(integrante["O que estudar no notebook"]),
        "CONCEITOS": bloco_html(integrante["Conceitos do seu bloco"]),
        "NUMEROS": bloco_html(integrante["Números-chave"]),
        "CODIGO": bloco_html(integrante["Código para treinar"]),
        "PERGUNTAS_TABELA": bloco_html(integrante["Perguntas prováveis"]),
        "COMUM": comum_html(comum),
        "DADOS_JSON": json.dumps(dados, ensure_ascii=False).replace("</", "<\\/"),
    })
    destino = PASTA_SAIDA / f"roteiro_{integrante['slug']}.html"
    destino.write_text(pagina, encoding="utf-8", newline="\n")
    return destino


def gerar_indice(integrantes):
    """Página de entrada com a linha do tempo e os links de cada roteiro."""
    linhas = []
    inicio = 0
    for integrante in integrantes:
        arquivo = f"roteiro_{integrante['slug']}"
        linhas.append(
            f"<tr><td>{integrante['ordem']}</td><td><b>{html.escape(integrante['nome'])}</b><br>"
            f"<span>{html.escape(integrante['bloco'])}</span></td>"
            f"<td>{relogio(inicio)} a {relogio(integrante['fim'])}<br><span>{por_extenso(integrante['tempo'])}</span></td>"
            f'<td><a href="{arquivo}.html">Roteiro interativo</a><br><a href="{arquivo}.pdf">PDF para imprimir</a></td></tr>'
        )
        inicio = integrante["fim"]
    pagina = preencher(MODELO_INDICE.read_text(encoding="utf-8"), {
        "LINHAS": "".join(linhas),
        "TEMPO_TOTAL": por_extenso(integrantes[-1]["fim"]),
    })
    destino = PASTA_SAIDA / "index.html"
    destino.write_text(pagina, encoding="utf-8", newline="\n")
    return destino


def achar_navegador():
    candidatos = [NAVEGADOR] if NAVEGADOR else NAVEGADORES_CONHECIDOS
    for candidato in candidatos:
        caminho = candidato if Path(candidato).is_file() else shutil.which(candidato)
        if caminho:
            return caminho
    raise FileNotFoundError("Nenhum navegador Chromium encontrado. Informe o caminho em ROTEIRO_NAVEGADOR no .env.")


def exportar_pdf(pagina, navegador):
    """Imprime a página em PDF; o CSS de impressão abre todas as abas e esconde os controles."""
    destino = pagina.with_suffix(".pdf")
    destino.unlink(missing_ok=True)
    subprocess.run(
        [navegador, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={destino}", pagina.as_uri()],
        check=True,
        timeout=TEMPO_LIMITE_PDF_S,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    if not destino.exists():
        raise RuntimeError(f"O navegador não gerou {destino.name}.")
    return destino


def main():
    integrantes, comum = ler_roteiro()
    PASTA_SAIDA.mkdir(parents=True, exist_ok=True)
    navegador = achar_navegador() if "--pdf" in sys.argv else None

    for integrante in integrantes:
        pagina = gerar_pagina(integrante, integrantes, comum)
        print(f"Roteiro gerado: {pagina}")
        if navegador:
            print(f"PDF gerado: {exportar_pdf(pagina, navegador)}")
    print(f"Índice gerado: {gerar_indice(integrantes)}")
    print(f"Tempo total da apresentação: {por_extenso(integrantes[-1]['fim'])}")


if __name__ == "__main__":
    main()
