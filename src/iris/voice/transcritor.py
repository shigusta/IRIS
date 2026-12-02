from abc import ABC, abstractmethod

import numpy as np


class Transcritor(ABC):
    """Contrato para qualquer sistema de reconhecimento de fala usado pela IRIS."""

    @abstractmethod
    def transcrever(self, audio: np.ndarray, taxa: int) -> str:
        """Converte áudio em texto. Devolve string vazia se não houver fala."""