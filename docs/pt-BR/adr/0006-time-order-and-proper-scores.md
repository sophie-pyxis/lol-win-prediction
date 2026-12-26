[English](../../adr/0006-time-order-and-proper-scores.md) | **Português**

# 0006: Testar em ordem de tempo e julgar por log loss

**Status:** aceito | **Arquiteta:** Sophie Pyxis

## Contexto

A versão 1 embaralhava as partidas e guardava 25% para o teste. Um modelo podia aprender com o patch 12 e ser testado no patch 3. A linha de base, "o lado mais comum", era lida nas respostas do teste. A nota principal era a acurácia, sem intervalo.

## Decisão

- Prever cada patch só com os anteriores.
- Aprender nos patches 1 a 3, escolher configurações nos 4 a 6, relatar nos 7 a 12.
- Julgar por log loss, com Brier e acurácia ao lado. Todos têm intervalos de 95%.
- Comparar modelos pela diferença na mesma partida. Isso remove quase toda a sorte.

## Opções recusadas

- Divisão embaralhada: esconde 0,0017 de log loss aqui (intervalo de 0,0006 a 0,0028).
- Acurácia como juiz: trata 51% e 99% como a mesma resposta.
- Intervalos por bootstrap: com 9.000 partidas independentes o intervalo normal basta, e é repetível sem semente.

## Consequências

- Metade da temporada vai para o teste, então as configurações se apoiam em só três patches.
- Os primeiros patches têm previsões fracas. Na vida real também é assim.

## Hora de mudar

Com dados reais os mesmos jogadores voltam, então as partidas não são independentes. Nesse caso, reamostre jogadores ou dias, não partidas.
