from abc import ABC, abstractmethod


class ModeloIA(ABC):
    """Contrato que qualquer modelo de IA precisa cumprir para ser usado pela IRIS."""

    @abstractmethod
    def responder(self, texto: str) -> str:
        """Recebe uma mensagem do usuário e devolve a resposta."""

    @abstractmethod
    def reiniciar(self) -> None:
        """Apaga o histórico da conversa atual."""