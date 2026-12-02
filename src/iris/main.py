from iris.config import Config
from iris.core.gemini import ModeloGemini
from iris.core.personalidade import PROMPT_SISTEMA
from iris.interface import terminal
from iris.voice.pyttsx import FalantePyttsx3


def main() -> None:
    cfg = Config()
    cfg.pasta_dados.mkdir(exist_ok=True)

    modelo = ModeloGemini(
        api_key=cfg.gemini_api_key,
        nome_modelo=cfg.modelo_gemini,
        instrucao_sistema=PROMPT_SISTEMA,
    )

    falante = None
    if cfg.voz_ativa:
        try:
            falante = FalantePyttsx3(velocidade=cfg.voz_velocidade)
        except Exception as erro:
            print(f"[aviso] Voz indisponível: {erro}")

    terminal.executar(modelo, falante=falante, nome=cfg.nome)


if __name__ == "__main__":
    main()