import requests
from langchain.agents import create_agent
from app import analise, ia


def criar_ferramentas(df, match_id=None, usar_api=False):
    def consultar_eventos(tipo: str = 'Todos', periodo: int = 0) -> list | str:
        """Busca eventos: Todos, Gol, Assistência, Cartão, Substituição ou Pênalti (disputa). Período 0=todos, 1/2=tempos, 3/4=prorrogação, 5=pênaltis."""
        try:
            return analise.consultar_eventos(df, tipo, periodo)
        except ValueError as erro:
            return str(erro)

    def comparar_jogadores(jogador1: str, jogador2: str) -> list | str:
        """Compara as estatísticas de dois jogadores. Aceita nomes abreviados."""
        try:
            if not usar_api:
                return analise.comparar_jogadores(df, jogador1, jogador2)
            parametros = {'match_id': match_id, 'jogador1': jogador1, 'jogador2': jogador2}
            resposta = requests.get('http://127.0.0.1:8000/compare', params=parametros, timeout=30)
            if resposta.status_code == 400:
                return resposta.json()['detail']
            resposta.raise_for_status()
            return resposta.json()
        except ValueError as erro:
            return str(erro)
        except requests.RequestException:
            return 'Não foi possível consultar a API. Confira se ela está rodando.'

    def ranking_jogadores(estatistica: str = 'passes', periodo: int = 0) -> list | str:
        """Ranking por passes, passes_certos, finalizacoes, desarmes, gols ou assistencias. Período 0=partida, 1/2=tempos, 3/4=prorrogação."""
        try:
            return analise.ranking(df, estatistica, periodo)
        except ValueError as erro:
            return str(erro)

    return [consultar_eventos, comparar_jogadores, ranking_jogadores]


def perguntar(df, pergunta, match_id=None, usar_api=False):
    agente = create_agent(
        model=ia.modelo(), tools=criar_ferramentas(df, match_id, usar_api),
        system_prompt='Você é um assistente de análise de futebol. Responda em português '
                      'sobre a partida selecionada, usando as ferramentas para consultar os dados. '
                      'Para perguntas sobre quem teve mais passes ou finalizações, use o ranking. '
                      'Por exemplo, primeiro tempo corresponde ao período 1. '
                      'Para comparar jogadores, consulte a ferramenta de comparação. '
                      'Se a pergunta envolver mais de uma estatística, faça as consultas necessárias. '
                      'Informe os nomes e números encontrados, incluindo empates quando existirem. '
                      'Se faltar informação ou a consulta falhar, tente corrigir ou explique a limitação. '
                      'Não invente resultados.'
    )
    resultado = agente.invoke({'messages': [{'role': 'user', 'content': pergunta}]})
    mensagens = resultado['messages']
    if not any(m.type == 'tool' for m in mensagens):
        return 'Não consegui consultar os dados da partida. Tente outra pergunta.'
    return mensagens[-1].text
