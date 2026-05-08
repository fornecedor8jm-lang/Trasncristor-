import streamlit as st
import whisper
import os
import subprocess

# --- TESTE DE SISTEMA (DIAGNÓSTICO) ---
def checar_ffmpeg():
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True)
        return True
    except FileNotFoundError:
        return False

st.set_page_config(page_title="Transcritor Oficial", layout="centered")

st.title("🎙️ Transcritor de Vídeos")

# Verifica se o motor de áudio está instalado
if not checar_ffmpeg():
    st.error("🚨 ERRO: O motor FFmpeg não foi instalado. Verifique se existe o arquivo 'packages.txt' no seu GitHub com a palavra 'ffmpeg' escrita nele.")
    st.stop()

@st.cache_resource
def carregar_modelo():
    return whisper.load_model("tiny")

model = carregar_modelo()

st.write("### Escolha a fonte:")
escolha = st.radio("", ["YouTube", "Galeria"], horizontal=True)

# --- GALERIA ---
if escolha == "Galeria":
    arquivo = st.file_uploader("Selecione o vídeo", type=["mp4", "mov", "avi", "mkv", "mp3", "wav"])
    if arquivo and st.button("Transcrever Arquivo"):
        with st.spinner("Lendo arquivo..."):
            # Salva o arquivo localmente com nome limpo
            nome_temp = "video_temp.mp4"
            with open(nome_temp, "wb") as f:
                f.write(arquivo.read())
            
            try:
                # Transcrição
                resultado = model.transcribe(nome_temp)
                st.success("Pronto!")
                st.text_area("Texto extraído (Copie abaixo):", resultado["text"], height=300)
            except Exception as e:
                st.error(f"Erro na transcrição: {e}")
            finally:
                if os.path.exists(nome_temp):
                    os.remove(nome_temp)

# --- YOUTUBE ---
else:
    url = st.text_input("Cole o link do YouTube:")
    if st.button("Transcrever YouTube"):
        st.warning("Para o YouTube, se o vídeo for longo, o servidor gratuito pode travar. Se der erro, baixe o vídeo e use a opção 'Galeria'.")
        # Aqui você pode manter sua lógica de YouTube anterior ou usar a Galeria como principal