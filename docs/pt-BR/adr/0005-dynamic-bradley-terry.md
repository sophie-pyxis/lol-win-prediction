[English](../../adr/0005-dynamic-bradley-terry.md) | **Português**

# 0005: Uma crença por campeão, atualizada a cada patch

**Status:** aceito, substitui o [0003](0003-linear-signed-features.md) | **Arquiteta:** Sophie Pyxis

## Contexto

Os leitores querem um ranking de campeões. Um ranking por um só número premia amostras pequenas: depois de um patch, a melhor taxa de vitória é de um campeão raro em 72% das temporadas simuladas. Além disso, o jogo muda a cada patch.

## Decisão

Usar o modelo de Bradley-Terry para times, como um filtro bayesiano.

- Cada campeão tem uma média e uma variância, e os erros dos campeões são ligados por uma covariância.
- A vantagem de lado é um efeito com nome.
- Depois de cada patch, os resultados atualizam a crença. Antes do próximo, soma-se um pouco de dúvida (deriva).
- Dispersão e deriva são escolhidas nos patches 4 a 6. A escolha foi 0,2 e 0,04.

## O que o modelo não consegue saber

Cada partida tem cinco escolhas de cada lado, então uma constante somada a todos os campeões se cancela. Só diferenças podem ser aprendidas. A crença inicial fixa o nível, e toda força é mostrada em relação ao campeão médio.

Um campeão que sempre venceu teria força infinita sem uma crença inicial (separação). Com ela, a estimativa fica finita e o intervalo continua largo.

## Opções recusadas

- Regressão logística de biblioteca: sem covariância, sem deriva, e uma só penalidade para tudo, inclusive para o lado.
- Elo: empata em log loss aqui, mas não dá intervalo, e o intervalo é o produto.
- Amostragem (MCMC): mais exata, muito mais lenta, e as curvas aqui são quase normais.
- Um modelo por patch: esquece tudo a cada duas semanas.

## Consequências

- O passo de aprendizado é curto: uma busca de Newton e uma matriz inversa.
- Campeões sem partidas recebem a média e o maior intervalo, não um erro nem uma falsa certeza.
- Os intervalos contêm a verdade em 97% dos casos quando o jogo não tem efeitos de pares, e em só 86% para campeões populares quando tem.

## Hora de mudar

Quando a cobertura em simulações com efeitos de pares realistas importar para uma decisão. Aí os efeitos de pares devem entrar no modelo, mesmo que a previsão não melhore.
