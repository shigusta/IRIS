from iris.core.modelo import ModeloIA


def executar(modelo: ModeloIA, nome: str = "IRIS") -> None:
    print(f"{nome} pronta. Digite 'sair' para encerrar ou '/novo' para recomeçar a conversa.\n")

    while True:
        try:
            entrada = input("Você: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not entrada:
            continue
        if entrada.lower() in {"sair", "/sair"}:
            break
        if entrada.lower() == "/novo":
            modelo.reiniciar()
            print(f"{nome}: Conversa reiniciada.\n")
            continue

        try:
            resposta = modelo.responder(entrada)
        except Exception as erro:
            print(f"[erro] {erro}\n")
            continue

        print(f"{nome}: {resposta}\n")

    print(f"{nome}: Até logo.")