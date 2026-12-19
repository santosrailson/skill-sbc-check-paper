# Revisões sistemáticas, mapeamentos e surveys

## Diretrizes de referência

- Kitchenham e Charters (2007), *Guidelines for performing Systematic Literature Reviews in Software Engineering* (relatório técnico EBSE): protocolo, busca, seleção, qualidade, extração, síntese.
- PRISMA 2020 (Page et al., 2021, BMJ): lista de 27 itens e fluxograma. Muitos periódicos pedem a lista preenchida.
- SEGRESS (Kitchenham, Madeyski e Budgen, 2023, IEEE TSE): adaptação do PRISMA 2020 à engenharia de software.
- Petersen, Vakkalanka e Kuzniarz (2015): mapeamentos sistemáticos.
- Wohlin (2014): *snowballing*.

Diga "revisão sistemática" só se houver protocolo prévio, busca reprodutível e critérios explícitos. Sem isso, o texto é um survey ou uma revisão narrativa, e chamá-lo de sistemático é um erro que avaliadores apontam.

## O que conferir

**Protocolo e transparência**
- Protocolo registrado ou congelado antes das buscas (data, versão, commit ou registro público), e o texto diz isso sem exagerar a precedência.
- Desvios do protocolo declarados, com data, motivo e efeito. Análise feita depois de ver os dados é declarada como *post hoc*.
- Estudo piloto descrito como piloto, com datas corretas.

**Busca e seleção**
- Fontes, *strings*, datas de cada busca e filtros. A *string* reproduzível aparece no texto ou no material suplementar.
- Fluxograma PRISMA: os números somam (identificados − duplicatas = triados; triados − excluídos = avaliados em texto completo, e assim por diante). Os mesmos números aparecem no resumo, no texto, no fluxograma e nas tabelas.
- Critérios de inclusão e exclusão objetivos, com o código de cada exclusão.
- Concordância entre revisores relatada com honestidade: quem triou, quem conferiu, se foi às cegas, a medida (kappa, PABAK, AC1) e o que foi feito quando ficou abaixo do limiar. Conferência aberta não é concordância independente e não deve ser descrita como tal.
- Uso de LLM na triagem ou extração descrito com papel, modelo, versão, *prompt* (ou onde ele está) e como foi validado por humanos.

**Qualidade, extração e síntese**
- Instrumento de qualidade com critérios e pontuação; o texto diz como a qualidade afetou a síntese (análise de sensibilidade).
- Formulário de extração disponível; campos ligados às questões de pesquisa.
- Síntese que vai além da contagem: compara, explica padrões e divergências. Contagem por "votos" sozinha é fraca.
- Cada questão de pesquisa tem uma seção de resposta com o mesmo rótulo (QP1, QP2…).

**Ameaças à validade**
- Cobrem busca (fontes, *string*, idioma, literatura cinzenta), seleção (viés de revisor, concordância), extração (interpretação, revisor único), síntese (classificação *post hoc*) e generalização.
- Cada ameaça vem com a mitigação adotada ou com o reconhecimento de que não foi mitigada.

**Consistência interna**
- Totais iguais em todo o documento (incluídos, famílias, porcentagens com o mesmo denominador).
- Se os números vêm de um gerador (macros LaTeX, tabelas geradas a partir dos dados), divergências se corrigem nos dados ou no gerador, nunca à mão no `.tex`.
- Versão em português e em inglês com os mesmos números e a mesma estrutura.

**Disponibilidade**
- Dados, planilhas de triagem e extração e scripts disponíveis (repositório, Zenodo com DOI). O texto diz onde estão e o que não pode ser divulgado (exportações de bases comerciais).

## Survey (não sistemático)

Sem protocolo, o survey precisa ao menos: escopo e critérios de cobertura declarados, taxonomia justificada, comparação entre os trabalhos (tabela com dimensões), lacunas e agenda de pesquisa derivadas da comparação, e as limitações da cobertura.
