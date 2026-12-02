import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parents[2]
load_dotenv(RAIZ / ".env")


@dataclass(frozen=True)
class Config:
    nome: str = "IRIS"
    versao: str = "0.1.0"
    idioma: str = "pt-BR"
    pasta_dados: Path = RAIZ / "data"
    modo_debug: bool = os.getenv("IRIS_DEBUG", "false").lower() == "true"
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    modelo_gemini: str = os.getenv("IRIS_MODELO", "gemini-3.5-flash")
    voz_ativa: bool = os.getenv("IRIS_VOZ", "true").lower() == "true"
    voz_velocidade: int = int(os.getenv("IRIS_VOZ_VELOCIDADE", "180"))
    ouvir_segundos: int = int(os.getenv("IRIS_OUVIR_SEGUNDOS", "5"))
    nivel_minimo_mic: int = int(os.getenv("IRIS_NIVEL_MINIMO", "100"))