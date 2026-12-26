[English](../../adr/0008-simulated-matches-only.md) | **Português**

# 0008: Só partidas simuladas, com campeões inventados

**Status:** aceito | **Arquiteta:** Sophie Pyxis

## Contexto

A versão 1 trocou os dados originais por partidas simuladas. Os campeões dela eram muito desiguais, então 70% de acurácia estava perto do melhor possível naquele mundo. O número descrevia a simulação, não o método.

A Riot Games publica uma [política para projetos de fãs](https://www.riotgames.com/en/legal) e [regras para desenvolvedores](https://developer.riotgames.com/policies/general). A primeira não permite logotipos e marcas sem licença e pede um aviso. A segunda pede os serviços da própria empresa como fonte de dados e não permite alternativas ao ranking oficial de jogadores.

## Decisão

- Simular todas as partidas. Nenhum dado de partida, imagem, logotipo ou nome de campeão do jogo real é usado.
- Os 30 campeões têm nomes de minerais.
- Declarar as suposições: dispersão 0,12, deriva 0,03, efeitos de pares 0,04, vantagem de lado 0,1, tudo na escala logit.
- Informar o teto ao lado de toda nota, para o leitor ver o que as suposições permitem.
- Avaliar só campeões, nunca jogadores.

## Por que estes valores

Com dispersão de 0,12, um campeão um degrau acima da média vence 53% das partidas, e a melhor acurácia possível fica perto de 58%. Do e outros (2021) relatam que a maioria das previsões feitas antes da partida chega a 55% a 60%. A escolha é plausível, não medida.

## Opções recusadas

- Um conjunto de dados público: a licença de quem publica não resolve os direitos da empresa do jogo. Ele também esconderia a verdade de que o teste de recuperação precisa.
- Manter o mundo antigo: o teto dele fazia a tarefa parecer fácil.

## Consequências

- Nenhuma conclusão sobre o jogo real é possível.
- A verdade conhecida permite testes que dados reais não permitem: cobertura, teto e a armadilha do ranking.

## Hora de mudar

Quando alguém registrar um produto no programa oficial e quiser usar partidas reais. `assemble()` está pronta para as tabelas; a avaliação precisa da mudança descrita no [0006](0006-time-order-and-proper-scores.md).
