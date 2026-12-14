import unicodedata
import pandas as pd


def coluna(df, nome):
    return df.get(nome, pd.Series(None, index=df.index, dtype=object))


def jogo(df):
    # Período 5 é a disputa de pênaltis, não entra nas estatísticas do jogo.
    return df[df['period'].isin([1, 2, 3, 4])]


def equipes(df):
    times = df.loc[df['type'] == 'Starting XI', 'team'].dropna().unique().tolist()
    if len(times) != 2:
        times = df['team'].dropna().unique().tolist()
    if len(times) != 2:
        raise ValueError('Não foi possível identificar as duas equipes.')
    return times


def placar(df):
    times = equipes(df)
    gols = {}
    penaltis = {}
    chutes_a_gol = (df['type'] == 'Shot') & (coluna(df, 'shot_outcome') == 'Goal')
    gols_partida = df[(chutes_a_gol | (df['type'] == 'Own Goal For')) & df['period'].isin([1, 2, 3, 4])]
    gols_disputa = df[chutes_a_gol & (df['period'] == 5)]
    for time in times:
        gols[time] = int((gols_partida['team'] == time).sum())
        penaltis[time] = int((gols_disputa['team'] == time).sum())
    return {'gols': gols, 'penaltis': penaltis if (df['period'] == 5).any() else None}


def eventos_principais(df):
    lista = []
    for _, e in df.iterrows():
        tipo = e['type']
        categoria = None
        detalhe = ''
        if tipo == 'Shot':
            resultado = e.get('shot_outcome', '')
            if e['period'] == 5:
                categoria = 'Pênalti (disputa)'
                detalhe = 'Convertido' if resultado == 'Goal' else str(resultado)
            elif resultado == 'Goal':
                categoria = 'Gol'
        elif tipo == 'Own Goal For':
            categoria = 'Gol'
            detalhe = 'Gol contra a favor da equipe indicada'
        elif tipo == 'Pass' and e.get('pass_goal_assist') == True:
            categoria = 'Assistência'
        elif tipo in ('Foul Committed', 'Bad Behaviour'):
            cartao = e.get('foul_committed_card' if tipo == 'Foul Committed' else 'bad_behaviour_card')
            if pd.notna(cartao):
                categoria = 'Cartão'
                detalhe = str(cartao)
        elif tipo == 'Substitution':
            categoria = 'Substituição'
            detalhe = 'Entrou: ' + str(e.get('substitution_replacement', ''))
        if categoria:
            lista.append({'minuto': int(e['minute']), 'periodo': int(e['period']),
                          'evento': categoria, 'time': str(e['team']),
                          'jogador': str(e['player']) if pd.notna(e.get('player')) else '',
                          'detalhe': detalhe})
    return lista


def _minuto(e):
    limites = [0, 45, 90, 105, 120]
    periodo = int(e['period'])
    minuto = float(e['minute']) + float(e.get('second', 0)) / 60
    return min(limites[periodo], max(limites[periodo - 1], minuto))


def participacao(df):
    # Estimativa sem acréscimos, a partir dos titulares, substituições e expulsões.
    eventos = jogo(df)
    fim = 120 if (eventos['period'] >= 3).any() else 90
    ativos = {}
    jogadores = {}
    for _, e in eventos.iterrows():
        tipo = e['type']
        if tipo == 'Starting XI':
            t = e.get('tactics')
            if isinstance(t, dict):
                for item in t.get('lineup', []):
                    p = item['player']
                    nome = p['name']
                    jogadores[nome] = {'time': e['team'], 'minutos': 0.0}
                    ativos[nome] = 0.0
        elif tipo == 'Substitution':
            saiu = e.get('player')
            entrou = e.get('substitution_replacement')
            minuto = _minuto(e)
            if saiu in ativos:
                jogadores[saiu]['minutos'] += minuto - ativos.pop(saiu)
            if pd.notna(entrou):
                jogadores.setdefault(entrou, {'time': e['team'], 'minutos': 0.0})
                ativos[entrou] = minuto
        elif tipo in ('Foul Committed', 'Bad Behaviour'):
            cartao = e.get('foul_committed_card' if tipo == 'Foul Committed' else 'bad_behaviour_card')
            nome = e.get('player')
            if nome in ativos and cartao in ('Red Card', 'Second Yellow'):
                jogadores[nome]['minutos'] += _minuto(e) - ativos.pop(nome)
    for nome, inicio in ativos.items():
        jogadores[nome]['minutos'] += fim - inicio
    # Se a escalação estiver incompleta, os minutos ficam sem valor.
    for nome, grupo in eventos.dropna(subset=['player']).groupby('player'):
        if nome not in jogadores:
            jogadores[nome] = {'time': grupo.iloc[0]['team'], 'minutos': None}
    return jogadores


def _normalizar(texto):
    return ''.join(c for c in unicodedata.normalize('NFKD', texto.lower().strip())
                   if not unicodedata.combining(c))


def resolver_jogador(nomes, busca):
    if busca in nomes:
        return busca
    palavras = _normalizar(busca).split()
    if not palavras:
        raise ValueError('Informe o nome do jogador.')
    encontrados = []
    for nome in nomes:
        partes = _normalizar(nome).split()
        if all(palavra in partes for palavra in palavras):
            encontrados.append(nome)
    if len(encontrados) == 1:
        return encontrados[0]
    if encontrados:
        raise ValueError('Informe um nome mais completo.')
    raise ValueError('Jogador não encontrado: ' + busca)


def estatisticas(df, periodo=0):
    if periodo not in (0, 1, 2, 3, 4):
        raise ValueError('Período inválido. Use 0 para toda a partida ou 1 a 4.')
    jogadores = participacao(df)
    eventos = jogo(df)
    if periodo:
        eventos = eventos[eventos['period'] == periodo]
    linhas = []
    for nome, info in jogadores.items():
        e = eventos[eventos['player'] == nome]
        passes = e[e['type'] == 'Pass']
        chutes = e[e['type'] == 'Shot']
        desarmes = e[(e['type'] == 'Duel') & (coluna(e, 'duel_type') == 'Tackle')
                     & coluna(e, 'duel_outcome').isin(['Won', 'Success', 'Success In Play', 'Success Out'])]
        linhas.append({'jogador': nome, 'time': info['time'], 'passes': len(passes),
                       'passes_certos': int(coluna(passes, 'pass_outcome').isna().sum()),
                       'finalizacoes': len(chutes), 'desarmes': len(desarmes),
                       'gols': int((coluna(chutes, 'shot_outcome') == 'Goal').sum()),
                       'assistencias': int((coluna(passes, 'pass_goal_assist') == True).sum()),
                       'minutos': round(info['minutos'], 1) if info['minutos'] is not None else None})
    return linhas


def buscar_perfil(dados, nome):
    nomes = [jogador['jogador'] for jogador in dados]
    nome = resolver_jogador(nomes, nome)
    for jogador in dados:
        if jogador['jogador'] == nome:
            return jogador
    raise ValueError('Jogador não encontrado.')


def perfil_jogador(df, nome):
    return buscar_perfil(estatisticas(df), nome)


def comparar_jogadores(df, jogador1, jogador2):
    dados = estatisticas(df)
    return [buscar_perfil(dados, jogador1), buscar_perfil(dados, jogador2)]


def ranking(df, estatistica, periodo=0):
    opcoes = ['passes', 'passes_certos', 'finalizacoes', 'desarmes', 'gols', 'assistencias']
    if estatistica not in opcoes:
        raise ValueError('Estatística inválida: ' + ', '.join(opcoes))
    dados = pd.DataFrame(estatisticas(df, periodo))
    dados = dados.sort_values(estatistica, ascending=False)
    return dados[['jogador', 'time', estatistica]].to_dict('records')


def consultar_eventos(df, tipo='Todos', periodo=0):
    if periodo not in (0, 1, 2, 3, 4, 5):
        raise ValueError('Período inválido.')
    if tipo not in ('Todos', 'Gol', 'Assistência', 'Cartão', 'Substituição', 'Pênalti (disputa)'):
        raise ValueError('Tipo de evento inválido.')
    eventos = eventos_principais(df)
    resultado = []
    for evento in eventos:
        if tipo != 'Todos' and evento['evento'] != tipo:
            continue
        if periodo != 0 and evento['periodo'] != periodo:
            continue
        resultado.append(evento)
    return resultado
