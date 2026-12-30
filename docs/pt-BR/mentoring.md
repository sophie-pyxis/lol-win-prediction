[English](../mentoring.md) | **Português**

# Guia de mentoria

Leia primeiro o README. Responda sem ajuda e depois compare com as notas.

## Engenheiro sênior

1. **Duas tabelas usam números inteiros como chave. Como impedir uma junção errada?**
   Uma boa resposta cita tipos diferentes para as chaves, uma checagem de que toda chave é conhecida e a contagem das linhas recusadas. Diz que uma junção sem erro não prova nada.
2. **A acurácia é de 70%. Isso é bom?**
   Uma boa resposta pergunta "comparado com o quê?" duas vezes: com uma regra simples e com o melhor valor possível. Encontra o teto em `ceilings()`.
3. **Um campeão venceu quatro de quatro jogos. Qual é a força dele?**
   Uma boa resposta explica por que a estimativa seria infinita sem uma crença inicial, e por que o intervalo importa mais que o número.
4. **Por que um draft e o seu espelho não somam 100%?**
   Uma boa resposta cita a vantagem de lado e diz que um teste com tolerância larga pode escondê-la.

## Principal engineer

1. **O modelo de pares vence com diferença significativa. Por que não adotá-lo?**
   Uma boa resposta compara o ganho com o que é possível (cerca de um décimo), com o custo de 870 números e com a perda em volumes pequenos. Também diz o que a recusa custa: intervalos curtos demais.
2. **Os intervalos contêm a verdade em 86% dos casos para campeões populares, não em 95%. Ache a causa.**
   Uma boa resposta muda uma coisa de cada vez: sem efeitos de pares, a parcela é de 97%. Mais dados não ajudam, porque o erro está no modelo e não na amostra.
3. **Como você avaliaria com partidas reais?**
   Uma boa resposta mantém a ordem de tempo, reamostra jogadores ou dias e lembra que os mesmos jogadores voltam.
4. **O que quebra com 170 campeões e 100 milhões de partidas?**
   Uma boa resposta encontra o crescimento quadrático dos pares e a memória da tabela de drafts. Alimenta um patch em blocos, já que a evidência dos blocos pode ser somada.

## Principal architect

1. **Um time de produto quer mostrar a "chance de vitória" durante o draft. O que você pergunta primeiro?**
   Uma boa resposta pergunta que decisão o número apoia, quem se prejudica com a falsa certeza e o que a política do dono dos dados permite.
2. **Quem é dono das suposições de uma simulação?**
   Uma boa resposta aponta um responsável, um registro escrito e a regra de que toda nota fica ao lado do seu teto.
3. **Quando parar este projeto?**
   Uma boa resposta usa o teto: a maior parte do resultado não está no draft. Mais modelagem não muda isso, só outros dados mudam.
4. **O que precisa ser verdade antes de entrarem dados reais?**
   Uma boa resposta cobre direitos e política, dados pessoais dos jogadores, conciliação com a origem e uma avaliação que respeite tempo e jogadores.

## A mesma ideia em outros repositórios

Leia as duas decisões lado a lado. A ideia é a mesma, e os motivos não.

| Ideia | Aqui | Lá |
|---|---|---|
| Linhas recusadas são contadas, não perdidas | [0004](adr/0004-typed-keys-and-counted-refusals.md) | [Lakehouse de bebidas: três destinos e contagens independentes](https://github.com/sophie-pyxis/case-beverage-sales-lakehouse/blob/main/docs/pt-BR/adr/0007-three-destinations.md) |
| Um resultado melhor não basta para adotar um modelo | [0007](adr/0007-no-pair-effects.md) | [Estrelas da avaliação: o modelo de linguagem fica opcional](https://github.com/sophie-pyxis/case-review-rating-nlp/blob/main/docs/pt-BR/adr/0007-optional-language-model.md) |
| Dizer o que dados inventados conseguem provar | [0008](adr/0008-simulated-matches-only.md) | [Estrelas da avaliação: avaliações reais são o juiz](https://github.com/sophie-pyxis/case-review-rating-nlp/blob/main/docs/pt-BR/adr/0006-real-reviews-as-judge.md) |

**Compare.** Este estudo recusa o modelo de pares, e o das estrelas mantém o modelo de linguagem como opção. Que custos explicam as duas respostas?

Que nível cada decisão teria na sua empresa, e quem aprovaria? O [guia de decisão](https://github.com/sophie-pyxis/adr_hub/blob/main/docs/pt-BR/decision-guide.md) do ADR Hub ajuda a responder.

O curso gratuito [Sopa Architecture Formation](https://sophie-pyxis.github.io/sopa-architecture-formation/pt/#casos) mostra as aulas que usam este repositório.
