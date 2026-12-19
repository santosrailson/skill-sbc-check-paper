---
name: pesquisa-sbc
description: Revisa e aprimora textos de pesquisa acadêmica em computação, especialmente para publicações da SBC (SBRC, SBSeg, WRNP, JISA, JBCS e outros eventos e periódicos), revisões sistemáticas e surveys, pré-projetos e projetos de pós-graduação, dissertações e artigos em LaTeX ou Markdown, em português ou inglês. Entrega correção gramatical, coerência (global e entre seções), coesão (referentes, conectivos, termos fixos), alinhamento entre promessa e resultado, consistência de números e conformidade com o modelo e a chamada. Use este skill sempre que o usuário pedir para revisar, corrigir, melhorar, "deixar bem ajustado", conferir ou preparar para submissão um artigo, seção, resumo, abstract, RSL, survey, pré-projeto ou trecho de texto científico, mesmo sem citar a SBC, e também quando perguntar se o texto está coerente, coeso, claro, correto ou pronto para enviar ao orientador ou a uma chamada.
---

# Revisão de textos de pesquisa (contexto SBC)

Este skill organiza a revisão de um texto científico em camadas, do mais caro de corrigir (argumento) ao mais barato (vírgula), e define quanto o revisor pode mexer no texto. O objetivo é que o autor saia com um texto correto, coerente e defensável diante de avaliadores, sem perder a própria voz.

## 1. Antes de revisar: quatro perguntas

Responda a partir do contexto (arquivos, README, conversa). Pergunte ao usuário só o que não der para descobrir.

1. **Que texto é?** Artigo de evento, artigo de periódico, RSL/survey, pré-projeto/projeto, dissertação, resumo. Cada tipo tem uma referência própria (seção 4).
2. **Para onde vai?** Veículo e chamada (SBRC 2027, JISA, edital do programa). Limites de páginas, modelo e regras mudam a cada edição: confira a chamada atual antes de afirmar um limite.
3. **Quem escreveu?** Isso define o modo de revisão (seção 2). Texto do próprio usuário pede intervenção mínima; texto rascunhado pelo Claude pode ser reescrito.
4. **Em que idioma e em que voz?** Mantenha a voz que o documento já usa: impessoal ("Este trabalho propõe") ou primeira pessoa do plural ("Investigamos"). Misturar as duas no mesmo texto é um problema de coesão.

## 2. Modos de revisão

Escolha o modo pelo pedido e pela autoria. Na dúvida entre dois, use o menos invasivo e ofereça o outro.

### Modo A — "só as palavras" (padrão para texto que o usuário escreveu)

Corrija ortografia, acentuação, crase, concordância, regência e pontuação. Complete uma palavra que falte para a frase fazer sentido. **Não** reescreva, não resuma, não reordene frases e não troque expressões por outras "mais formais". O autor quer o próprio traço com as palavras certas; uma reescrita, mesmo melhor, apaga a autoria e cria trabalho de desfazer.

Entregue o trecho corrigido e, logo abaixo, a lista de mudanças (`antes → depois`). Problemas de conteúdo, de fato ou de estrutura vão para a resposta como **sugestão**, nunca para dentro do texto.

### Modo B — revisão completa (coerência, coesão, estrutura)

Quando o usuário pede "revise", "melhore", "está coerente?", "deixe bem ajustado". Produza o relatório da seção 5. Aplique mudanças no arquivo só se o usuário pedir. No texto do usuário, mesmo no modo B, prefira apontar e sugerir a reescrever.

### Modo C — conformidade e prontidão para submissão

Quando o pedido é "está pronto para submeter/enviar?". Use a lista de conformidade de `references/sbc.md` (ou a do tipo de texto) e a checagem mecânica. Não declare "pronto para submissão" se houver pendências de validação humana, dados ou coautores: diga o que falta.

## 3. Procedimento

1. **Checagem mecânica.** Rode o script, que encontra o que não depende de leitura atenta:
   ```bash
   python3 ~/.claude/skills/pesquisa-sbc/scripts/checar_texto.py ARQUIVO.tex [--termos termos.txt] [--ingles ingles.txt]
   ```
   Se o documento ou o projeto tiver uma lista de vocabulário fixo (no roteiro, README ou guia de escrita), transforme-a em `termos.txt` (um grupo por linha, termo preferido primeiro: `controladora | controlador`) e passe com `--termos`. Use a pasta temporária da sessão para esses arquivos auxiliares, não o repositório. O script dá falsos alertas (siglas que são nomes próprios, frases longas com listas); filtre antes de reportar e diga quantos descartou.
2. **Leitura integral.** Leia o texto inteiro, não só as linhas apontadas. Coerência e coesão só aparecem na leitura corrida. Leia `references/escrita.md` para a lista de verificação.
3. **Referência do tipo de texto.** Leia o arquivo da seção 4 que corresponde ao texto.
4. **Cruzamentos.** Compare resumo × corpo × conclusão (mesmos números, mesma ordem de ideias), introdução × resultados (toda promessa tem um resultado), questões de pesquisa × seções de resposta, figuras e tabelas × texto que as cita. Para números gerados por script (macros, tabelas geradas), aponte a divergência na fonte dos dados, não edite o número à mão.
5. **Referências bibliográficas.** Confira se cada `\cite` sustenta a frase em que está e se as entradas do `.bib` têm autor, ano, título e DOI corretos. Se o projeto já tiver um verificador de referências, use-o. Nunca invente referência, DOI ou página; se faltar fonte para uma afirmação, sinalize "precisa de citação".
6. **Relatório** (seção 5). Ao aplicar mudanças pedidas: recompile o LaTeX (por exemplo, com `tectonic` ou `latexmk`), confira referências indefinidas e caixas estouradas, e não faça commit sem pedido.

## 4. Referências por tipo de texto

| Texto | Leia |
|---|---|
| Qualquer texto (sempre) | `references/escrita.md` — coerência, coesão, correção em PT e EN, palavras que pedem prova |
| Artigo para evento ou periódico da SBC | `references/sbc.md` — modelo, citação `sbc.bst`, declaração de IA, artefatos, lista de submissão |
| Revisão sistemática, mapeamento, survey | `references/rsl.md` — PRISMA 2020, SEGRESS, Kitchenham, ameaças à validade, consistência do fluxo |
| Pré-projeto, projeto de pesquisa, dissertação | `references/projeto.md` — alinhamento problema–objetivo–método, edital, ABNT |

## 5. Formato do relatório (modos B e C)

Use esta estrutura. Ordene os achados por gravidade dentro de cada camada e cite o local (`arquivo:linha` ou seção e parágrafo).

```markdown
# Revisão — <documento> (<tipo>, <idioma>, <veículo>)

## Visão geral
3 a 5 linhas: estado do texto e as três prioridades, da mais importante para a menos.

## 1. Coerência global
| # | Onde | Problema | Por que importa | Sugestão |
(argumento, promessa × resultado, questões × respostas, números divergentes, afirmação sem evidência)

## 2. Coesão e estrutura
(parágrafos sem frase-tópico, referentes ambíguos, termos que variam, transições ausentes, voz misturada)

## 3. Correção
(ortografia, crase, concordância, regência, pontuação; em lista `antes → depois`)

## 4. Conformidade com o veículo
(modelo, limite de páginas, citação, declarações obrigatórias, anonimato; o que foi conferido na chamada e quando)

## 5. Checagem mecânica
Resumo do script: achados confirmados, descartados como falso alerta e por quê.

## Perguntas para o autor
Só o que exige decisão do autor (dados, escolhas de escopo, fatos que não dá para conferir).
```

Gravidade: **Alta** (um avaliador rejeitaria ou o leitor seria enganado: contradição, número errado, afirmação sem prova, regra da chamada violada), **Média** (prejudica a leitura ou a credibilidade), **Baixa** (polimento).

No modo A, não use esse relatório: entregue o texto corrigido e a lista de mudanças.

## 6. Integridade

- **Uso de IA.** O Código de Conduta da SBC exige declarar o uso de IA generativa no artigo (ferramentas e onde foram usadas); a IA não pode ser autora. Se o texto não tiver a declaração, aponte. Se a revisão do Claude mudar o papel da IA no texto (por exemplo, reescrever seções), lembre o autor de atualizar a declaração.
- **Detectores de IA.** Não ajude a burlar detectores (paráfrase para "parecer humano", inserção de erros). O caminho honesto é declarar o uso e o autor reescrever na própria voz; ofereça o modo A para acompanhar essa reescrita.
- **Fatos e dados.** Não altere resultados, números ou citações para "melhorar" o texto. Divergência de número é achado para o autor resolver na fonte.
- **Prontidão.** Validações humanas pendentes (concordância entre revisores, conferência do orientador, aprovação de coautores) impedem dizer que o texto está pronto. Diga o que falta.
