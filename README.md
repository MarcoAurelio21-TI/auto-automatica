<p align="center">
  <img src="logo.png" alt="Logo Ata Automática" width="150">
</p>

<h1 align="center">📝 Ata Automática</h1>

<p align="center">
  Transforme o áudio da sua reunião em uma ata profissional pronta para enviar, usando transcrição local gratuita e Inteligência Artificial.
</p>

> 💡 **100% Gratuito:** sem cartão de crédito, sem APIs pagas e com o áudio processado localmente na sua máquina.

---

## 📋 Índice

- [Sobre o Projeto](#-sobre-o-projeto)
- [Funcionalidades](#-funcionalidades)
- [Como Funciona (Arquitetura)](#-como-funciona-arquitetura)
- [Tecnologias Utilizadas](#-tecnologias-utilizadas)
- [Estrutura do Projeto](#-estrutura-do-projeto)
- [Arquivos de Configuração](#-arquivos-de-configuração)
- [Pré-requisitos](#-pré-requisitos)
- [Como Rodar Localmente](#-como-rodar-localmente)
- [Testando a Aplicação](#-testando-a-aplicação)
- [Publicando no GitHub com Segurança](#-publicando-no-github-com-segurança)
- [Solução de Problemas Comuns (Troubleshooting)](#-solução-de-problemas-comuns-troubleshooting)
- [Segurança e Privacidade](#-segurança-e-privacidade)
- [Roadmap / Melhorias Futuras](#-roadmap--melhorias-futuras)
- [Licença](#-licença)

---

## 🎯 Sobre o Projeto

Escrever atas de reunião manualmente consome tempo e frequentemente faz com que decisões importantes ou prazos de tarefas passem despercebidos.

O **Ata Automática** resolve esse problema com um fluxo **100% gratuito**: basta enviar a gravação da reunião (`.mp3`, `.wav`, `.m4a`, `.ogg`, etc.), e o sistema converte o áudio com FFmpeg, faz a transcrição localmente na sua máquina com Whisper (`faster-whisper`) e utiliza a camada gratuita do Google Gemini para gerar uma ata clara, organizada e pronta para compartilhar.

---

## ✨ Funcionalidades

- **Processamento de Áudio com FFmpeg:** conversão e normalização automática para `.wav` (16 kHz, mono) para garantir melhor qualidade na transcrição.
- **Transcrição 100% Local e Gratuita:** utilização do Whisper (`faster-whisper`) rodando diretamente na CPU local (`int8`), sem limites de minutos pagos.
- **Geração de Ata Estruturada com IA:**
  - 📌 **Resumo Executivo:** objetivo e principais pontos discutidos.
  - ✅ **Decisões Tomadas:** lista clara do que foi definido.
  - 📋 **Tarefas e Responsáveis:** tabela com tarefa, responsável e prazo (quando mencionado).
  - ⏭️ **Próximos Passos / Pontos em Aberto.**
- **Interface Simples e Interativa:** upload de áudio, visualização da ata formatada em Markdown, transcrição bruta expansível e botão para download da ata em `.md`.
- **Suporte a Modelo Local:** leitura automática da pasta `models/faster-whisper-base/`, evitando novos downloads a cada execução.

---

## ⚙️ Como Funciona (Arquitetura)

1. **Upload (`app.py`):** o usuário envia o arquivo de áudio da reunião pela interface do Streamlit.
2. **Conversão (`temp/` + FFmpeg):** o áudio é salvo temporariamente e convertido para WAV 16 kHz mono.
3. **Transcrição (`models/` + Whisper):** o modelo local do Whisper lê o áudio convertido e gera o texto completo da reunião em português.
4. **Análise e Formatação (`utils/` + Gemini API):** a transcrição é enviada com um prompt estruturado para a API gratuita do Google Gemini (`google-genai`).
5. **Resultado (`app.py`):** a ata pronta é exibida na tela e pode ser baixada em `.md`.

---

## 🛠️ Tecnologias Utilizadas

| Tecnologia | Função no Projeto | Custo |
|---|---|---|
| **Python 3.13+** | Linguagem principal de desenvolvimento | Gratuito |
| **Streamlit** | Interface web local interativa | Gratuito |
| **FFmpeg** | Conversão e normalização de arquivos de áudio | Gratuito |
| **Whisper (`faster-whisper`)** | Transcrição de áudio para texto (execução local) | Gratuito |
| **Google Gemini API (`google-genai`)** | Geração da ata estruturada (Free Tier) | Gratuito |
| **python-dotenv** | Leitura segura da chave `GEMINI_API_KEY` no arquivo `.env` | Gratuito |

---

## 📁 Estrutura do Projeto

```text
auto-automatica/
├── .venv/              # Ambiente virtual Python (local, ignorado pelo Git)
├── models/             # Cache/arquivos dos modelos locais do Whisper
│   └── faster-whisper-base/
├── temp/               # Arquivos temporários de áudio durante o processamento
├── utils/              # Módulos auxiliares (áudio, transcrição e geração da ata)
│   ├── __init__.py
│   ├── audio_processor.py
│   ├── transcriber.py
│   └── minutes_generator.py
├── .env                # Variáveis de ambiente com a chave real (NÃO subir ao GitHub)
├── .env.example        # Modelo de configuração com placeholder (seguro para o GitHub)
├── .gitignore          # Regras de arquivos/pastas ignorados pelo Git
├── app.py              # Interface principal da aplicação em Streamlit
├── LICENSE             # Licença do projeto
├── logo.png            # Identidade visual do projeto
├── README.md           # Documentação completa do repositório
└── requirements.txt    # Dependências Python do projeto
```

### Papel dos principais diretórios e arquivos

- **`app.py`:** ponto de entrada do Streamlit. Gerencia o upload do áudio, o progresso do processamento, a logo e a exibição/download da ata.
- **`utils/`:** concentra a lógica do sistema separada em módulos:
  - `audio_processor.py`: conversão com FFmpeg.
  - `transcriber.py`: transcrição local com `faster-whisper` (lê primeiro de `models/faster-whisper-base/`).
  - `minutes_generator.py`: integração com o Gemini e leitura da chave.
- **`models/`:** armazena os modelos locais do Whisper (`faster-whisper-base/`) para evitar novos downloads.
- **`temp/`:** pasta de apoio para arquivos temporários de áudio.
- **`logo.png`:** identidade visual exibida no cabeçalho do app e no topo deste README.
- **`.env`:** contém a chave real `GEMINI_API_KEY` (uso exclusivamente local).
- **`.env.example`:** modelo com placeholder para orientar quem clonar o repositório.
- **`.gitignore`:** bloqueia o envio de `.env`, `.venv/`, `models/`, `temp/` e caches.
- **`requirements.txt`:** dependências Python do projeto.

> ⚠️ **Atenção:** as pastas `.venv/`, `models/`, `temp/` e o arquivo `.env` são destinados ao uso local e **devem permanecer no `.gitignore`** para não expor chaves nem tentar subir o `model.bin` (138 MB) ao GitHub.

---

## 📄 Arquivos de Configuração

### `requirements.txt`
```txt
streamlit
faster-whisper
google-genai>=2.3.0
python-dotenv
av<19
```

### `.env.example` (nunca coloque a chave real aqui)
```env
# Copie este arquivo para ".env" e substitua pelo valor real da sua chave.
# Obtenha sua chave gratuita em: https://aistudio.google.com/app/apikey
GEMINI_API_KEY=sua_chave_gratuita_do_google_ai_studio_aqui
```

### `.gitignore`
```gitignore
.env
.streamlit/secrets.toml
.venv/
venv/
models/
temp/
__pycache__/
*.pyc
*.pyo
.DS_Store
Thumbs.db
```

---

## 💻 Pré-requisitos

Antes de executar o projeto, você precisará de:

- **Python 3.13 ou superior** instalado.
- **FFmpeg** instalado e disponível no `PATH` do sistema:
  ```powershell
  winget install Gyan.FFmpeg
  ```
  *(Após instalar, **feche e abra novamente** o terminal/VS Code).*
- Uma chave gratuita da **Google Gemini API**, gerada no [Google AI Studio](https://aistudio.google.com/app/apikey).

---

## 🚀 Como Rodar Localmente

### 1. Clone o repositório
```bash
git clone https://github.com/MarcoAurelio21-TI/auto-automatica.git
cd auto-automatica
```

### 2. Crie e ative o ambiente virtual

**No Windows (CMD):**
```cmd
python -m venv .venv
.\.venv\Scripts\activate.bat
```

**No Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**No Linux / macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

> O prompt deve exibir `(.venv)` no início.

### 3. Instale as dependências
```cmd
pip install -r requirements.txt
```

### 4. Configure sua chave gratuita do Gemini
Copie o arquivo `.env.example` e renomeie a cópia para `.env`. Abra o `.env` e coloque sua chave real (sem aspas e sem espaços):
```env
GEMINI_API_KEY=sua_chave_gratuita_aqui
```

### 5. Execute a aplicação
```cmd
python -m streamlit run app.py
```
O navegador abrirá automaticamente em `http://localhost:8501`.

---

## 🧪 Testando a Aplicação

1. Com o app aberto no navegador, faça o upload de um arquivo de áudio de reunião (`.mp3`, `.wav`, `.m4a` ou `.ogg`).
2. Selecione o modelo Whisper desejado:
   - `tiny`: mais rápido (bom para testes rápidos).
   - `base`: equilíbrio recomendado entre velocidade e precisão.
   - `small`: mais preciso (mais lento em CPU).
3. Clique em **🚀 Gerar Ata** e acompanhe as 3 etapas:
   - 🎧 Convertendo áudio com FFmpeg...
   - 📝 Transcrevendo localmente com Whisper...
   - 🤖 Gerando ata estruturada com IA...
4. Ao finalizar, visualize a ata em Markdown, abra a transcrição bruta no expander e baixe o arquivo `.md`.

> 💡 **Dica:** se você já baixou o modelo manualmente para `models/faster-whisper-base/`, ele será carregado direto do disco, sem depender do Hugging Face.

---

## ☁️ Publicando no GitHub com Segurança

O arquivo `model.bin` tem cerca de **138 MB** e excede o limite de **100 MB** do GitHub, além de o `.env` conter sua chave real. Por isso, **não envie `models/` nem `.env`** para o repositório.

- Se precisar manter uma pasta limpa para o Git (`auto-automatica-limpo`), copie apenas os arquivos leves (`app.py`, `utils/`, `requirements.txt`, `logo.png`, `README.md`, `LICENSE`, `.env.example`, `.gitignore`) e faça o push de dentro dela.
- Confirme sempre que o `.env.example` contém **apenas o placeholder** (o GitHub bloqueia o push se detectar chave real com erro `GH013`).
- Utilize repositórios com **SHA-1** (padrão do Git/GitHub). Repositórios em SHA-256 são incompatíveis com o push em SHA-1.

---

## 🔧 Solução de Problemas Comuns (Troubleshooting)

| Problema | Causa provável | Solução |
|---|---|---|
| **`ffmpeg` não encontrado** | FFmpeg não instalado ou terminal antigo | Instale com `winget install Gyan.FFmpeg`, feche e reabra o VS Code e confirme com `ffmpeg -version`. |
| **`Get-Location` não reconhecido** | Terminal está em CMD e não PowerShell | Use comandos do CMD (`cd`, `dir`, `activate.bat`). |
| **Erro de chave da API** | `.env` fora da raiz, nome errado ou chave inválida | Confirme `.env` na raiz com `GEMINI_API_KEY=...` (sem aspas). Se necessário, gere nova chave no Google AI Studio. |
| **`429 Too Many Requests` no Hugging Face** | Limite de download automático do modelo | Baixe manualmente `config.json`, `model.bin`, `preprocessor_config.json`, `tokenizer.json` e `vocabulary.txt` de `Systran/faster-whisper-base` e coloque em `models/faster-whisper-base/`. O `preprocessor_config.json` pode ser obtido em `openai/whisper-base`. |
| **`open() got an unexpected keyword argument 'metadata_errors'`** | Incompatibilidade do `av` v19 com `faster-whisper` | Execute `pip install "av<19"` dentro do `.venv` e reinicie o app. |
| **`404 NOT_FOUND` no modelo Gemini** | `gemini-2.5-flash` descontinuado para novas chaves | Use `gemini-3.5-flash-lite` (já configurado no código) e atualize o SDK: `pip install --upgrade "google-genai>=2.3.0"`. |
| **`GH001: File ... exceeds 100.00 MB`** | `model.bin` dentro da pasta que está indo para o Git | Mantenha `models/` no `.gitignore` e faça o push a partir de uma cópia sem a pasta `models/`. |
| **`GH013: Push cannot contain secrets`** | Chave real no `.env.example` ou em algum commit | Substitua pelo placeholder, rode `git commit --amend --all` e revogue a chave exposta. |
| **`does not support this repository's hash algorithm`** | Repositório remoto em SHA-256 e local em SHA-1 | Crie um novo repositório no GitHub usando **SHA-1** (padrão) e faça o push para ele. |
| **Áudio muito longo demorando em CPU** | Processamento local no processador | Prefira os modelos `tiny` ou `base`. |
| **Logo não aparece** | Arquivo ausente ou nome diferente | Confirme que a imagem está salva como `logo.png` na raiz do projeto. |

---

## 🔒 Segurança e Privacidade

- **Nunca envie** o arquivo `.env` com sua chave real para repositórios públicos no GitHub.
- Caso sua chave seja exposta acidentalmente (em print, terminal, commit ou conversa), **revogue-a imediatamente** no Google AI Studio e gere uma nova.
- A transcrição do áudio é feita **100% localmente** na sua máquina pelo Whisper; apenas o texto transcrito é enviado para a API do Gemini para montagem da ata.
- Os arquivos temporários de áudio são apagados automaticamente após o processamento.

---

## 🗺️ Roadmap / Melhorias Futuras

- [ ] Identificação automática de diferentes falantes (*speaker diarization*).
- [ ] Exportação direta da ata em formato `.pdf` e `.docx`.
- [ ] Suporte a transcrição e resumo totalmente offline usando Ollama.
- [ ] Envio automático da ata por e-mail ao final do processamento.

---

## 📝 Licença

Este projeto é distribuído sob licença de código aberto. Consulte o arquivo `LICENSE` para mais informações.