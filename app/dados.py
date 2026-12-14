from statsbombpy import sb


def carregar_partida(match_id):

    try:
        eventos = sb.events(match_id=int(match_id))
    except Exception as erro:
        raise ValueError(f'Não foi possível obter a partida {match_id}: {erro}') from erro

    if eventos.empty or 'type' not in eventos:
        print('Partida sem dados:', match_id)
        raise ValueError('Partida sem eventos disponíveis.')
    return eventos.sort_values('index').reset_index(drop=True)
