import numpy as np
from google import genai
from google.genai import types

from iris.voice.microfone import para_wav_bytes
from iris.voice.transcritor import Transcritor

PROMPT = (
    "Transcreva fielmente a fala em português do Brasil neste áudio. "
    "Responda apenas com a transcrição, sem comentários e sem aspas. "
    "Se não houver fala compreensível, responda exatamente: [sem fala]"
)


class TranscritorGemini(Transcritor):
    def __init__(self, api_key: str, nome_modelo: str) -> None:
        if not api_key:
            raise ValueError("GEMINI_API_KEY não encontrada. Verifique o arquivo .env.")
        self._client = genai.Client(api_key=api_key)
        self._nome_modelo = nome_modelo

    def transcrever(self, audio: np.ndarray, taxa: int) -> str:
        dados = para_wav_bytes(audio, taxa)
        resposta = self._client.models.generate_content(
            model=self._nome_modelo,
            contents=[PROMPT, types.Part.from_bytes(data=dados, mime_type="audio/wav")],
        )
        texto = (resposta.text or "").strip()
        if texto.lower() == "[sem fala]":
            return ""
        return texto