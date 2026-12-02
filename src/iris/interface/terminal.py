from iris.core.modelo import ModeloIA
from iris.voice.falante import Falante
from iris.voice.microfone import TAXA_AMOSTRAGEM, gravar, nivel
from iris.voice.transcritor import Transcritor


def _ouvir(transcritor: Transcritor, segundos: int, nivel_minimo: int) -> str:
    print(f"[ouvindo por {segundos}s... fale agora]")
    audio = gravar(segundos)
    if nivel(audio) < nivel_minimo:
        print("[muito silencioso, nada foi enviado]\n")
        return ""
    print("[transcrevendo...]")
    texto = transcritor.transcrever(audio, TAXA_AMOSTRAGEM)
    if not texto:
        print("[não entendi nenhuma fala]\n")
    return texto


def executar(
    modelo: ModeloIA,
    falante: Falante | None = None,
    transcritor: Transcritor | None = None,
    nome: str = "IRIS",
    ouvir_segundos: int = 5,
    nivel_minimo: int = 100,
) -> None:
    voz_ligada = falante is not None
    ajuda = "Digite uma mensagem"
    if transcritor is not None:
        ajuda += " ou aperte Enter para falar"
    print(f"{nome} pronta. {ajuda}.")
    print("Comandos: 'sair', '/novo' (recomeçar), '/mudo' (liga ou desliga a voz).\n")

    while True:
        try:
            entrada = input("Você: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not entrada:
            if transcritor is None:
                continue
            try:
                entrada = _ouvir(transcritor, ouvir_segundos, nivel_minimo)
            except Exception as erro:
                print(f"[erro ao ouvir] {erro}\n")
                continue
            if not entrada:
                continue
            print(f"Você (voz): {entrada}")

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