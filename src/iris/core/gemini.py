from google import genai
from google.genai import types

from iris.core.modelo import ModeloIA


class ModeloGemini(ModeloIA):
    def __init__(self, api_key: str, nome_modelo: str, instrucao_sistema: str) -> None:
        if not api_key:
            raise ValueError("GEMINI_API_KEY não encontrada. Verifique o arquivo .env.")
        self._client = genai.Client(api_key=api_key)
        self._nome_modelo = nome_modelo
        self._config = types.GenerateContentConfig(system_instruction=instrucao_sistema)
        self._chat = self._criar_chat()

    def _criar_chat(self, historico=None):
        return self._client.chats.create(
            model=self._nome_modelo,
            config=self._config,
            history=historico,
        )

    def responder(self, texto: str) -> str:
        resposta = self._chat.send_message(texto)
        return (resposta.text or "").strip()

    def reiniciar(self) -> None:
        self._chat = self._criar_chat()

    def atualizar_instrucao(self, instrucao: str) -> None:
        historico = self._chat.get_history()
        self._config = types.GenerateContentConfig(system_instruction=instrucao)
        self._chat = self._criar_chat(historico)