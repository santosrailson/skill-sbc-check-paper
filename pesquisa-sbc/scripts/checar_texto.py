#!/usr/bin/env python3
"""Checagem mecânica de textos de pesquisa em LaTeX ou Markdown.

Aponta o que dá para achar sem ler o texto com atenção: palavras que pedem
prova, siglas sem definição, frases e parágrafos longos, palavras repetidas,
erros frequentes do português, comandos de citação incompatíveis com o
sbc.bst, variantes de um mesmo termo e marcas de texto pendente.

Não corrige nada. A saída é uma lista para conferir: muitos achados são
"verificar", não erro, e a leitura humana decide.

Uso:
  python3 checar_texto.py arquivo.tex [outro.tex ...]
        [--idioma pt|en] [--termos termos.txt] [--ingles ingles.txt]
        [--max-frase 45] [--max-paragrafo 220] [--saida relatorio.md]

termos.txt: um grupo por linha, variantes separadas por "|", o termo
preferido primeiro. Ex.: "controladora | controlador | controller".
ingles.txt: um termo em inglês por linha que deve aparecer em itálico.
"""
import argparse
import re
import sys
from collections import OrderedDict, defaultdict

# ---------------------------------------------------------------- listas

PROVA = {
    'pt': ['garante', 'garantem', 'garantir', 'garantia de', 'prova que',
           'comprova', 'robusto', 'robusta', 'eficiente', 'eficientes',
           'superior', 'superiores', 'totalmente', 'completamente',
           'sempre', 'nunca', 'ótimo', 'ótima', 'inovador', 'inovadora',
           'revolucionário', 'perfeitamente', 'sem dúvida', 'claramente',
           'obviamente', 'evidentemente', 'significativamente',
           'altamente', 'extremamente', 'mundo real', 'ambiente real',
           'switch real'],
    'en': ['guarantee', 'guarantees', 'ensures', 'proves', 'robust',
           'efficient', 'superior', 'fully', 'completely', 'always',
           'never', 'optimal', 'novel', 'innovative', 'revolutionary',
           'perfectly', 'clearly', 'obviously', 'significantly',
           'highly', 'extremely', 'real-world', 'real world',
           'state-of-the-art', 'seamless', 'seamlessly'],
}
# "significativamente" só é aceitável com teste estatístico; por isso entra.

# Padrões do português de alta precisão: (regex, sugestão)
ERROS_PT = [
    (r'\bà partir\b', 'a partir (sem crase)'),
    (r'\bà nível\b|\ba nível de\b', 'evite "a nível de"; use "no nível de" ou "em"'),
    (r'\bà (ser|ter|fazer|partir|seguir|dizer|realizar|considerar|utilizar|usar)\b',
     'sem crase antes de verbo'),
    (r'\bà (este|esse|esta|essa|isso|isto|aquilo|ele|ela|eles|elas|cada|uma|um)\b',
     'sem crase antes de pronome, artigo indefinido ou "cada"'),
    (r'\ba medida que\b', 'à medida que (com crase)'),
    (r'\bafim de\b', 'a fim de'),
    (r'\bhaja visto\b', 'haja vista'),
    (r'\bpor quê\b(?=\s+\w)', 'por que (no meio da frase, sem acento)'),
    (r'\bmenas\b', 'menos'),
    (r'\bmais (bom|ruim)\b', 'melhor / pior'),
    (r'\bse quer\b', 'sequer (se for "nem mesmo")'),
    (r'\bderrepente\b', 'de repente'),
    (r'\bconcerteza\b', 'com certeza'),
    (r'\bmeio\s+(cansada|preocupada|confusa)s?\b', '"meio" é invariável (advérbio)'),
    (r'\bhaviam\s+(muitos|vários|poucos|diversos|casos|estudos|trabalhos)\b',
     '"haver" no sentido de existir não vai para o plural (havia)'),
    (r'\bfazem\s+\w+\s+anos\b', '"fazer" de tempo decorrido fica no singular (faz)'),
    (r'(,|\be|\bque)\s+(o|a|os|as)\s+mesm[oa]s?\s+(é|são|foi|foram|será|serão|tem|têm|\w+(ou|aram|eram|iram|ava|avam|ia|iam|a|am|e|em))\b',
     '"o mesmo" como pronome: troque por "ele", "ela" ou repita o nome'),
    (r'\bonde\s+(o autor|os autores|se propõe|é proposto|foi proposto)\b',
     '"onde" só para lugar; considere "em que" ou "no qual"'),
    (r'\bvem a ser\b', 'expressão vaga; prefira "é"'),
    (r'\bvisando\b', 'gerundismo frequente; considere "para"'),
    (r'\bvai estar\s+\w+ndo\b|\bvamos estar\s+\w+ndo\b', 'gerundismo; use o futuro simples'),
    (r'\bao invés de\b', '"ao invés de" = ao contrário de; para substituição use "em vez de"'),
]

ERROS_EN = [
    (r'\bit\'s\b', 'its / it is (avoid contractions in papers)'),
    (r'\b(don|doesn|isn|aren|can|won|didn)\'t\b', 'avoid contractions in papers'),
    (r'\bin order to\b', 'usually just "to"'),
    (r'\bdue to the fact that\b', '"because"'),
    (r'\bcomprised of\b', '"composed of" or "comprises"'),
    (r'\bless (studies|papers|devices|works|attacks)\b', '"fewer" with countable nouns'),
    (r'\bthe the\b', 'repeated article'),
]

# Siglas que dispensam definição no contexto de redes e computação.
SIGLAS_COMUNS = set('''
VLAN VLANS MAC IP IPV4 IPV6 TCP UDP DHCP DNS HTTP HTTPS TLS SSL API APIS
CPU GPU RAM USB PDF XML JSON HTML URL DOI ISBN ISSN IEEE ACM IETF RFC
SBC SBRC JISA LAN WAN WLAN WIFI LTE NAT VPN SSH SNMP ARP ICMP BGP OSPF
P4 SDN IOT IA AI ML OS CEO PDFS UTC GMT ID IDS USA EUA BR PT EN II III IV
VI VII VIII IX XI XII XIII XIV XV XX XXI OK TV PC LLM LLMS
RADIUS EAP ASIC FPGA NIC QOS CIT
'''.split())

AMBIENTES_IGNORADOS = ['verbatim', 'lstlisting', 'minted', 'tikzpicture',
                       'equation', 'equation*', 'align', 'align*',
                       'figure', 'figure*', 'table', 'table*', 'tabular',
                       'tabularx', 'thebibliography', 'comment']

PENDENCIAS = [
    (r'\bTODO\b|\bFIXME\b|\bXXX\b', 'marca TODO/FIXME/XXX'),
    (r'\?\?', '"??" (referência quebrada ou dúvida)'),
    (r'\\roteiro\{|\\begin\{orientacao\}|\\frase\{|\\evite\{|\\confira\{',
     'bloco de roteiro ou orientação ainda no texto'),
    (r'\[(citação|cite|ref|referência)\s*\]', 'citação a preencher'),
    (r'\blorem ipsum\b', 'texto provisório'),
]

# ---------------------------------------------------------------- utilidades


def tira_comentarios(linha):
    """Remove comentários LaTeX (%), respeitando \\%."""
    return re.sub(r'(?<!\\)%.*$', '', linha)


def para_texto(s):
    """Converte uma linha LaTeX em texto corrido aproximado."""
    s = re.sub(r'\s*\\cite[a-z]*(\[[^\]]*\])*\{[^}]*\}', '[cit]', s)
    s = re.sub(r'\\(ref|eqref|autoref|cref|Cref)\{[^}]*\}', '1', s)
    s = re.sub(r'\\(label|url|href|includegraphics|input|include|'
               r'bibliography[a-z]*|nocite)'
               r'(\[[^\]]*\])*\{[^}]*\}(\{[^}]*\})?', ' ', s)
    s = re.sub(r'\\N[A-Za-z]+\{\}', '10', s)          # macros numéricas
    s = re.sub(r'\\[a-zA-Z]+\*?(\[[^\]]*\])?\{', '{', s)
    s = re.sub(r'\\[a-zA-Z]+\*?', ' ', s)
    s = re.sub(r'[{}]', '', s)
    s = re.sub(r'[$~]', ' ', s)
    s = s.replace('\\%', '%').replace('``', '"').replace("''", '"')
    return re.sub(r'\s+', ' ', s).strip()


def le_arquivo(caminho):
    """Devolve [(num_linha, texto_original, texto_limpo, em_prosa)]."""
    with open(caminho, encoding='utf-8') as f:
        linhas = f.read().split('\n')
    md = caminho.lower().endswith(('.md', '.markdown', '.txt'))
    saida = []
    pilha = []
    dentro_doc = md or not any('\\begin{document}' in l for l in linhas)
    em_codigo_md = False
    for i, bruta in enumerate(linhas, 1):
        if md:
            if bruta.strip().startswith('```'):
                em_codigo_md = not em_codigo_md
                saida.append((i, bruta, '', False))
                continue
            prosa = not em_codigo_md and not bruta.lstrip().startswith(('|', '#', '    '))
            limpa = re.sub(r'`[^`]*`|\[([^\]]*)\]\([^)]*\)', r'\1', bruta)
            saida.append((i, bruta, limpa.strip() if prosa else '', prosa))
            continue
        l = tira_comentarios(bruta)
        if '\\begin{document}' in l:
            dentro_doc = True
        for m in re.finditer(r'\\(begin|end)\{([^}]+)\}', l):
            amb = m.group(2)
            if m.group(1) == 'begin':
                pilha.append(amb)
            elif pilha and pilha[-1] == amb:
                pilha.pop()
        ignorado = any(a in AMBIENTES_IGNORADOS or a == 'orientacao' for a in pilha)
        prosa = dentro_doc and not ignorado
        saida.append((i, bruta, para_texto(l) if prosa else '', prosa))
    return saida


def paragrafos(linhas):
    """Agrupa linhas de prosa em parágrafos: [(linha_inicial, texto)]."""
    blocos, atual, inicio = [], [], None
    for n, _, limpa, prosa in linhas:
        if not prosa or not limpa or re.match(r'^(\\section|\\subsection|\\item)', limpa):
            if atual:
                blocos.append((inicio, ' '.join(atual)))
            atual, inicio = [], None
            continue
        if inicio is None:
            inicio = n
        atual.append(limpa)
    if atual:
        blocos.append((inicio, ' '.join(atual)))
    return blocos


def detecta_idioma(linhas):
    texto = ' '.join(l for _, _, l, p in linhas if p).lower()
    pt = len(re.findall(r'\b(que|não|uma|para|com|dos|das|são)\b', texto))
    en = len(re.findall(r'\b(the|and|with|that|which|are|this)\b', texto))
    return 'pt' if pt >= en else 'en'

# ---------------------------------------------------------------- checagens


class Relatorio:
    def __init__(self):
        self.itens = OrderedDict((k, []) for k in
                                 ['Corrigir', 'Verificar', 'Estilo'])

    def add(self, nivel, arquivo, linha, msg):
        self.itens[nivel].append((arquivo, linha, msg))

    def markdown(self):
        out = ['# Checagem mecânica do texto', '',
               'Lista para conferir. "Corrigir" quase sempre é erro; '
               '"Verificar" depende do contexto; "Estilo" é sugestão.', '']
        total = sum(len(v) for v in self.itens.values())
        out.append(f'Total: {total} achados.\n')
        for nivel, itens in self.itens.items():
            out.append(f'## {nivel} ({len(itens)})\n')
            if not itens:
                out.append('Nada encontrado.\n')
                continue
            for arq, lin, msg in itens:
                out.append(f'- `{arq}:{lin}` {msg}')
            out.append('')
        return '\n'.join(out)


def checa_citacoes(arq, linhas, rel):
    texto = '\n'.join(b for _, b, _, _ in linhas)
    usa_sbc = re.search(r'\\usepackage\{sbc-template\}|\\bibliographystyle\{sbc\}', texto)
    if not usa_sbc:
        return
    for n, bruta, _, _ in linhas:
        l = tira_comentarios(bruta)
        for m in re.finditer(r'\\(citet|citep|citeauthor|citeyear|parencite|textcite)\b', l):
            rel.add('Corrigir', arq, n,
                    f'`\\{m.group(1)}` não existe no sbc.bst; use `\\cite{{}}` '
                    'e, para citar pelo nome, escreva o nome antes do `\\cite`.')


def checa_pendencias(arq, linhas, rel):
    """Marcas de texto pendente. Blocos de roteiro viram um único achado."""
    roteiro = []
    dentro = False
    for n, bruta, _, _ in linhas:
        l = tira_comentarios(bruta)
        if '\\begin{document}' in l:
            dentro = True
        if not dentro and not arq.lower().endswith(('.md', '.txt')):
            continue
        if re.search(r'\\begin\{orientacao\}|\\roteiro\{', l):
            roteiro.append(n)
            continue
        for padrao, msg in PENDENCIAS[:2] + PENDENCIAS[3:]:
            flags = re.IGNORECASE if 'lorem' in padrao else 0
            if re.search(padrao, l, flags):
                rel.add('Verificar', arq, n, msg)
                break
    if roteiro:
        amostra = ', '.join(str(x) for x in roteiro[:8])
        mais = '…' if len(roteiro) > 8 else ''
        rel.add('Verificar', arq, roteiro[0],
                f'{len(roteiro)} blocos de roteiro/orientação ainda no texto '
                f'(linhas {amostra}{mais}); apague antes de submeter.')


def checa_padroes(arq, linhas, idioma, rel):
    erros = ERROS_PT if idioma == 'pt' else ERROS_EN
    for n, _, limpa, prosa in linhas:
        if not prosa or not limpa:
            continue
        vistos = set()
        for padrao, sugestao in erros:
            m = re.search(padrao, limpa, re.IGNORECASE)
            if m and m.start() not in vistos:
                vistos.add(m.start())
                rel.add('Corrigir', arq, n, f'"{m.group(0)}": {sugestao}')
        m = re.search(r'\b(\w{2,})\s+\1\b', limpa, re.IGNORECASE)
        if m and not m.group(1).isdigit() and m.group(1).lower() not in ('se', 'nos'):
            rel.add('Corrigir', arq, n, f'palavra repetida: "{m.group(0)}"')
        if re.search(r'\s[,.;:](?!\d)', limpa):
            rel.add('Estilo', arq, n, 'espaço antes de pontuação')


def checa_prova(arq, linhas, idioma, rel):
    lista = PROVA[idioma]
    padrao = re.compile(r'\b(' + '|'.join(re.escape(p) for p in lista) + r')\b',
                        re.IGNORECASE)
    for n, _, limpa, prosa in linhas:
        if not prosa:
            continue
        achados = sorted({m.group(1).lower() for m in padrao.finditer(limpa)})
        if achados:
            rel.add('Verificar', arq, n,
                    'palavra que pede prova: ' + ', '.join(f'"{a}"' for a in achados)
                    + ' — troque por número e escopo, ou mostre a evidência.')


def checa_siglas(arq, linhas, rel):
    # Lista de siglas no próprio texto ("SIG: definição; OUTRA: ...") vale
    # para o documento inteiro, mesmo que venha no fim.
    definidas = set()
    for _, bruta, limpa, _ in linhas:
        for m in re.finditer(r'(?:^|;|\\item\[?)\s*([A-Z][A-Za-z0-9]{1,8})\]?:\s+\S',
                             limpa or tira_comentarios(bruta)):
            definidas.add(m.group(1).upper())
    vistas = set()
    for n, bruta, limpa, prosa in linhas:
        if not prosa or not limpa:
            continue
        # "Nome por Extenso (SIG)" ou "(Nome por Extenso, SIG)"
        for m in re.finditer(r'[(,]\s*([A-Z][A-Za-z0-9]{1,8})s?\)', limpa):
            definidas.add(m.group(1).upper())
        # glossário/acrônimos explícitos
        for m in re.finditer(r'\\(acro|newacronym|acrodef)\{([^}]+)\}', bruta):
            definidas.add(m.group(2).upper())
        for m in re.finditer(r'\b([A-Z][A-Z0-9]{1,7})s?\b', limpa):
            sig = m.group(1)
            chave = sig.upper()
            if (chave in SIGLAS_COMUNS or chave in vistas or chave in definidas
                    or re.fullmatch(r'[IVXLC]+', sig) or sig.isdigit()
                    or re.fullmatch(r'[A-Z]{1,3}\d+[A-Z]?', sig)):
                vistas.add(chave)
                continue
            vistas.add(chave)
            # definida logo na frase: "Nome Por Extenso (SIG)"
            if re.search(r'[(,]\s*' + re.escape(sig) + r's?\)', limpa):
                continue
            rel.add('Verificar', arq, n,
                    f'sigla "{sig}" sem definição antes do primeiro uso '
                    '(ignore se for nome próprio ou sigla de uso comum).')


def checa_tamanhos(arq, linhas, max_frase, max_par, rel):
    for inicio, texto in paragrafos(linhas):
        palavras = len(texto.split())
        if palavras > max_par:
            rel.add('Estilo', arq, inicio,
                    f'parágrafo com {palavras} palavras (limite {max_par}); '
                    'veja se tem mais de uma ideia.')
        for frase in re.split(r'(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÂÊÔÃÕÇ"(])', texto):
            np = len(frase.split())
            if np > max_frase:
                trecho = ' '.join(frase.split()[:10])
                rel.add('Estilo', arq, inicio,
                        f'frase com {np} palavras (limite {max_frase}): "{trecho}…"')


def le_lista(caminho):
    if not caminho:
        return []
    with open(caminho, encoding='utf-8') as f:
        return [l.strip() for l in f if l.strip() and not l.startswith('#')]


def checa_termos(arquivos_linhas, grupos, rel):
    for grupo in grupos:
        variantes = [v.strip() for v in grupo.split('|') if v.strip()]
        if len(variantes) < 2:
            continue
        contagem = defaultdict(list)
        for arq, linhas in arquivos_linhas:
            for n, _, limpa, prosa in linhas:
                if not prosa:
                    continue
                for v in variantes:
                    for _ in re.finditer(r'\b' + re.escape(v) + r'\b', limpa, re.IGNORECASE):
                        contagem[v].append((arq, n))
        usadas = [v for v in variantes if contagem[v]]
        if len(usadas) > 1:
            pref = variantes[0]
            for v in usadas:
                if v == pref:
                    continue
                arq, n = contagem[v][0]
                rel.add('Verificar', arq, n,
                        f'termo "{v}" aparece {len(contagem[v])}x; o preferido é "{pref}" '
                        f'({len(contagem[pref])}x). Trocar de termo faz o leitor achar '
                        'que são coisas diferentes.')


def checa_italico(arq, linhas, termos, rel):
    for n, bruta, _, prosa in linhas:
        if not prosa:
            continue
        l = tira_comentarios(bruta)
        sem_italico = re.sub(r'\\(textit|emph)\{[^}]*\}', ' ', l)
        for t in termos:
            if re.search(r'(?<![\w\\{-])' + re.escape(t) + r'(?![\w}-])', sem_italico,
                         re.IGNORECASE):
                rel.add('Estilo', arq, n, f'termo em inglês "{t}" sem itálico')

# ---------------------------------------------------------------- main


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('arquivos', nargs='+')
    ap.add_argument('--idioma', choices=['pt', 'en'])
    ap.add_argument('--termos', help='arquivo com grupos de variantes de termos')
    ap.add_argument('--ingles', help='arquivo com termos em inglês que pedem itálico')
    ap.add_argument('--max-frase', type=int, default=45)
    ap.add_argument('--max-paragrafo', type=int, default=220)
    ap.add_argument('--sem-siglas', action='store_true', help='não checar siglas')
    ap.add_argument('--saida', help='grava o relatório neste arquivo .md')
    a = ap.parse_args()

    rel = Relatorio()
    todos = []
    for arq in a.arquivos:
        linhas = le_arquivo(arq)
        todos.append((arq, linhas))
        idioma = a.idioma or detecta_idioma(linhas)
        checa_citacoes(arq, linhas, rel)
        checa_pendencias(arq, linhas, rel)
        checa_padroes(arq, linhas, idioma, rel)
        checa_prova(arq, linhas, idioma, rel)
        if not a.sem_siglas:
            checa_siglas(arq, linhas, rel)
        checa_tamanhos(arq, linhas, a.max_frase, a.max_paragrafo, rel)
        if a.ingles and idioma == 'pt':
            checa_italico(arq, linhas, le_lista(a.ingles), rel)
    checa_termos(todos, le_lista(a.termos), rel)

    md = rel.markdown()
    if a.saida:
        with open(a.saida, 'w', encoding='utf-8') as f:
            f.write(md + '\n')
        print(f'Relatório gravado em {a.saida}')
    else:
        print(md)


if __name__ == '__main__':
    sys.exit(main())
