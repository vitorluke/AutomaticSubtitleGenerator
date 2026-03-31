import whisper
from googletrans import Translator
from tqdm import tqdm
import time

# Configuração
audio_file = "AudioTrackerE13.mp3"
output_srt = "legenda_pt.srt"
model_size = "medium"

# Carregar modelo Whisper
print(f"Carregando modelo Whisper ({model_size})...")
model = whisper.load_model(model_size)

# Transcrever áudio
print("Transcrevendo áudio...")
result = model.transcribe(audio_file, language="en", verbose=False)

# Traduzir segmentos para português com contornos de erro
print("Traduzindo segmentos para português...")
translator = Translator()
max_attempts = 5

for segment in tqdm(result["segments"], desc="Traduzindo segmentos"):
    text_to_translate = segment.get("text") or ""
    text_to_translate = text_to_translate.strip()
    
    if not text_to_translate:
        segment["text"] = ""
        continue
    
    attempts = 0
    success = False
    while not success and attempts < max_attempts:
        try:
            translated = translator.translate(text_to_translate, src='en', dest='pt')
            # fallback se translator retornar None
            segment["text"] = translated.text if translated and translated.text else text_to_translate
            success = True
        except Exception as e:
            attempts += 1
            print(f"Erro ao traduzir segmento ({attempts}/{max_attempts}): {e}")
            time.sleep(2)
    if not success:
        segment["text"] = text_to_translate  # mantém original se falhar

# Gerar arquivo SRT
def format_timestamp(seconds):
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

print("Gerando arquivo SRT...")
with open(output_srt, "w", encoding="utf-8") as f:
    for i, segment in enumerate(result["segments"], start=1):
        start = format_timestamp(segment["start"])
        end = format_timestamp(segment["end"])
        text = segment["text"].strip()
        f.write(f"{i}\n{start} --> {end}\n{text}\n\n")

print(f"\nLegenda gerada com sucesso: {output_srt}")