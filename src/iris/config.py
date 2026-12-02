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