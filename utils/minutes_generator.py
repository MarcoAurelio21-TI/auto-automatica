"""
Módulo responsável por gerar a ata estruturada da reunião usando
a API gratuita do Google Gemini (google-genai).

Carrega GEMINI_API_KEY de:
1. .env local (com caminho explícito para evitar problema do Python 3.13 + Streamlit).
2. st.secrets (Streamlit Community Cloud, se disponível).
"""

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from google import genai

# Carrega o .env com caminho explícito a partir da raiz do projeto
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

# Modelo estável do free tier (substitui o gemini-2.5-flash, que retorna 404
# para chaves novas).
MODELO_PADRAO = "gemini-3.5-flash-lite"


def _obter_api_key() -> str:
    """Obtém a chave GEMINI_API_KEY do .env ou de st.secrets."""
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        try:
            import streamlit as st

            if "GEMINI_API_KEY" in st.secrets:
                api_key = st.secrets["GEMINI_API_KEY"]
        except Exception:
            pass

    if not api_key:
        raise RuntimeError(
            "Chave GEMINI_API_KEY não encontrada. "
            "Crie um arquivo .env com GEMINI_API_KEY=... localmente "
            "ou configure em Settings > Secrets no Streamlit Community Cloud."
        )

    return api_key


def _montar_prompt(transcricao: str) -> str:
    """Monta o prompt estruturado de secretário executivo / gestor de projetos."""
    return f"""Você é um secretário executivo sênior e gestor de projetos experiente.
Sua tarefa é transformar a transcrição de uma reunião abaixo em uma ATA
profissional, objetiva e pronta para ser enviada aos participantes, em
português do Brasil e formatada em Markdown.

=========================
TRANSCRIÇÃO DA REUNIÃO
=========================
{transcricao}

=========================
INSTRUÇÕES DE SAÍDA
=========================
Retorne EXATAMENTE as quatro seções abaixo, nesta ordem, usando cabeçalhos Markdown (##):

## 1. Resumo Executivo
Um parágrafo objetivo (3 a 6 linhas) explicando o propósito da reunião
e os principais tópicos discutidos.

## 2. Decisões Tomadas
Lista com bullets das decisões concretas que foram tomadas durante a reunião.
Se nenhuma decisão clara foi tomada, diga isso explicitamente.

## 3. Tarefas e Responsáveis
Apresente uma tabela Markdown exatamente com estas colunas:

| Tarefa | Responsável | Prazo |
|---|---|---|
| Exemplo de tarefa | Nome da pessoa | DD/MM/AAAA |

Regras da tabela:
- Use "Não definido" quando o responsável ou o prazo não forem mencionados.
- Não invente responsáveis nem prazos que não apareçam na transcrição.
- Se não houver tarefas claras, coloque uma única linha: "| Nenhuma tarefa identificada | — | — |".

## 4. Próximos Passos / Pontos em Aberto
Lista com bullets dos assuntos que ficaram pendentes, dúvidas não resolvidas
ou próximos encontros/etapas mencionados.

Regras adicionais:
- Seja fiel à transcrição: não invente informações.
- Corrija erros óbvios de transcrição (nomes, termos técnicos) quando o contexto deixar claro.
- Seja direto e profissional, sem floreios.
- Use Markdown (títulos, bullets, negrito, tabela) para boa legibilidade.
"""


def gerar_ata(transcricao: str, modelo: Optional[str] = None) -> str:
    """
    Gera uma ata estruturada em Markdown a partir da transcrição.

    Parâmetros
    ----------
    transcricao : str
        Texto completo transcrito da reunião.
    modelo : str | None
        Nome do modelo Gemini (padrão: gemini-3.5-flash-lite).

    Retorna
    -------
    str
        Ata completa em Markdown.
    """
    if not transcricao or not transcricao.strip():
        raise ValueError("A transcrição está vazia.")

    api_key = _obter_api_key()
    nome_modelo = modelo or MODELO_PADRAO

    try:
        client = genai.Client(api_key=api_key)
        prompt = _montar_prompt(transcricao)

        resposta = client.models.generate_content(
            model=nome_modelo,
            contents=prompt,
        )

        texto = (getattr(resposta, "text", None) or "").strip()

        if not texto:
            raise RuntimeError(
                "A IA não retornou conteúdo. Tente novamente ou verifique o modelo configurado."
            )

        return texto

    except RuntimeError:
        raise
    except Exception as exc:
        mensagem = str(exc).lower()

        if "429" in mensagem or "rate" in mensagem or "quota" in mensagem:
            raise RuntimeError(
                "Limite de requisições da API gratuita atingido. "
                "Aguarde alguns minutos e tente novamente."
            ) from exc

        if "api key" in mensagem or "unauthorized" in mensagem or "permission" in mensagem:
            raise RuntimeError(
                "Chave GEMINI_API_KEY inválida ou sem permissão. "
                "Verifique o valor configurado no .env ou em Secrets."
            ) from exc

        if "not found" in mensagem and "model" in mensagem:
            raise RuntimeError(
                f"Modelo '{nome_modelo}' não encontrado ou indisponível no free tier. "
                "Use 'gemini-3.5-flash-lite'."
            ) from exc

        raise RuntimeError(f"Erro ao chamar a API Gemini: {exc}") from exc