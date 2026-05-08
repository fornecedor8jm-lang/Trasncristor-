import streamlit as st
import whisper
import yt_dlp
import os
from youtube_transcript_api import YouTubeTranscriptApi

# Configurações iniciais da página
st.set_page_config(page_title="Transcritor Digital", page_icon="🎙️")

st.title("🎙️ Transcritor de Vídeos")
st.markdown("Converta vídeos do **YouTube** ou da sua **Galeria** em texto rapidamente.")

# Função para carregar o modelo de IA (Cache para não carregar toda hora)
@st.cache_resource
def load_model():
    # Modelo 'tiny' é ideal para servidores gratuitos (mais rápido)
    return whisper.load_model("tiny")

model = load_model()

# Função para baixar áudio do YouTube
def get_youtube_audio(url):
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': 'audio_temp.%(ext)s',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    return "audio_temp.mp3"

# Escolha da fonte
option = st.sidebar.selectbox("De onde vem o vídeo?", ["YouTube", "Minha Galeria"])

transcription = ""

if option == "YouTube":
    url = st.text_input("Cole o link do YouTube aqui:")
    if st.button("Transcrever Link"):
        if url:
            with st.spinner("Processando áudio do YouTube..."):
                try:
                    # Tenta pegar legenda pronta (muito mais rápido)
                    video_id = url.split("v=")[-1].split("&")[0]
                    transcript_list = YouTubeTranscriptApi.get_transcript(video_id, languages=['pt', 'en'])
                    transcription = " ".join([t['text'] for t in transcript_list])
                except:
                    # Se não tiver legenda, usa a IA Whisper
                    audio_file = get_youtube_audio(url)
                    result = model.transcribe(audio_file)
                    transcription = result["text"]
                    if os.path.exists(audio_file):
                        os.remove(audio_file)
        else:
            st.warning("Por favor, cole um link válido.")

else:
    uploaded_file = st.file_uploader("Selecione um vídeo", type=["mp4", "mkv", "mov", "avi"])
    if uploaded_file is not None:
        if st.button("Transcrever Arquivo"):
            with st.spinner("Analisando vídeo... Isso pode levar alguns minutos."):
                with open("temp_video.mp4", "wb") as f:
                    f.write(uploaded_file.read())
                
                result = model.transcribe("temp_video.mp4")
                transcription = result["text"]
                
                if os.path.exists("temp_video.mp4"):
                    os.remove("temp_video.mp4")

# Exibição do Resultado
if transcription:
    st.success("Transcrição concluída!")
    st.subheader("Texto extraído:")
    
    # Caixa de texto onde o usuário pode copiar
    st.text_area("Você pode copiar o texto abaixo:", transcription, height=300)
    
    st.info("💡 Dica: Toque e segure no texto acima para selecionar e copiar no celular.")