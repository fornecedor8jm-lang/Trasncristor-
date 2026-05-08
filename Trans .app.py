import streamlit as st
import whisper
import os
import subprocess

# --- INSTALAÇÃO FORÇADA DO FFMPEG ---
try:
    import static_ffmpeg
    static_ffmpeg.add_paths() # Adiciona o FFmpeg ao sistema automaticamente
except ImportError:
    pass

st.set_page_config(page_title="Transcritor Oficial", layout="centered")

# Função de diagnóstico melhorada
def checar_ffmpeg():
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True)
        return True
    except:
        return False

st.title("🎙️ Transcritor de Vídeos")

# Verifica se funcionou
if not checar_ffmpeg():
    st.error("O sistema ainda não reconheceu o motor de áudio. Clique em 'Manage App' e 'Reboot' no canto inferior direito.")
    st.stop()

@st.cache_resource
def carregar_modelo():
    # Usando o modelo 'base' para melhor precisão (ainda é leve)
    return whisper.load_model("base")

model = carregar_modelo()

st.write("### Como deseja transcrever?")
escolha = st.radio("", ["📱 Vídeo da Galeria", "📺 Link do YouTube"], horizontal=True)

# --- OPÇÃO GALERIA ---
if "Galeria" in escolha:
    arquivo = st.file_uploader("Selecione o arquivo de vídeo ou áudio", type=["mp4", "mov", "avi", "mkv", "mp3", "m4a"])
    if arquivo and st.button("Transcrever Agora"):
        with st.spinner("Processando... Isso pode levar alguns minutos."):
            with open("temp_file", "wb") as f:
                f.write(arquivo.read())
            
            try:
                # O parâmetro verbose=False evita poluir a tela
                resultado = model.transcribe("temp_file", language="pt") 
                st.success("Transcrição concluída!")
                st.text_area("Texto extraído (toque e segure para copiar):", resultado["text"], height=400)
            except Exception as e:
                st.error(f"Erro: {e}")
            finally:
                if os.path.exists("temp_file"):
                    os.remove("temp_file")

# --- OPÇÃO YOUTUBE ---
else:
    url = st.text_input("Cole o link do YouTube:")
    if st.button("Transcrever YouTube"):
        st.info("Para o YouTube em servidores gratuitos, a melhor forma é usar vídeos curtos ou baixar o vídeo e usar a aba 'Galeria'.")
        # Aqui você pode inserir a lógica de download do yt-dlp se desejar