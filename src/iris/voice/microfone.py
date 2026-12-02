import wave
import io
from pathlib import Path

import numpy as np
import sounddevice as sd

TAXA_AMOSTRAGEM = 16000  # 16 kHz, padrão para reconhecimento de fala


def gravar(segundos: float, taxa: int = TAXA_AMOSTRAGEM) -> np.ndarray:
    """Grava áudio mono do microfone padrão e devolve um array int16."""
    audio = sd.rec(int(segundos * taxa), samplerate=taxa, channels=1, dtype="int16")
    sd.wait()
    return audio


def nivel(audio: np.ndarray) -> float:
    """Volume médio (RMS) do áudio. Perto de 0 significa silêncio."""
    return float(np.sqrt(np.mean(audio.astype(np.float64) ** 2)))


def salvar_wav(audio: np.ndarray, caminho: Path, taxa: int = TAXA_AMOSTRAGEM) -> None:
    with wave.open(str(caminho), "wb") as arquivo:
        arquivo.setnchannels(1)
        arquivo.setsampwidth(2)  # 16 bits
        arquivo.setframerate(taxa)
        arquivo.writeframes(audio.tobytes())


def para_wav_bytes(audio: np.ndarray, taxa: int = TAXA_AMOSTRAGEM) -> bytes:
    """Converte o áudio para WAV em memória, sem gravar arquivo no disco."""
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as arquivo:
        arquivo.setnchannels(1)
        arquivo.setsampwidth(2)
        arquivo.setframerate(taxa)
        arquivo.writeframes(audio.tobytes())
    return buffer.getvalue()