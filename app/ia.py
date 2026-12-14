import json
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from app.analise import placar, eventos_principais

load_dotenv()


def modelo():
    chave = os.getenv('GOOGLE_API_KEY')
    if not chave:
        raise RuntimeError('Informe a chave do Gemini no arquivo .env.')
    return ChatGoogleGenerativeAI(model=os.getenv('GEMINI_MODEL', 'gemini-3.8-flash'),
                                  api_key=chave, vertexai=False)


def gerar_texto(instrucao, dados):
    prompt = ('Você é um analista de futebol. Escreva em português, de forma clara. '
              'Use somente as informações fornecidas. Se faltar algum dado, não faça suposições. '
              'Não misture os gols da partida com os da disputa de pênaltis.\n'
              'Tarefa: ' + instrucao + '\nDados da análise:\n'
              + json.dumps(dados, ensure_ascii=False))
    try:
        resposta = modelo().invoke(prompt).text
        if not resposta:
            raise RuntimeError('Resposta vazia.')
        return resposta
    except Exception as erro:
        raise RuntimeError('Erro ao consultar a IA: ' + str(erro)) from erro


def resumo(df):
    dados = {'placar': placar(df), 'eventos': eventos_principais(df)}
    return gerar_texto('Faça um resumo em até dois parágrafos. Comece pelo placar e pelo resultado, '
                       'depois destaque os gols, assistências e outros lances relevantes em ordem de tempo.', dados)


def narracao(df, estilo):
    if estilo == 'formal':
        descricao = 'formal, com tom jornalístico, sem gírias e sem exageros'
    elif estilo == 'humoristico':
        descricao = 'humorístico, com comparações leves e descontraídas, sem inventar acontecimentos'
    elif estilo == 'tecnico':
        descricao = 'técnico, relacionando os principais lances ao resultado, sem supor táticas não informadas'
    else:
        raise ValueError('Estilo inválido.')
    dados = {'placar': placar(df), 'eventos': eventos_principais(df)}
    return gerar_texto('Narre o jogo em ordem cronológica, em até três parágrafos, em um estilo ' + descricao, dados)


def analisar_jogador(perfil):
    return gerar_texto('Identifique o jogador e sua equipe. Comente os passes, finalizações, desarmes e participação '
                       'na partida em um parágrafo, citando os números disponíveis.', perfil)
