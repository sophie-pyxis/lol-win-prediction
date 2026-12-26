[English](../architecture.md) | **Português**

# Arquitetura

Um processo Python, uma biblioteca numérica, sem rede. O estudo não lê nada de fora e escreve dois arquivos.

![Os módulos, os arquivos e o caminho da verdade](../img/pt/containers.svg)

## Quem lê o quê

As visões seguem a ideia da ISO/IEC/IEEE 42010: um leitor, uma preocupação e a visão que a responde.

| Leitor | Preocupação | Visão |
|---|---|---|
| Jogador | Posso confiar em uma tier list? | [A armadilha do ranking](../img/pt/trap.svg) e o simulador na página |
| Dono do produto | Qual a melhor acurácia que podemos prometer? | [O teto](../img/pt/ceiling.svg) |
| Cientista de dados | O teste é honesto, e as chances são calibradas? | [Ordem de tempo](../img/pt/time-order.svg), [confiabilidade](../img/pt/reliability.svg), [cobertura](../img/pt/coverage.svg) |
| Engenheiro de dados | Qual chave liga o quê, e o que é recusado? | `matches.py` e o [ADR 0004](adr/0004-typed-keys-and-counted-refusals.md) |
| Arquiteto | O que depende de quê, e quando muda? | Contêineres, acima, e as [decisões](adr) |

## A vida de uma crença

![Uma crença fica mais nítida com partidas e mais fraca com patches](../img/pt/states.svg)

## Regras que sustentam o desenho

1. A verdade do jogo simulado vai só para a avaliação. Os modelos recebem `Matches`, que não tem campo para ela.
2. `walk()` é o único laço sobre o tempo. Primeiro prevê, depois aprende.
3. Os números dos documentos vêm de `docs/results.json`. Testes comparam README, figuras e página com ele.
4. O navegador repete a previsão a partir de pesos exportados. Um teste roda 300 drafts nas duas linguagens.

Regras, armazenamento e interface não estão em camadas. Não há banco de dados nem serviço, então camadas só somariam arquivos.

## Atributos de qualidade

Nomes da ISO/IEC 25010. Cada um tem a sua evidência.

| Atributo | Como o desenho o entrega | Evidência |
|---|---|---|
| Correção funcional | A posterior é conferida contra a sua definição | `test_the_belief_sits_at_the_top_of_the_posterior` |
| Correção funcional | Nenhuma previsão vê o próprio futuro | `test_no_forecast_uses_a_result_of_its_own_patch_or_later` |
| Correção funcional | Navegador e Python concordam | `test_browser_and_python_give_the_same_answer` |
| Confiabilidade | Partidas impossíveis são recusadas e contadas | `test_a_match_where_both_sides_won_is_refused` e os vizinhos |
| Confiabilidade | Campeões raros e nunca vistos mantêm intervalos largos | `test_an_unseen_champion_has_the_widest_interval` |
| Eficiência de desempenho | O aprendizado trabalha um patch por vez, nunca o histórico inteiro de novo | o estudo completo roda em cerca de um minuto em um notebook Apple |
| Segurança | Nada sai do computador | `no_network` em `tests/conftest.py`, `test_the_page_loads_nothing_from_outside` |
| Manutenibilidade | Toda linha tem um motivo, e os tipos são estritos | `python tasks.py lint` |
| Capacidade de interação | Teclado, celular, movimento reduzido | conferido em um navegador com 1440 e 390 pixels |

## O que cresce, e como

| Se isto crescer dez vezes | O que acontece |
|---|---|
| Partidas | A memória da tabela de drafts cresce dez vezes; o passo de aprendizado mantém o tamanho |
| Campeões | O modelo simples continua pequeno: 301 efeitos. O de pares chega a 90.001 efeitos e não cabe mais neste método |
| Patches | O tempo cresce em proporção, e a memória das crenças também |

## O que a simulação não reproduz

Jogadores e sua habilidade, posições, banimentos, ordem de escolha, partidas abandonadas, jogadores que voltam e uma ligação entre popularidade e força. Também faltam limites de uso, permissões e atrasos de um serviço de dados real.

## Onde isto entraria em um método corporativo

| Documento | Fase do TOGAF ADM |
|---|---|
| README, *Em um minuto* | A, Visão da Arquitetura |
| Visões acima | B, C e D, Arquitetura de Negócio, de Sistemas de Informação e de Tecnologia |
| Registros de decisão | E, Oportunidades e Soluções |
| Testes e CI | G, Governança da Implementação |
| "Hora de mudar" em cada registro | H, Gestão de Mudanças da Arquitetura |
