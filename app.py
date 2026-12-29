"""
Interface principal em Streamlit para o projeto "Ata Automática".

Fluxo:
1. Upload do áudio da reunião (.mp3, .wav, .m4a, .ogg).
2. Conversão para WAV 16kHz mono com FFmpeg.
3. Transcrição local gratuita com faster-whisper.
4. Geração da ata estruturada via Google Gemini (free tier).
5. Exibição da ata, transcrição bruta e download em .md.
"""

import tempfile
from pathlib import Path

import streamlit as st

from utils.audio_processor import converter_para_wav
from utils.transcriber import transcrever_audio
from utils.minutes_generator import gerar_ata

# ---------------------------------------------------------------------------
# Configuração da página (logo como ícone da aba do navegador)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Ata Automática",
    page_icon="logo.png",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        .block-container { padding-top: 2rem; }
        .stButton > button, .stDownloadButton > button { width: 100%; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Cabeçalho com a logo ao lado do título
# ---------------------------------------------------------------------------
col_logo, col_titulo = st.columns([1, 4], vertical_alignment="center")

with col_logo:
    st.image("logo.png", width=95)

with col_titulo:
    st.title("Ata Automática")

st.markdown(
    "Envie o áudio de uma reunião e receba uma **ata estruturada** com "
    "**resumo executivo**, **decisões**, **tarefas por responsável** e **próximos passos**."
)
st.caption(
    "100% gratuito — transcrição local com faster-whisper + geração da ata com Google Gemini (free tier). "
    "O áudio não sai do seu computador."
)

st.divider()

# ---------------------------------------------------------------------------
# Entradas
# ---------------------------------------------------------------------------
arquivo_audio = st.file_uploader(
    "1) Envie o áudio da reunião",
    type=["mp3", "wav", "m4a", "ogg"],
    help="Formatos aceitos: MP3, WAV, M4A, OGG.",
)

modelo_whisper = st.selectbox(
    "2) Qualidade da transcrição (modelo Whisper local)",
    options=["tiny", "base", "small"],
    index=1,
    help=(
        "tiny = mais rápido e menos preciso | "
        "base = equilíbrio (recomendado) | "
        "small = mais preciso e mais lento. "
        "Na primeira vez, o modelo é baixado automaticamente."
    ),
)

gerar = st.button("🚀 Gerar Ata", type="primary")

# ---------------------------------------------------------------------------
# Fluxo principal
# ---------------------------------------------------------------------------
if gerar:
    if arquivo_audio is None:
        st.warning("⚠️ Envie um arquivo de áudio antes de continuar.")
        st.stop()

    sufixo = Path(arquivo_audio.name).suffix.lower() or ".audio"

    with tempfile.TemporaryDirectory(prefix="ata_") as tmp_dir:
        tmp = Path(tmp_dir)
        caminho_original = tmp / f"entrada{sufixo}"
        caminho_wav = tmp / "audio_16k_mono.wav"

        # Salva o upload em disco temporário
        caminho_original.write_bytes(arquivo_audio.getvalue())

        with st.status("Processando a reunião...", expanded=True) as status:
            # Etapa 1: conversão com FFmpeg
            try:
                st.write("🎧 Convertendo áudio com FFmpeg...")
                converter_para_wav(str(caminho_original), str(caminho_wav))
            except Exception as exc:
                status.update(label="Erro na conversão do áudio", state="error")
                st.error(f"❌ {exc}")
                st.stop()

            # Etapa 2: transcrição local
            try:
                st.write(
                    f"📝 Transcrevendo localmente com Whisper (modelo '{modelo_whisper}')... "
                    "Isso pode levar alguns minutos."
                )
                transcricao = transcrever_audio(str(caminho_wav), modelo=modelo_whisper)
            except Exception as exc:
                status.update(label="Erro na transcrição", state="error")
                st.error(f"❌ {exc}")
                st.stop()

            # Etapa 3: geração da ata com Gemini
            try:
                st.write("🤖 Gerando ata estruturada com IA...")
                ata = gerar_ata(transcricao)
            except Exception as exc:
                status.update(label="Erro ao gerar a ata", state="error")
                st.error(f"❌ {exc}")
                st.stop()

            status.update(label="Ata gerada com sucesso!", state="complete")

    # -----------------------------------------------------------------------
    # Resultado
    # -----------------------------------------------------------------------
    st.divider()
    st.subheader("📋 Ata da Reunião")
    st.markdown(ata)

    st.download_button(
        label="⬇️ Baixar Ata em Markdown (.md)",
        data=ata,
        file_name="ata_reuniao.md",
        mime="text/markdown",
    )

    with st.expander("🔍 Ver transcrição bruta"):
        st.text(transcricao)

# ---------------------------------------------------------------------------
# Rodapé
# ---------------------------------------------------------------------------
st.divider()
st.caption(
    "Feito com Streamlit, FFmpeg, faster-whisper e Google Gemini (free tier). "
    "Arquivos temporários são apagados automaticamente."
)