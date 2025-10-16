import os
import hashlib
import whisper
import ollama
import asyncio
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

# Init
whisper_model = whisper.load_model("base")
ollama_client = ollama.AsyncClient()

class URLRequest(BaseModel):
    youtube_url: str

def get_hash_folder(youtube_url: str) -> str:
    hash_object = hashlib.md5(youtube_url.encode())
    youtube_hash = hash_object.hexdigest()
    hash_folder = f"temp/{youtube_hash}"
    return hash_folder

@app.post("/process")
async def transcribe_and_summarize(request: URLRequest):
    youtube_url = request.youtube_url
    hash_folder = get_hash_folder(youtube_url)
    transcript_file = os.path.join(hash_folder, "transcript.txt")
    answer_file = os.path.join(hash_folder, "answer_from_qwen3_4b.txt")
    audio_path = os.path.join(hash_folder, "audio.mp3")

    # Create folder if it doesn't exist
    if not os.path.exists(hash_folder):
        os.makedirs(hash_folder, exist_ok=True)

    # If no transcript.txt, download audio and transcribe
    if not os.path.exists(transcript_file):
        # os.system(f"yt-dlp -f bestaudio -x --audio-format mp3 -o '{audio_path}' {youtube_url}")
        process = await asyncio.create_subprocess_shell(
            f"yt-dlp -f bestaudio -x --audio-format mp3 -o '{audio_path}' {youtube_url}",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        await process.communicate()

        # Transcribe
        result = whisper_model.transcribe(audio_path, language="zh", fp16=False)
        transcript = result["text"]

        # Save transcript to file in thread
        with open(transcript_file, "w", encoding="utf-8") as f:
            f.write(transcript)
        
        # Delete audio file
        os.remove(audio_path)
    
    # Load transcript
    with open(transcript_file, "r", encoding="utf-8") as f:
        transcript = f.read()

    # Summarize with Ollama
    prompt = f"请用中文总结以下内容：{transcript}, 不要幻想, 最多2000个字"
    model = 'qwen3:4b'
    stream = await ollama_client.chat(model=model, messages=[{"role": "user", "content": prompt}], stream=True)
    summary = ""

    async for chunk in stream:
        summary += chunk['message']['content']
        
    # Save summary to file
    with open(answer_file, "w", encoding="utf-8") as f:
        f.write(summary)

    return {"summary": summary, "cache_folder": hash_folder}
