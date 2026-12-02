from iris.config import Config
from iris.core.gemini import ModeloGemini
from iris.core.personalidade import PROMPT_SISTEMA
from iris.interface import terminal


def main() -> None:
    cfg = Config()
    cfg.pasta_dados.mkdir(exist_ok=True)

    modelo = ModeloGemini(
        api_key=cfg.gemini_api_key,
        nome_modelo=cfg.modelo_gemini,
        instrucao_sistema=PROMPT_SISTEMA,
    )
    terminal.executar(modelo, cfg.nome)


if __name__ == "__main__":
    main()