# Análise de partidas de futebol

O projeto tem como objetivo analisar os dados de uma partida de futebol. A ideia é que através do ID de uma partida seja possível ver o que aconteceu no jogo, as estatísticas dos jogadores e também fazer perguntas sobre a partida.

Os dados são coletados utilizando a biblioteca StatsBombPy. Para trabalhar com esses dados é utilizado o Pandas, já para gerar os resumos e as narrações é utilizado o modelo do Gemini através do LangChain.

## Como rodar o projeto

**O projeto foi todo realizado utilizando o Python 3.11.**

Dentro da pasta do projeto, no PowerShell, executar:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

O comando para copiar o `.env.example` é necessário apenas na primeira configuração. Se o `.env` já estiver configurado, não precisa substituir o arquivo.

No arquivo `.env` colocar a chave do Gemini no campo `GOOGLE_API_KEY`. O modelo que está definido inicialmente é o `gemini-3.8-flash`. A chave pode ser criada no [Google AI Studio](https://aistudio.google.com/api-keys). O modelo tem uma opção gratuita com limite de uso, porém é necessário ter conexão com a internet para buscar os dados e usar o modelo.

Para abrir a API:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.api:app --reload
```

As rotas podem ser testadas entrando em http://127.0.0.1:8000/docs.

Para abrir a parte visual do projeto, abra outro terminal e execute:

```powershell
.\.venv\Scripts\Activate.ps1
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

A interface abre em http://localhost:8501. Não é necessário estar com a API rodando para usar o Streamlit, o agente consulta os dados que foram carregados. Se quiser usar a API na comparação de jogadores, basta manter a FastApi rodando e marcar a opção de consulta à API na aba agente.

## Testando

Use o ID 3869685 (Argentina x França). Na interface dá para ver os eventos, os jogadores, os gráficos e gerar resumos e narrações. Na aba do agente, pergunte: "Compare Lionel Messi e Kylian Mbappé".

### Outros IDs de partidas

Alguns jogos conhecidos que dão para usar no projeto, basta colocar o ID no campo da partida ou no `match_id` da API.

| ID da partida | Jogo | Torneio |
| --- | --- | --- |
| `3869685` | Argentina x França | Copa 2022 | 
| `3869420` | Croácia x Brasil | Copa 2022 | 
| `3869321` | Holanda x Argentina | Copa 2022 |
| `3869486` | Marrocos x Portugal | Copa 2022 | 
| `3869354` | Inglaterra x França | Copa 2022 | 
| `3857300` | Argentina x Arábia Saudita | Copa 2022 |
| `3869253` | Brasil x Coreia do Sul | Copa 2022 | 

Para consultar outros jogos, veja a lista da StatsBomb: [Copa 2022](https://github.com/statsbomb/open-data/blob/master/data/matches/43/106.json), a aplicação supoerta qualquer jogo presente no StatsBomb.

Para testar a API, use o Swagger ou as rotas abaixo (GET):

- `/match_summary?match_id=3869685`
- `/player_profile?match_id=3869685&player_name=Lionel%20Messi&com_ia=false`
- `/narration?match_id=3869685&estilo=formal`
- `/compare?match_id=3869685&jogador1=Lionel%20Messi&jogador2=Kylian%20Mbapp%C3%A9`

## Resultados

Os testes foram feitos em 14/12/2026 com duas partidas da Copa de 2022. Na final, Argentina e França empataram por 3 a 3, e a Argentina ganhou nos pênaltis por 4 a 2. No jogo entre Croácia e Brasil, o placar foi 1 a 1, com vitória croata por 4 a 2 nos pênaltis.

### FastAPI

As quatro rotas retornaram HTTP 200 no Swagger. 

Também foram feitos testes com ID igual a zero (erro 422) e com um jogador que não estava na partida (erro 400).

![Rotas disponíveis no Swagger](docs/imagens/fastapi_endpoints.webp)

**Perfil de jogador**

Entrada: `/player_profile?match_id=3869685&player_name=Lionel%20Messi&com_ia=false`

Saída retornada:

```json
{
  "jogador": "Lionel Andrés Messi Cuccittini",
  "time": "Argentina",
  "passes": 60,
  "passes_certos": 49,
  "finalizacoes": 5,
  "desarmes": 1,
  "gols": 2,
  "assistencias": 0,
  "minutos": 120,
  "analise": null
}
```

[Resposta completa no Swagger](docs/imagens/fastapi_perfil.webp)

**Resumo da partida**

Entrada: `/match_summary?match_id=3869685`

A API retornou `match_id: 3869685`, o placar de 3 a 3, os pênaltis de 4 a 2 e o texto do Gemini. 

Trecho da resposta:

> A partida terminou empatada em 3 a 3 com bola rolando, e a Argentina venceu a França por 4 a 2 na disputa de pênaltis.

[Resposta completa no Swagger](docs/imagens/fastapi_resumo.webp)

**Narração**

Entrada: `/narration?match_id=3869685&estilo=formal`

A resposta veio com `estilo: formal`, trecho do texto retornado:

> A partida teve seu placar inaugurado aos 22 minutos do primeiro tempo, quando Lionel Andrés Messi Cuccittini marcou para a Argentina.

[Resposta completa no Swagger](docs/imagens/fastapi_narracao.png)

**Comparação de jogadores**

Entrada: `/compare?match_id=3869685&jogador1=Lionel%20Messi&jogador2=Kylian%20Mbapp%C3%A9`

A API retornou uma lista com os perfis dos dois jogadores.

| Estatística | Messi | Mbappé |
| --- | ---: | ---: |
| Passes | 60 | 27 |
| Passes certos | 49 | 19 |
| Finalizações | 5 | 6 |
| Desarmes | 1 | 0 |
| Gols | 2 | 3 |
| Assistências | 0 | 0 |
| Minutos | 120 | 120 |

[Resposta JSON completa](docs/imagens/fastapi_comparacao.webp)

### Streamlit

Na interface, foram testados os filtros, o resumo, os perfis, os gráficos, a comparação e os três estilos de narração. Os números de Messi e Mbappé foram os mesmos da API.

![Filtro de gols e resumo da partida](docs/imagens/streamlit_eventos_resumo.webp)

![Comparação entre Messi e Mbappé](docs/imagens/streamlit_comparacao.webp)

[Análise individual com Gemini](docs/imagens/streamlit_analise_jogador.webp) | [Narração formal](docs/imagens/streamlit_narracao_formal.webp) | [Narração humorística](docs/imagens/streamlit_narracao_humoristica.webp) | [Narração técnica](docs/imagens/streamlit_narracao_tecnica.webp)

### Agente IA

Ao perguntar sobre finalizações no primeiro tempo, informou um empate entre Ángel Di María e Alexis Mac Allister, com duas finalizações cada, e o agente retornou Enzo Fernández como o jogador com mais passes (94) quando questionado sobre.

![Consulta ao ranking de passes](docs/imagens/agente_ranking_passes.webp)

![Consulta de finalizações por período](docs/imagens/agente_finalizacoes_primeiro_tempo.webp)

A comparação entre Di María e Griezmann também foi feita com a opção de consulta à API marcada e desmarcada.

![Comparação com a opção de consulta à API marcada](docs/imagens/agente_comparacao_fastapi.webp)

No jogo Croácia x Brasil, o agente respondeu à pergunta sobre os jogadores mais impactantes, utilizando estatísticas e eventos da partida.

![Consulta sobre os jogadores mais impactantes](docs/imagens/croacia_brasil_agente_1.webp)

Os textos do Gemini podem apresentar imprecisões. No resumo de Croácia x Brasil, por exemplo, o texto não distinguiu corretamente o placar ao fim dos 90 minutos (0 a 0) do placar após a prorrogação (1 a 1).

Os demais resultados e as capturas de tela dos testes estão em [docs/testes.md](docs/testes.md).
