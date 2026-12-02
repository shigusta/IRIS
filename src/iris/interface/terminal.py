import time
from pathlib import Path

from iris.core.modelo import ModeloIA
from iris.core.personalidade import montar_instrucao
from iris.memory.repositorio import RepositorioMemoria
from iris.vision.descritor import Descritor
from iris.vision.imagem import ImagemError, preparar_para_envio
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


def _separar_caminho_e_pergunta(argumento: str) -> tuple[str, str]:
    """Separa '"C:\\pasta com espaço\\foto.jpg" o que é isso?' em (caminho, pergunta).

    Caminhos com espaços precisam estar entre aspas. Arrastar o arquivo para o
    PowerShell já cola o caminho com aspas.
    """
    argumento = argumento.strip()
    if not argumento:
        return "", ""
    if argumento[0] in "\"'":
        aspa = argumento[0]
        fim = argumento.find(aspa, 1)
        if fim == -1:
            return argumento[1:], ""
        return argumento[1:fim], argumento[fim + 1:].strip()
    partes = argumento.split(maxsplit=1)
    return partes[0], partes[1] if len(partes) > 1 else ""


def _ver(argumento: str, descritor: Descritor | None) -> str:
    """Executa o /ver. Devolve a descrição, ou string vazia se algo deu errado."""
    if descritor is None:
        print("[aviso] Visão indisponível nesta sessão.\n")
        return ""
    caminho, pergunta = _separar_caminho_e_pergunta(argumento)
    if not caminho:
        print('[uso] /ver "C:\\caminho\\foto.jpg" [pergunta opcional]\n')
        return ""
    try:
        imagem = preparar_para_envio(Path(caminho))
    except ImagemError as erro:
        print(f"[erro] {erro}\n")
        return ""
        print("[analisando a imagem...]")
    inicio = time.perf_counter()
    try:
        resposta = descritor.descrever(imagem, pergunta)
        print(f"[{time.perf_counter() - inicio:.1f}s]")
        return resposta
    except Exception as erro:
        print(f"[erro ao analisar a imagem] {erro}\n")
        return ""


def _falar(falante: Falante | None, ativo: bool, texto: str) -> None:
    if falante is None or not ativo:
        return
    try:
        falante.falar(texto)
    except Exception as erro:
        print(f"[erro de voz] {erro}\n")


def executar(
    modelo: ModeloIA,
    repositorio: RepositorioMemoria,
    falante: Falante | None = None,
    transcritor: Transcritor | None = None,
    descritor: Descritor | None = None,
    nome: str = "IRIS",
    ouvir_segundos: int = 5,
    nivel_minimo: int = 100,
) -> None:
    voz_ligada = falante is not None
    ajuda = "Digite uma mensagem"
    if transcritor is not None:
        ajuda += " ou aperte Enter para falar"
    print(f"{nome} pronta. {ajuda}.")
    print("Comandos: 'sair', '/novo', '/mudo', '/ver <foto>', '/lembrar <texto>', '/memorias', '/esquecer <n|tudo>'.\n")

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
        if entrada.lower() == "/ver" or entrada.lower().startswith("/ver "):
            descricao = _ver(entrada[len("/ver"):], descritor)
            if descricao:
                print(f"{nome}: {descricao}\n")
                _falar(falante, voz_ligada, descricao)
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
        _falar(falante, voz_ligada, resposta)

    print(f"{nome}: Até logo.")