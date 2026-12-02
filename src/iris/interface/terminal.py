from iris.core.modelo import ModeloIA
from iris.voice.falante import Falante


def executar(modelo: ModeloIA, falante: Falante | None = None, nome: str = "IRIS") -> None:
    voz_ligada = falante is not None
    print(f"{nome} pronta. Comandos: 'sair', '/novo' (recomeçar), '/mudo' (liga ou desliga a voz).\n")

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
        if entrada.lower() == "/mudo":
            if falante is None:
                print("[aviso] Voz indisponível nesta sessão.\n")
            else:
                voz_ligada = not voz_ligada
                print(f"[voz {'ligada' if voz_ligada else 'desligada'}]\n")
            continue

        try:
            resposta = modelo.responder(entrada)
        except Exception as erro:
            print(f"[erro] {erro}\n")
            continue

        print(f"{nome}: {resposta}\n")

        if falante is not None and voz_ligada:
            try:
                falante.falar(resposta)
            except Exception as erro:
                print(f"[erro de voz] {erro}\n")

    print(f"{nome}: Até logo.")