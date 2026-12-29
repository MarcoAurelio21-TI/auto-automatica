"""
Módulo responsável por transcrever áudio localmente usando faster-whisper.

Execução 100% gratuita e local (CPU), sem enviar áudio para a nuvem.
Primeiro tenta carregar o modelo da pasta local:
    models/faster-whisper-<nome>/
Se não existir, tenta baixar automaticamente do Hugging Face.
"""

from pathlib import Path

from faster_whisper import WhisperModel

# Raiz do projeto (pasta que contém app.py)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Cache do modelo em memória para não recarregar a cada chamada
_MODEL_CACHE = {}


def _carregar_modelo(modelo: str) -> WhisperModel:
    """Carrega (e faz cache) do modelo Whisper em CPU com int8."""
    if modelo in _MODEL_CACHE:
        return _MODEL_CACHE[modelo]

    # Caminho local opcional: auto-automatica/models/faster-whisper-base
    pasta_local = PROJECT_ROOT / "models" / f"faster-whisper-{modelo}"
    origem = str(pasta_local) if pasta_local.exists() else modelo

    try:
        _MODEL_CACHE[modelo] = WhisperModel(
            origem,
            device="cpu",
            compute_type="int8",
        )
    except Exception as exc:
        raise RuntimeError(
            f"Não foi possível carregar o modelo Whisper '{modelo}'. "
            f"Se o download automático estiver bloqueado (erro 429), baixe manualmente "
            f"os arquivos de Systran/faster-whisper-{modelo} e coloque em: {pasta_local}. "
            f"Detalhe: {exc}"
        ) from exc

    return _MODEL_CACHE[modelo]


def transcrever_audio(caminho_wav: str, modelo: str = "base") -> str:
    """
    Transcreve um arquivo WAV em português usando faster-whisper localmente.

    Parâmetros
    ----------
    caminho_wav : str
        Caminho do arquivo WAV (16kHz mono).
    modelo : str
        Nome do modelo Whisper: "tiny", "base" ou "small". Padrão: "base".

    Retorna
    -------
    str
        Texto completo da transcrição.
    """
    caminho = Path(caminho_wav)
    if not caminho.exists():
        raise ValueError(f"Arquivo WAV não encontrado: {caminho}")

    try:
        whisper = _carregar_modelo(modelo)

        segments, info = whisper.transcribe(
            str(caminho),
            language="pt",
            beam_size=5,
            vad_filter=True,  # remove silêncios longos
        )

        partes = []
        for segment in segments:
            texto = segment.text.strip()
            if texto:
                partes.append(texto)

        transcricao = "\n".join(partes).strip()

        if not transcricao:
            raise ValueError(
                "Nenhuma fala foi detectada no áudio. "
                "Verifique se o volume está adequado e se há voz na gravação."
            )

        return transcricao

    except ValueError:
        raise
    except Exception as exc:
        raise RuntimeError(f"Erro ao transcrever o áudio: {exc}") from exc