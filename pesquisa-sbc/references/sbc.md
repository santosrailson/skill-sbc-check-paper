# Publicações da SBC

As regras abaixo valem para a maioria dos eventos e periódicos da Sociedade Brasileira de Computação, mas limites e detalhes mudam a cada edição. **Antes de afirmar um limite de páginas, um prazo ou uma exigência, abra a chamada atual** (site do evento ou página de submissão do periódico) e diga ao usuário a data da consulta. Se não der para consultar, diga que a informação precisa ser conferida.

## Modelo (eventos)

- Classe `article` 12pt com `\usepackage{sbc-template}` e `\bibliographystyle{sbc}` (`sbc.bst`, autor-ano). O modelo oficial fica no site da SBC ("Modelo para Publicação de Artigos da SBC"); há versões no Overleaf com a tag SBC. Existe também um modelo mais novo (SBC Reviews 2025 / SBC OpenLib) que difere do `sbc-template.sty` antigo: confira qual a chamada pede.
- **Não altere o modelo** (margens, fontes, espaçamento) para caber no limite: avaliadores e organizadores verificam.
- `abstract` (inglês) vem antes do `resumo` (português) no modelo SBC; em artigo em inglês, o resumo em português pode ser opcional (veja a chamada). Um parágrafo de até cerca de 10 linhas, sem citações e sem referência a figuras e tabelas.
- **Citação com `sbc.bst`:** só `\cite{chave}` ou `\cite{a,b}`. `\citet`, `\citep` e `\citeauthor` não existem nesse estilo. Para citar pelo nome, escreva o nome na frase e ponha o `\cite` depois: "o P4USE \cite{chen2026p4use} identifica…".
- Documentos sem data (páginas de fabricante, documentação) podem exigir citação manual com "s.d." e data de acesso, porque o `sbc.bst` gera rótulos estranhos.
- Compilação: depois de qualquer mudança, recompile (por exemplo, com `tectonic` ou `latexmk`) e confira `undefined references`, `Overfull \hbox` e o número de páginas.

## Periódicos da SBC

- JISA (*Journal of Internet Services and Applications*), JBCS (*Journal of the Brazilian Computer Society*), JIS, RITA, entre outros, publicados pela SBC OpenLib (SOL). Cada um tem diretrizes próprias de modelo, tamanho e idioma: leia a página "Submissions" do periódico (ex.: https://journals-sol.sbc.org.br/index.php/jisa/about/submissions).
- A JISA aceita artigos em inglês e solicita os DOI disponíveis das referências.
- Revisões sistemáticas em periódico costumam exigir lista PRISMA/SEGRESS preenchida e disponibilidade de dados (veja `rsl.md`).

## Declarações e seções obrigatórias ou recomendadas

- **Uso de IA generativa (Código de Conduta da SBC, fev/2024):** declaração explícita no artigo, com as ferramentas e onde foram usadas (redação, revisão, código, busca, figuras). A IA não pode ser autora. A declaração precisa refletir o uso efetivo: se a revisão mudar o papel da IA, atualize-a. Seção não numerada antes das referências, por exemplo "Declaração de uso de IA generativa".
- **Disponibilidade de artefatos:** vários eventos (SBRC, SBSeg) sugerem seção não numerada após a conclusão, com link para código e dados, e têm Comitê de Artefatos com selos. Confira a chamada do ano.
- **Anonimato:** depende do evento (às cegas ou não). Se for às cegas, retire nomes, afiliações, agradecimentos, links que identificam o repositório e autocitações em primeira pessoa.
- **Ineditismo:** artigo não publicado nem em avaliação em outro lugar.
- **Agradecimentos e financiamento:** CAPES, CNPq, FAPs e bolsas costumam exigir menção com o código do processo.

## Lista de conformidade para submissão

1. Chamada consultada (link e data); trilha correta; tópicos de interesse aderentes.
2. Modelo oficial sem alterações; idioma permitido; número de páginas dentro do limite **contando o que a chamada manda contar** (referências, apêndices, declarações).
3. Título, resumo e abstract coerentes entre si e com o corpo; abstract revisado em inglês.
4. Autores, afiliações e e-mails no formato do modelo, ou anonimizados se a revisão for às cegas.
5. Todas as figuras e tabelas citadas no texto, legíveis em preto e branco, com legenda que se entende sozinha.
6. Nenhuma referência indefinida ou "??"; nenhum bloco de roteiro, comentário visível ou TODO.
7. Referências completas, com DOI quando houver; todas citadas; nenhuma citada sem entrada.
8. Declaração de uso de IA presente e fiel ao uso real.
9. Disponibilidade de artefatos (se aplicável) com link que funciona e, se for às cegas, anonimizado.
10. Coautores aprovaram a versão; validações pendentes resolvidas ou declaradas.

## Erros que avaliadores da área de redes e sistemas costumam apontar

- Resultados de emulador ou *switch* em software apresentados como desempenho de equipamento real.
- Comparação injusta com a linha de base (configurações diferentes, sem repetições, sem intervalo de confiança).
- Modelo de ameaça ausente ou vago num artigo de segurança; ataque relevante não discutido.
- Trabalhos relacionados que listam artigos sem compará-los com a proposta.
- Contribuições prometidas na introdução sem resultado correspondente.
- Seção de ameaças à validade ou de limitações ausente.
