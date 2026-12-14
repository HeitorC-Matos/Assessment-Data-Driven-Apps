
# Testes do projeto

Os testes foram feitos no dia 14/12/2026 utilizando duas partidas da Copa do Mundo de 2022.

3869685- Argentina x França
3869420- Croácia x Brasil

## FastAPI

Inicialmente foram testadas as quatro rotas da API pelo Swagger, todas retornaram o código 200.

Também foram feitos dois testes passando valores inválidos, utilizando o ID 0 e o nome de um jogador que não estava na partida.

| Teste | Retorno | Print |
| --- | --- | --- |
| Rotas da API | Funcionando | [Visualizar](imagens/fastapi_endpoints.webp) |
| Perfil de jogador | 200 | [Visualizar](imagens/fastapi_perfil.webp) |
| Comparação de jogadores | 200 | [Visualizar](imagens/fastapi_comparacao.webp) |
| Resumo da partida | 200 | [Visualizar](imagens/fastapi_resumo.webp) |
| Narração formal | 200 | [Visualizar](imagens/fastapi_narracao.png) |
| ID igual a zero | 422 | [Visualizar](imagens/fastapi_validacao_pydantic.webp) |
| Jogador não encontrado | 400 | [Visualizar](imagens/fastapi_erro_jogador.webp) |


### Comparação entre Messi e Mbappé

Esses foram os dados retornados pela API:

| Estatística | Messi | Mbappé |
| --- | ---: | ---: |
| Passes | 60 | 27 |
| Passes certos | 49 | 19 |
| Finalizações | 5 | 6 |
| Desarmes | 1 | 0 |
| Gols | 2 | 3 |
| Assistências | 0 | 0 |
| Minutos | 120 | 120 |

Os mesmos valores apareceram ao fazer a comparação pelo Streamlit.

## Streamlit

Foi utilizada inicialmente a partida entre Argentina e França para testar as funcionalidades da interface, na parte de eventos foi aplicado o filtro de gols, que retornou os seis gols da partida sem incluir as cobranças da disputa de pênaltis.

Também foram testados os perfis dos jogadores, os gráficos, a comparação e a geração de textos pelo Gemini.

| Teste | Print |
| --- | --- |
| Filtro de gols e resumo | [Visualizar](imagens/streamlit_eventos_resumo.webp) |
| Perfil de Messi e gráfico | [Visualizar](imagens/streamlit_perfil_grafico.webp) |
| Comparação entre Messi e Mbappé | [Visualizar](imagens/streamlit_comparacao.webp) |
| Análise de Messi com IA | [Visualizar](imagens/streamlit_analise_jogador.webp) |

### Narrações

Foram testados os três estilos de narração. A diferença entre a formal e a humorística ficou mais evidente, já a técnica acabou descrevendo mais a sequência dos acontecimentos da partida.

- [Narração formal](imagens/streamlit_narracao_formal.webp)
- [Narração humorística](imagens/streamlit_narracao_humoristica.webp)
- [Narração técnica](imagens/streamlit_narracao_tecnica.webp)

## Agente IA

Para testar o agente foram feitas algumas perguntas sobre os jogadores e os acontecimentos da partida.

| Pergunta | Resultado | Print |
| --- | --- | --- |
| Quem deu mais passes na partida? | Enzo Fernández, com 94 passes | [Visualizar](imagens/agente_ranking_passes.webp) |
| Qual jogador teve mais finalizações no primeiro tempo? | Di María e Mac Allister, com duas finalizações cada | [Visualizar](imagens/agente_finalizacoes_primeiro_tempo.webp) |
| Quem marcou os gols e em quais minutos? | Messi, Di María e Mbappé, com os minutos dos gols | [Visualizar](imagens/agente_consulta_eventos.webp) |
| Comparação entre Di María e Griezmann | Comparação das estatísticas e do aproveitamento dos passes | [Visualizar](imagens/agente_comparacao_detalhada.webp) |

### Comparação utilizando a API

A comparação entre Di María e Griezmann foi feita de duas formas, primeiro consultando diretamente os dados e depois com a opção de consulta à FastAPI ativa.

| Estatística | Di María | Griezmann |
| --- | ---: | ---: |
| Minutos | 63,9 | 70,5 |
| Passes | 29 | 30 |
| Passes certos | 25 | 21 |
| Aproveitamento dos passes | 86,2% | 70% |
| Finalizações | 2 | 0 |
| Desarmes | 0 | 1 |
| Gols | 1 | 0 |
| Assistências | 0 | 0 |

Os valores apresentados foram os mesmos nas duas comparações.

- [Comparação direta](imagens/agente_comparacao_direta.webp)
- [Comparação com a opção da API marcada](imagens/agente_comparacao_fastapi.webp)


## Testando outra partida

Para verificar o funcionamento do projeto com outros dados, também foi utilizado o jogo entre Croácia e Brasil (ID 3869420).

Nessa partida foram testados novamente os eventos, os gráficos, a comparação entre jogadores, o resumo e a narração.

- [Eventos da partida](imagens/croacia_brasil_eventos.webp)
- [Resumo](imagens/croacia_brasil_resumo.webp)
- [Gráficos e comparação entre jogadores](imagens/croacia_brasil_graficos.webp)
- [Narração humorística](imagens/croacia_brasil_narracao.png)

Também foi feita uma pergunta ao agente sobre quais foram os jogadores mais impactantes da partida. 

- [Resposta do agente - parte 1](imagens/croacia_brasil_agente_1.webp)
- [Resposta do agente - parte 2](imagens/croacia_brasil_agente_2.webp)

## Observações

Um problema observado foi no resumo de Croácia x Brasil, em que a IA não diferenciou corretamente o resultado dos 90 minutos do resultado após a prorrogação. O jogo terminou em 0 a 0 no tempo regular e em 1 a 1 após a prorrogação.
