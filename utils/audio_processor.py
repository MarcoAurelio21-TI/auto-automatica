"""
Módulo responsável por converter e normalizar áudios usando FFmpeg.

Converte qualquer formato suportado (.mp3, .wav, .m4a, .ogg, etc.)
para WAV 16 kHz, mono, PCM 16-bit — formato ideal para o Whisper.
"""

import shutil
import subprocess
from pathlib import Path


def _verificar_ffmpeg() -> None:
    """Garante que o FFmpeg está instalado e acessível no PATH."""
    if shutil.which("ffmpeg") is None:
        raise RuntimeError(
            "FFmpeg não encontrado no sistema. "
            "No Windows, instale com: winget install Gyan.FFmpeg — "
            "depois FECHE e REABRA o VS Code/terminal para atualizar o PATH."
        )


def converter_para_wav(caminho_entrada: str, caminho_saida: str) -> str:
    """
    Converte um arquivo de áudio para WAV 16kHz mono usando FFmpeg.

    Parâmetros
    ----------
    caminho_entrada : str
        Caminho do arquivo de áudio original.
    caminho_saida : str
        Caminho onde o WAV normalizado será salvo.

    Retorna
    -------
    str
        Caminho do arquivo WAV gerado.
    """
    _verificar_ffmpeg()

    entrada = Path(caminho_entrada)
    saida = Path(caminho_saida)

    if not entrada.exists():
        raise ValueError(f"Arquivo de áudio não encontrado: {entrada}")

    saida.parent.mkdir(parents=True, exist_ok=True)

    comando = [
        "ffmpeg",
        "-y",                  # sobrescreve a saída se existir
        "-i", str(entrada),    # arquivo de entrada
        "-ar", "16000",        # 16 kHz (ideal para Whisper)
        "-ac", "1",            # mono
        "-c:a", "pcm_s16le",   # PCM 16-bit
        str(saida),
    ]

    try:
        subprocess.run(
            comando,
            capture_output=True,
            text=True,
            check=True,
        )
    except subprocess.CalledProcessError as exc:
        detalhe = (exc.stderr or "").strip().splitlines()
        resumo = detalhe[-1] if detalhe else str(exc)
        raise RuntimeError(f"Falha ao converter áudio com FFmpeg: {resumo}") from exc

    if not saida.exists() or saida.stat().st_size == 0:
        raise RuntimeError("O FFmpeg não gerou um arquivo WAV válido.")

    return str(saida)