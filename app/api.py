from typing import Literal
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from app.dados import carregar_partida
from app import analise, ia

app = FastAPI(title='Análise de futebol')


class Placar(BaseModel):
    gols: dict[str, int]
    penaltis: dict[str, int] | None


class Resumo(BaseModel):
    match_id: int
    placar: Placar
    resumo: str


class Perfil(BaseModel):
    jogador: str
    time: str
    passes: int = Field(ge=0)
    passes_certos: int = Field(ge=0)
    finalizacoes: int = Field(ge=0)
    desarmes: int = Field(ge=0)
    gols: int = Field(ge=0)
    assistencias: int = Field(ge=0)
    minutos: float | None = Field(ge=0)
    analise: str | None = None


class Narracao(BaseModel):
    estilo: str
    narracao: str


def executar(funcao, *args):
    try:
        return funcao(*args)
    except (ValueError, RuntimeError) as erro:
        status = 400 if isinstance(erro, ValueError) else 503
        raise HTTPException(status, str(erro)) from erro


@app.get('/match_summary', response_model=Resumo)
def match_summary(match_id: int = Query(gt=0)):
    """Resume a partida. Exemplo de ID: 3869685."""
    df = executar(carregar_partida, match_id)
    return {'match_id': match_id, 'placar': executar(analise.placar, df),
            'resumo': executar(ia.resumo, df)}


@app.get('/player_profile', response_model=Perfil)
def player_profile(match_id: int = Query(gt=0), player_name: str = Query(min_length=1), com_ia: bool = False):
    """Consulta um jogador. Exemplo de nome: Messi."""
    df = executar(carregar_partida, match_id)
    perfil = executar(analise.perfil_jogador, df, player_name)
    if com_ia:
        perfil['analise'] = executar(ia.analisar_jogador, perfil)
    return perfil


@app.get('/narration', response_model=Narracao)
def narration(match_id: int = Query(gt=0), estilo: Literal['formal', 'humoristico', 'tecnico'] = 'formal'):
    df = executar(carregar_partida, match_id)
    return {'estilo': estilo, 'narracao': executar(ia.narracao, df, estilo)}


@app.get('/compare', response_model=list[Perfil])
def compare(match_id: int = Query(gt=0), jogador1: str = Query(min_length=1), jogador2: str = Query(min_length=1)):
    df = executar(carregar_partida, match_id)
    return executar(analise.comparar_jogadores, df, jogador1, jogador2)
