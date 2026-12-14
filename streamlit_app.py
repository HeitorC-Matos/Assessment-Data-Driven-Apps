import pandas as pd
import streamlit as st
from app.dados import carregar_partida
from app import analise, ia, agente

st.set_page_config(page_title='Análise de futebol', layout='wide')
st.title('Análise de partidas de futebol')
st.sidebar.header('Partida')
match_id = st.sidebar.number_input('ID da partida', min_value=1, value=3869685, step=1)
st.sidebar.caption('Exemplo: 3869685 — Argentina x França (Copa de 2022).')
if st.sidebar.button('Carregar partida'):
    try:
        with st.spinner('Buscando eventos...'):
            st.session_state['dados'] = carregar_partida(match_id)
            st.session_state['id'] = match_id
    except Exception as erro:
        st.error(str(erro))
        st.session_state.pop('dados', None)

if 'dados' not in st.session_state or st.session_state.get('id') != match_id:
    st.info('Informe o ID e clique em Carregar partida.')
    st.stop()

df = st.session_state['dados']
placar = analise.placar(df)
resultado = []
for time in placar['gols']:
    resultado.append(time + ' ' + str(placar['gols'][time]))
texto_placar = ' x '.join(resultado)
st.subheader(texto_placar)
if placar['penaltis'] is not None:
    st.caption('Disputa de pênaltis: ' + ' x '.join(f'{t} {g}' for t, g in placar['penaltis'].items()))

estatisticas = pd.DataFrame(analise.estatisticas(df))
nomes = sorted(estatisticas['jogador'].tolist())
aba1, aba2, aba3, aba4 = st.tabs(['Eventos e resumo', 'Jogadores', 'Narração', 'Agente IA'])

with aba1:
    tipo = st.selectbox('Tipo de evento', ['Todos', 'Gol', 'Assistência', 'Cartão', 'Substituição', 'Pênalti (disputa)'])
    periodos = ['Todos', '1º tempo', '2º tempo', '1ª prorrogação', '2ª prorrogação', 'Pênaltis']
    periodo_escolhido = st.selectbox('Período', periodos)
    periodo = periodos.index(periodo_escolhido)
    eventos = analise.consultar_eventos(df, tipo, periodo)
    if eventos:
        st.dataframe(pd.DataFrame(eventos), hide_index=True, use_container_width=True)
    else:
        st.info('Nenhum evento encontrado.')
    st.subheader('Resumo da partida')
    if st.button('Gerar resumo'):
        try:
            st.write(ia.resumo(df))
        except Exception as erro:
            st.error(str(erro))

with aba2:
    st.subheader('Estatísticas dos jogadores')
    st.dataframe(estatisticas, hide_index=True, use_container_width=True)
    jogador = st.selectbox('Escolha um jogador', nomes)
    perfil = analise.perfil_jogador(df, jogador)
    st.dataframe(pd.DataFrame([perfil]), hide_index=True)
    if st.button('Analisar jogador com IA'):
        try:
            st.write(ia.analisar_jogador(perfil))
        except Exception as erro:
            st.error(str(erro))
    metrica = st.selectbox('Estatística para o gráfico', ['passes', 'passes_certos', 'finalizacoes', 'desarmes', 'gols', 'assistencias'])
    st.bar_chart(estatisticas.nlargest(10, metrica).set_index('jogador')[[metrica]])
    st.subheader('Comparação')
    c1, c2 = st.columns(2)
    jogador1 = c1.selectbox('Jogador 1', nomes)
    jogador2 = c2.selectbox('Jogador 2', nomes, index=min(1, len(nomes)-1))
    if jogador1 == jogador2:
        st.info('Escolha dois jogadores diferentes.')
    else:
        comparacao = pd.DataFrame(analise.comparar_jogadores(df, jogador1, jogador2))
        st.dataframe(comparacao, hide_index=True)
        st.bar_chart(comparacao.set_index('jogador')[['passes', 'finalizacoes', 'desarmes']])
    st.caption('Minutos estimados por escalação, substituições e cartões; sem acréscimos. Desarmes: tackles bem-sucedidos.')

with aba3:
    estilo = st.radio('Estilo', ['formal', 'humoristico', 'tecnico'], horizontal=True)
    if st.button('Gerar narração'):
        try:
            st.write(ia.narracao(df, estilo))
        except Exception as erro:
            st.error(str(erro))

with aba4:
    st.write('Pergunte sobre os dados da partida selecionada.')
    st.caption('Exemplo: Quem deu mais passes no primeiro tempo?')
    usar_api = st.checkbox('Consultar a API ao comparar jogadores')
    pergunta = st.text_input('Pergunta')
    if st.button('Perguntar ao agente') and pergunta.strip():
        try:
            with st.spinner('Consultando os dados...'):
                resposta = agente.perguntar(df, pergunta, match_id, usar_api)
            st.write(resposta)
        except Exception as erro:
            st.error(str(erro))

st.caption('Fonte: StatsBomb Open Data. Textos de IA devem ser conferidos com os dados.')

