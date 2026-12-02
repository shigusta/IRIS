from iris.core.modelo import ModeloIA
from iris.core.personalidade import montar_instrucao
from iris.memory.repositorio import RepositorioMemoria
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


def _sincronizar_memoria(modelo: ModeloIA, repositorio: RepositorioMemoria) -> None:
    """Entrega ao modelo as memórias atuais, sem apagar a conversa em andamento."""
    textos = [m.texto for m in repositorio.listar()]
    modelo.atualizar_instrucao(montar_instrucao(textos))


def _comando_memoria(entrada: str, repositorio: RepositorioMemoria) -> bool:
    """Trata os comandos de memória. Devolve True se a entrada era um desses comandos."""
    minusculo = entrada.lower()

    if minusculo.startswith("/lembrar"):
        texto = entrada[len("/lembrar"):].strip()
        if not texto:
            print("[uso] /lembrar <o que você quer que eu guarde>\n")
        else:
            memoria = repositorio.adicionar(texto)
            print(f"[memória #{memoria.id} guardada]\n")
        return True

    if minusculo in {"/memorias", "/memoria"}:
        memorias = repositorio.listar()
        if not memorias:
            print("[nenhuma memória guardada]\n")
        else:
            for m in memorias:
                print(f"  #{m.id} ({m.criada_em}) {m.texto}")
            print()
        return True

    if minusculo.startswith("/esquecer"):
        argumento = entrada[len("/esquecer"):].strip().lower()
        if argumento == "tudo":
            total = repositorio.apagar_tudo()
            print(f"[{total} memória(s) apagada(s)]\n")
        elif argumento.isdigit():
            apagou = repositorio.apagar(int(argumento))
            print(f"[memória #{argumento} {'apagada' if apagou else 'não encontrada'}]\n")
        else:
            print("[uso] /esquecer <número>  ou  /esquecer tudo\n")
        return True

    return False


def executar(
    modelo: ModeloIA,
    repositorio: RepositorioMemoria,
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
    print("Comandos: 'sair', '/novo', '/mudo', '/lembrar <texto>', '/memorias', '/esquecer <n|tudo>'.\n")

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
        if _comando_memoria(entrada, repositorio):
            try:
                _sincronizar_memoria(modelo, repositorio)
            except Exception as erro:
                print(f"[erro ao atualizar memória no modelo] {erro}\n")
            continue
        if entrada.startswith("/"):
            print("[comando desconhecido]\n")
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