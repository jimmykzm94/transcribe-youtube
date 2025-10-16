# Transcribe YouTube (Chinese)

## ⚠️ Disclaimer
This is created for education purpose, do not use this in production.

## Description
There are online transcribers to transcribe English audio and use GPT to summarise contents. However, it seems there is no tool for Chinese audio (maybe it is but either I don't know or it is a paid service), so I decided to do myself, using my PC. It is slow but it worked.

### Prerequisite
1. yt-dlp (installation not cover)
2. Python 3.12.8 (I am using venv)
3. `pip install fastapi uvicorn openai-whisper ollama`

### How main.py works, summarized by Gemini.
This Python script creates a web service using the FastAPI framework. It provides a single API endpoint, `/process`, that takes a YouTube URL as input.

The service's main function is to transcribe and summarize the video. It first downloads the audio from the YouTube URL using `yt-dlp`. Then, it uses the Whisper library to transcribe the audio into Chinese text. Finally, it sends this transcript to a locally running Ollama language model to generate a summary.

To improve efficiency, the script caches results. It creates a unique folder for each URL. If a URL is requested again, the script skips the download and transcription steps and uses the saved transcript to generate a new summary, significantly speeding up subsequent requests. The final summary is returned in the API response.

## Demo
1. Run `uvicorn main:app --reload` to start FastAPI framework.
2. Run `sh run_curl.sh` in another terminal to send a POST request to the API with a YouTube URL.
    1. Request: youtube_url
    2. Response: summary and cache_folder(in temp/) if successful

## Keywords
![Python](https://img.shields.io/badge/Language-Python-blue)
![FastAPI](https://img.shields.io/badge/Server-FastAPI-green)
![yt-dlp](https://img.shields.io/badge/Downloader-yt--dlp-brightgreen)
![Whisper](https://img.shields.io/badge/Transcription-Whisper-blue)
![Ollama](https://img.shields.io/badge/Summarization-Ollama-blue)