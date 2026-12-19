# skill-sbc-check-paper

**Uma *skill* para o Claude revisar textos de pesquisa em computação no padrão da Sociedade Brasileira de Computação (SBC).**

Ela revisa artigos, revisões sistemáticas, *surveys*, pré-projetos e dissertações em LaTeX ou Markdown, em português ou inglês. O resultado é uma revisão organizada em camadas: coerência do argumento, coesão do texto, correção gramatical e conformidade com o modelo e a chamada do evento ou periódico.

A skill se chama `pesquisa-sbc`. Ela traz um verificador automático (`checar_texto.py`), que também funciona sozinho no terminal, sem o Claude.

---

## Sumário

1. [O que a skill faz](#1-o-que-a-skill-faz)
2. [Requisitos](#2-requisitos)
3. [Instalação](#3-instalação)
4. [Como usar](#4-como-usar)
5. [O verificador automático](#5-o-verificador-automático)
6. [Estrutura do repositório](#6-estrutura-do-repositório)
7. [Como a skill funciona por dentro](#7-como-a-skill-funciona-por-dentro)
8. [Como personalizar](#8-como-personalizar)
9. [Limites e boas práticas](#9-limites-e-boas-práticas)
10. [Como contribuir](#10-como-contribuir)
11. [Licença](#11-licença)

---

## 1. O que a skill faz

### Três modos de revisão

A skill escolhe o modo pelo seu pedido e por quem escreveu o texto. Na dúvida, usa o menos invasivo.

| Modo | Quando é usado | O que você recebe |
|---|---|---|
| **A — "só as palavras"** | Texto escrito por você: "corrija este parágrafo" | O texto com ortografia, crase, concordância, regência e pontuação corrigidas, **sem reescrever as frases**, e a lista `antes → depois`. Sugestões de conteúdo vêm separadas. |
| **B — revisão completa** | "Revise", "melhore", "está coerente?", "deixe bem ajustado" | Um relatório em camadas, com o local de cada problema (`arquivo:linha`), a gravidade e uma sugestão. O arquivo só é alterado se você pedir. |
| **C — prontidão para submissão** | "Está pronto para submeter?" | A lista de conformidade do veículo e o que ainda falta. A skill não declara "pronto" enquanto houver validação humana pendente. |

### As camadas da revisão

A revisão vai do problema mais caro de corrigir ao mais barato. Não adianta polir a vírgula de um parágrafo que vai sair.

1. **Coerência global:** o título, o resumo, a introdução e a conclusão contam a mesma história? Toda contribuição prometida tem um resultado? Cada questão de pesquisa tem resposta? Os números batem entre o resumo, o texto e as tabelas?
2. **Coesão e estrutura:** os parágrafos têm frase-tópico? Os pronomes têm referente claro? O mesmo conceito tem sempre o mesmo nome? A voz é uma só, impessoal ou "nós"?
3. **Correção:** ortografia, crase, concordância, regência e pontuação. Em inglês, falsos cognatos comuns entre brasileiros (*actually*, *eventually*, *pretend*).
4. **Conformidade com o veículo:** modelo da SBC, citação com `sbc.bst`, declaração de uso de IA, disponibilidade de artefatos, anonimato e limite de páginas, sempre conferido na chamada atual.

### Tipos de texto

| Texto | O que a skill confere a mais |
|---|---|
| Artigo de evento ou periódico da SBC (SBRC, SBSeg, WRNP, JISA, JBCS…) | Modelo `sbc-template`, `\cite` no `sbc.bst`, declaração de IA exigida pelo Código de Conduta da SBC, seção de artefatos, lista de submissão |
| Revisão sistemática, mapeamento, *survey* | PRISMA 2020, SEGRESS, Kitchenham; fluxograma que soma; concordância entre revisores relatada com honestidade; ameaças à validade |
| Pré-projeto, projeto de pesquisa, dissertação | Regras do edital, alinhamento entre problema, objetivos e método, ABNT, limite de referências |

---

## 2. Requisitos

- **Claude Code** (no terminal, no VS Code, no JetBrains ou no aplicativo de desktop), ou outro ambiente que carregue *Agent Skills*.
- **Python 3.9 ou mais novo**, para o verificador. Ele usa só a biblioteca padrão, então não há nada para instalar com `pip`.
- **Opcional:** uma distribuição LaTeX (`tectonic` ou `latexmk`), se você quiser que o Claude recompile o PDF depois das correções.

---

## 3. Instalação

### Para usar em todos os seus projetos (recomendado)

```bash
git clone https://github.com/santosrailson/skill-sbc-check-paper.git
cp -r skill-sbc-check-paper/pesquisa-sbc ~/.claude/skills/
```

A pasta final tem de ser `~/.claude/skills/pesquisa-sbc/SKILL.md`.

### Para usar só em um projeto

Na raiz do projeto:

```bash
mkdir -p .claude/skills
cp -r /caminho/para/skill-sbc-check-paper/pesquisa-sbc .claude/skills/
```

Se a pasta `.claude/skills/` estiver no Git, quem clonar o projeto recebe a skill junto.

### Como atualizar

```bash
cd skill-sbc-check-paper
git pull
cp -r pesquisa-sbc ~/.claude/skills/
```

### Como conferir se funcionou

Abra uma nova sessão do Claude Code e digite `/pesquisa-sbc`. A skill também aparece na lista de skills disponíveis e é chamada sozinha quando você pede para revisar um texto científico.

---

## 4. Como usar

Você não precisa citar a skill pelo nome: basta pedir a revisão. Alguns exemplos:

**Modo A — corrigir só as palavras**
> Corrija este parágrafo do meu pré-projeto sem mudar as minhas frases: "Os dispostivos IoT que haviam na rede…"

**Modo B — revisão completa**
> Revise o artigo `artigo-sbrc/artigo.tex` com foco em coerência e coesão.

> A Seção 3 da minha revisão sistemática está coerente com as questões de pesquisa?

**Modo C — prontidão**
> O artigo está pronto para submeter ao SBRC? Confira o modelo e a chamada.

**Chamando pelo nome**
> /pesquisa-sbc revise rsl.tex e rsl-en.tex

### Como é o relatório (modo B)

```markdown
# Revisão — artigo.tex (artigo de evento, português, SBRC)

## Visão geral
Estado do texto e as três prioridades.

## 1. Coerência global
| # | Onde | Problema | Por que importa | Sugestão |

## 2. Coesão e estrutura
## 3. Correção            (lista antes → depois)
## 4. Conformidade com o veículo
## 5. Checagem mecânica   (o que o script achou e o que era falso alerta)
## Perguntas para o autor
```

Cada achado tem uma gravidade:
- **Alta:** um avaliador rejeitaria ou o leitor seria enganado (contradição, número errado, afirmação sem prova, regra da chamada violada);
- **Média:** prejudica a leitura ou a credibilidade;
- **Baixa:** polimento.

Depois do relatório, você escolhe o que aplicar. Exemplo: "aplique as correções de palavras e termos".

---

## 5. O verificador automático

O script `pesquisa-sbc/scripts/checar_texto.py` encontra o que não depende de leitura atenta. A skill roda o script antes de ler o texto, mas você também pode usá-lo sozinho, por exemplo antes de mandar o texto ao orientador.

### O que ele procura

| Categoria | Exemplos |
|---|---|
| **Corrigir** (quase sempre é erro) | "à partir", "a medida que", "haviam muitos", "o mesmo" como pronome, "ao invés de" no sentido de substituição, palavra repetida ("de de"), `\citet`/`\citep` num documento com `sbc.bst` |
| **Verificar** (depende do contexto) | palavras que pedem prova ("garante", "robusto", "eficiente", "sempre"), siglas sem definição antes do primeiro uso, termos que variam ao longo do texto, "??" de referência quebrada, blocos de roteiro esquecidos, TODO |
| **Estilo** (sugestão) | frases com mais de 45 palavras, parágrafos com mais de 220 palavras, termo em inglês sem itálico, espaço antes de pontuação |

Ele ignora comentários, o preâmbulo, figuras, tabelas, equações e código, e reconhece siglas definidas no formato "Nome por Extenso (SIG)", "(Nome por Extenso, SIG)" ou numa lista de abreviações.

### Como rodar

```bash
python3 pesquisa-sbc/scripts/checar_texto.py artigo.tex
```

Experimente com o arquivo de exemplo deste repositório:

```bash
python3 pesquisa-sbc/scripts/checar_texto.py exemplos/texto-com-erros.tex \
  --termos exemplos/termos.txt --ingles exemplos/ingles.txt
```

Saída (resumida):

```text
## Corrigir (7)
- exemplos/texto-com-erros.tex:10 `\citet` não existe no sbc.bst; use `\cite{}` …
- exemplos/texto-com-erros.tex:7 "À partir": a partir (sem crase)
- exemplos/texto-com-erros.tex:8 "a medida que": à medida que (com crase)
- exemplos/texto-com-erros.tex:8 "e o mesmo apresentou": "o mesmo" como pronome …
- exemplos/texto-com-erros.tex:9 "Haviam muitos": "haver" no sentido de existir …
- exemplos/texto-com-erros.tex:9 palavra repetida: "de de"
- exemplos/texto-com-erros.tex:10 "ao invés de": … para substituição use "em vez de"

## Verificar (4)
- exemplos/texto-com-erros.tex:11 "??" (referência quebrada ou dúvida)
- exemplos/texto-com-erros.tex:7 palavra que pede prova: "garante" …
- exemplos/texto-com-erros.tex:11 sigla "OUI" sem definição antes do primeiro uso …
- exemplos/texto-com-erros.tex:9 termo "controlador" aparece 1x; o preferido é "controladora" …

## Estilo (1)
- exemplos/texto-com-erros.tex:10 termo em inglês "lease" sem itálico
```

### Opções

| Opção | Para que serve |
|---|---|
| `--idioma pt` ou `--idioma en` | Força o idioma. Sem a opção, o script detecta sozinho. |
| `--termos ARQUIVO` | Lista de termos fixos: avisa quando o texto usa uma variante. |
| `--ingles ARQUIVO` | Termos em inglês que devem aparecer em itálico (só em texto em português). |
| `--max-frase N` | Limite de palavras por frase (padrão: 45). |
| `--max-paragrafo N` | Limite de palavras por parágrafo (padrão: 220). |
| `--sem-siglas` | Desliga a checagem de siglas. |
| `--saida relatorio.md` | Grava o relatório num arquivo em vez de mostrar na tela. |

Você pode passar vários arquivos de uma vez, por exemplo o capítulo e a versão em inglês. A checagem de termos é feita no conjunto.

### Formato dos arquivos auxiliares

`termos.txt`: um grupo por linha, com o termo preferido primeiro e as variantes separadas por `|`.

```text
controladora | controlador | controller
clone sequencial | clonagem sequencial
```

`ingles.txt`: um termo por linha.

```text
lease
switch
fingerprinting
```

Linhas que começam com `#` são comentários.

> **Atenção:** o script dá falsos alertas. Uma sigla pode ser nome próprio, e uma frase longa pode ser uma lista de citações. Leia a lista como "pontos a conferir", não como sentença. No modo B, a skill filtra os falsos alertas e diz quantos descartou.

---

## 6. Estrutura do repositório

```text
skill-sbc-check-paper/
├── README.md                    este arquivo
├── LICENSE                      licença MIT
├── pesquisa-sbc/                a skill (é esta pasta que vai para ~/.claude/skills/)
│   ├── SKILL.md                 instruções principais: modos, procedimento, relatório, integridade
│   ├── references/
│   │   ├── escrita.md           coerência, coesão, correção em PT e EN, palavras que pedem prova
│   │   ├── sbc.md               modelo SBC, sbc.bst, declaração de IA, artefatos, lista de submissão
│   │   ├── rsl.md               PRISMA 2020, SEGRESS, Kitchenham, ameaças à validade
│   │   └── projeto.md           pré-projeto, projeto, dissertação, edital, ABNT
│   └── scripts/
│       └── checar_texto.py      verificador automático (Python, só biblioteca padrão)
└── exemplos/
    ├── texto-com-erros.tex      texto com erros de propósito, para testar o verificador
    ├── termos.txt               exemplo de lista de termos fixos
    └── ingles.txt               exemplo de lista de termos em inglês
```

---

## 7. Como a skill funciona por dentro

As *skills* do Claude carregam informação em três níveis, para não gastar contexto à toa:

1. **Descrição** (no topo do `SKILL.md`): fica sempre visível para o Claude e diz quando usar a skill.
2. **Corpo do `SKILL.md`:** carregado quando a skill é acionada. Define os modos, o procedimento em seis passos e o formato do relatório.
3. **Referências e script:** lidos só quando necessários. Um pré-projeto carrega `projeto.md`, e uma revisão sistemática carrega `rsl.md`. O script roda sem que o código entre no contexto.

O procedimento de uma revisão completa:

1. roda o verificador automático;
2. lê o texto inteiro, porque coerência e coesão só aparecem na leitura corrida;
3. lê a referência do tipo de texto;
4. cruza resumo × corpo × conclusão, promessas × resultados e questões × respostas;
5. confere se cada citação sustenta a frase em que está, sem nunca inventar referência ou DOI;
6. escreve o relatório e, se você pedir, aplica as mudanças e recompila o PDF.

---

## 8. Como personalizar

- **Regras de um evento ou periódico:** acrescente uma seção em `pesquisa-sbc/references/sbc.md`, com o modelo, os limites, as declarações e o link da chamada.
- **Erros frequentes do seu grupo:** acrescente pares `(padrão, sugestão)` à lista `ERROS_PT` ou `ERROS_EN` em `checar_texto.py`. Prefira padrões de alta precisão: um padrão que dispara à toa faz o leitor ignorar a lista inteira.
- **Siglas comuns da sua área:** acrescente-as a `SIGLAS_COMUNS` no script, para que não sejam cobradas.
- **Vocabulário fixo de um projeto:** mantenha um `termos.txt` no projeto e peça à skill que o use.

Depois de mudar a skill, copie de novo a pasta `pesquisa-sbc` para `~/.claude/skills/`.

---

## 9. Limites e boas práticas

- **A skill não substitui o orientador nem os avaliadores.** Ela aponta problemas e sugere; as decisões de conteúdo são suas.
- **Limites e prazos mudam a cada edição.** A skill é instruída a conferir a chamada atual antes de afirmar um limite de páginas. Confira você também.
- **Seu texto continua seu.** No modo A, a skill não reescreve frases. Use esse modo para acompanhar a reescrita de um texto na sua própria voz.
- **Uso de IA precisa ser declarado.** O Código de Conduta da SBC exige declarar no artigo as ferramentas de IA generativa e onde foram usadas. Se a revisão mudar o papel da IA no texto, atualize a declaração.
- **A skill não ajuda a burlar detectores de IA.** O caminho honesto é declarar o uso e reescrever com as próprias palavras.
- **Números e dados não são alterados para "melhorar" o texto.** Uma divergência de número vira achado, para o autor resolver na fonte dos dados.

---

## 10. Como contribuir

Sugestões, correções e novas regras são bem-vindas:

1. abra uma *issue* descrevendo o problema ou a regra, de preferência com um trecho de exemplo;
2. ou faça um *fork*, altere os arquivos e abra um *pull request*.

Se a contribuição mexer no verificador, rode-o no exemplo antes de enviar e confira que nenhum "Corrigir" novo aparece em texto correto:

```bash
python3 pesquisa-sbc/scripts/checar_texto.py exemplos/texto-com-erros.tex \
  --termos exemplos/termos.txt --ingles exemplos/ingles.txt
```

---

## 11. Licença

Distribuída sob a [licença MIT](LICENSE). Você pode usar, copiar, modificar e redistribuir a skill, inclusive em projetos próprios, desde que mantenha o aviso de direitos autorais e a licença. A skill é fornecida "como está", sem garantias.
