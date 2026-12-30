[English](README.md) | **Português**

![Duas constelações espelhadas de cinco sigilos abstratos se encaram sobre um rio luminoso](docs/img/pt/hero.svg)

# Quanto de uma partida o draft decide?

<!-- portfolio:top -->
[![Página interativa](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/pagina-interativa.svg)](https://sophie-pyxis.github.io/lol-win-prediction/pt/)
[![In English](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/in-english.svg)](https://sophie-pyxis.github.io/lol-win-prediction/)
[![Testes](https://img.shields.io/github/actions/workflow/status/sophie-pyxis/lol-win-prediction/ci.yml?branch=main&style=for-the-badge&label=testes&labelColor=0b0a09)](https://github.com/sophie-pyxis/lol-win-prediction/actions/workflows/ci.yml)
[![Licença MIT](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/licenca-mit.svg)](LICENSE)

<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">
<!-- /portfolio:top -->

> **Projeto da comunidade.** Feito por Mário Vasconcelos e Sophie Pyxis para o desafio da comunidade Dados de Fato sobre jogos digitais, e refeito em 2026 com dados sintéticos. Tenho mais de 12 anos na área de dados, incluindo pesquisa, e já contratei e liderei times de dados.

> **Por que este repositório foi refeito.** Ele substitui uma versão anterior feita com Mário Vasconcelos. Em 2026, refiz a arquitetura, o código, os testes e a documentação com os padrões que aprendi na prática e que hoje ensino em mentorias. O resultado é um case para estudar, apresentar e discutir.

**Sem vínculo com a Riot Games**, que não endossa nem patrocina este projeto. Nenhuma partida, nome, logotipo ou imagem do jogo real é usada.

**[Abra a página interativa](https://sophie-pyxis.github.io/lol-win-prediction/pt/)**: monte dois times e veja a chance, o intervalo e a verdade. A página tem um botão para o inglês.

## Em um minuto

Dois times escolhem cinco campeões cada. Qual é a chance de o azul vencer, antes de a partida começar?

A primeira versão respondeu com uma acurácia de 70%. Esse número vinha de um mundo inventado com campeões muito desiguais. Em um mundo mais equilibrado, quem lesse o draft com perfeição acertaria 58% das partidas, e este modelo chega a 56%.

Então a resposta útil não é o favorito. É uma chance que cumpre a promessa, com um intervalo que diz o quanto sabemos. Isso pesa mais nos rankings. Depois de um patch, a melhor taxa de vitória é de um campeão raro em 72% das temporadas simuladas.

![A melhor acurácia possível depende de quão desiguais são os campeões](docs/img/pt/ceiling.svg)

## Como rodar

Você precisa do Python 3.12 ou mais novo. Sem conta, sem chave e sem Docker.

```sh
git clone https://github.com/sophie-pyxis/lol-win-prediction.git
cd lol-win-prediction
make up
```

Sem `make`, ou no Windows: `python3 tasks.py up`.

A primeira execução instala os pacotes travados. Depois o estudo roda em cerca de um minuto e mostra o endereço da página no seu computador.

| Comando | O que faz |
|---|---|
| `make up` | Roda o estudo e desenha todos os documentos |
| `make test` | Roda todos os testes, sem rede |
| `make lint` | Confere estilo, tipos e a explicação de cada linha |
| `make demo` | Roda só o estudo |
| `make docs` | Desenha só os documentos |

## Como funciona

![A previsão de um patch é registrada antes de qualquer resultado dele ser lido](docs/img/pt/sequence.svg)

1. `matches.py` junta três tabelas brutas. Recusa partidas impossíveis e as conta.
2. `ratings.py` guarda uma crença sobre cada campeão: uma força e uma dúvida. Prevê um patch e só então aprende com ele.
3. `scoring.py` julga as previsões, sempre com intervalo.
4. `study.py` compara os modelos e os testa contra a verdade conhecida.

![Um teste embaralhado mostra o futuro ao modelo; o novo teste, não](docs/img/pt/time-order.svg)

## Resultados

9.000 partidas simuladas nos patches 7 a 12, que nenhuma escolha viu. Log loss menor é melhor.

| Previsão | Log loss | Brier | Acurácia (intervalo de 95%) | Log loss contra o adotado |
| --- | --- | --- | --- | --- |
| Só o lado, sem draft | 0,6931 | 0,2500 | 50,8% (49,8% a 51,9%) | +0,0112 (+0,0076 a +0,0149) |
| Primeira versão, em ordem de tempo | 0,6827 | 0,2449 | 55,6% (54,6% a 56,6%) | +0,0009 (−0,0004 a +0,0022) |
| Rating Elo | 0,6820 | 0,2445 | 55,9% (54,9% a 56,9%) | +0,0002 (−0,0007 a +0,0010) |
| Bradley-Terry com dúvida (adotado) | 0,6818 | 0,2444 | 56,2% (55,2% a 57,3%) | referência |
| O mesmo com 870 efeitos de pares | 0,6810 | 0,2440 | 56,0% (55,0% a 57,0%) | −0,0008 (−0,0013 a −0,0002) |
| Conhecer as chances verdadeiras | 0,6741 | 0,2406 | 57,5% (56,5% a 58,6%) | −0,0077 (−0,0104 a −0,0051) |

Não dá para distinguir três modelos de força dos campeões. Os efeitos de pares ajudam um pouco. O modelo adotado vence pelos intervalos, não pela nota.

![Diferenças entre os modelos, com intervalos](docs/img/pt/comparison.svg)

| Pergunta | Resposta (intervalo de 95%) | Nota |
| --- | --- | --- |
| Melhor acurácia possível só com o draft | 58,3% | ninguém supera isso, em média |
| Parte da variância do resultado que o draft explica | 3,9% | o resto não está no draft |
| Inclinação de calibração nesta temporada | 0,84 (0,73 a 0,96) | 1 é o correto |
| Inclinação de calibração, média de 200 temporadas pequenas | 0,91 (0,90 a 0,92) | um exagero leve |
| Verdade dentro do intervalo, campeões populares, jogo sem efeitos de pares | 96,8% (96,0% a 97,6%) | a promessa é 95% |
| Verdade dentro do intervalo, campeões populares, jogo com efeitos de pares | 86,5% (84,9% a 88,0%) | a promessa é 95% |
| A melhor taxa de vitória após um patch é de um campeão raro | 71,5% (65,2% a 77,8%) | 33% seria neutro |
| O mesmo, ordenando pelo limite inferior do intervalo | 5,5% (2,3% a 8,7%) | 33% seria neutro |
| Log loss escondida por um teste embaralhado | +0,0017 (+0,0006 a +0,0028) | mesma configuração, mesmas partidas |
| Vantagem do lado azul, valor verdadeiro 0,1 | 0,047 (0,017 a 0,077) | nesta temporada o intervalo erra |

![Depois de um patch, a melhor taxa de vitória costuma ser de um campeão raro](docs/img/pt/trap.svg)

`python tasks.py demo` escreve estes números em [docs/results.json](docs/results.json), e um teste compara as duas tabelas com esse arquivo.

## Decisões

| ADR | Decisão | Por quê |
|---|---|---|
| [0001](docs/pt-BR/adr/0001-one-row-per-match.md) | Uma linha por partida | Dez linhas de uma partida não são dez fatos |
| [0004](docs/pt-BR/adr/0004-typed-keys-and-counted-refusals.md) | Chaves tipadas e recusas contadas | Uma junção errada roda sem erro |
| [0005](docs/pt-BR/adr/0005-dynamic-bradley-terry.md) | Uma crença por campeão, atualizada por patch | Rankings precisam de intervalos, e o jogo muda |
| [0006](docs/pt-BR/adr/0006-time-order-and-proper-scores.md) | Testar em ordem de tempo, julgar por log loss | Um teste embaralhado mostra o futuro |
| [0007](docs/pt-BR/adr/0007-no-pair-effects.md) | Sem efeitos de pares no modelo adotado | O ganho é real e pequeno demais |
| [0008](docs/pt-BR/adr/0008-simulated-matches-only.md) | Só partidas simuladas | A verdade é conhecida, e nenhuma licença de dados é necessária |

As decisões [0002](docs/pt-BR/adr/0002-validated-join.md) e [0003](docs/pt-BR/adr/0003-linear-signed-features.md) foram substituídas. Os registros dizem por quê.

## Limites

- Todas as partidas são simuladas. Nenhum número aqui descreve o jogo real.
- Dispersão, deriva e efeitos de pares são suposições. Outra escolha dá outro teto.
- Faltam jogadores, posições, banimentos e ordem de escolha. Trabalhos publicados chegam a cerca de 75% quando somam a experiência de cada jogador com o campeão ([fontes](docs/pt-BR/references.md)).
- Campeões populares têm intervalos curtos demais quando há efeitos de pares. Isso está medido, não corrigido.
- Nesta temporada, o intervalo da vantagem de lado não contém o valor verdadeiro. Em 200 temporadas, ele contém a verdade em cerca de 95%, como deve ser.
- A mesma semente pode dar dígitos um pouco diferentes em outro processador ou em outra versão do NumPy.

## Leia o código

Comece por `src/lol_win/matches.py`, depois `ratings.py`, `scoring.py`, `world.py` e `study.py`. Cada linha tem seu motivo ao lado, em inglês. A página mostra os mesmos motivos em português quando você aponta para uma linha.

| Documento | Para quê |
|---|---|
| [Arquitetura](docs/pt-BR/architecture.md) | Visões por leitor, e atributos de qualidade com evidência |
| [Decisões](docs/pt-BR/adr) | Contexto, opções recusadas e o sinal de que é hora de mudar |
| [Guia de mentoria](docs/pt-BR/mentoring.md) | Perguntas para seniores, principal engineers e arquitetos, e as mesmas ideias em outros repositórios |
| [Fontes](docs/pt-BR/references.md) | Artigos, uma dissertação, normas e documentação oficial |

<!-- portfolio:bottom -->
<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">

## Mais deste portfólio

<table><tr>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-promotion-experiment/blob/main/README.pt-BR.md"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-promotion-experiment/main/docs/img/pt/hero.svg" width="100%" alt="Duas barracas de feira ao anoitecer; a mais cheia perde moedas por um buraco, e uma cortina esconde a balança"></a><br><b><a href="https://github.com/sophie-pyxis/case-promotion-experiment/blob/main/README.pt-BR.md">Qual desconto compensa?</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-review-rating-nlp/blob/main/README.pt-BR.md"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-review-rating-nlp/main/docs/img/pt/hero.svg" width="100%" alt="Lanternas de papel sobem de uma feira noturna até cinco constelações, de uma a cinco estrelas"></a><br><b><a href="https://github.com/sophie-pyxis/case-review-rating-nlp/blob/main/README.pt-BR.md">Estrelas a partir do texto da avaliação</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-ml-scoring-api/blob/main/README.pt-BR.md"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-ml-scoring-api/main/docs/img/pt/hero.svg" width="100%" alt="Três cartas iguais voam até um mostrador aceso e sai um único selo"></a><br><b><a href="https://github.com/sophie-pyxis/case-ml-scoring-api/blob/main/README.pt-BR.md">API de escore de crédito</a></b></td>
</tr></table>

[Todos os projetos](https://github.com/sophie-pyxis/sophie-pyxis/blob/main/README.pt-BR.md#projetos-em-destaque) · [Site](https://sophie-pyxis.github.io/?lang=pt) · [LinkedIn](https://www.linkedin.com/in/sophie-pyxis/) · [Artigos](https://dev.to/sophie-pyxis)
<!-- /portfolio:bottom -->

## Licença e créditos

[MIT](LICENSE). Escrito por Mário Vasconcelos e Sophie Pyxis.

League of Legends é marca registrada da Riot Games, Inc. Este projeto só estuda um draft genérico de cinco contra cinco e não tem vínculo com a empresa.
