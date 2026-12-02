from iris.config import Config


def main() -> None:
    cfg = Config()
    cfg.pasta_dados.mkdir(exist_ok=True)

    print(f"{cfg.nome} v{cfg.versao} iniciada.")
    print(f"Idioma: {cfg.idioma}")
    print(f"Pasta de dados: {cfg.pasta_dados}")
    print(f"Debug: {cfg.modo_debug}")


if __name__ == "__main__":
    main()