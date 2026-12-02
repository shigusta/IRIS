# IRIS

Inteligência artificial assistiva, multimodal, contextual e evolutiva.
Inteligência que percebe, compreende e auxilia.

Visão completa do projeto em [docs/visao.md](docs/visao.md).

## Status

| Fase | Descrição | Situação |
|------|-----------|----------|
| 1 | Fundação | Concluída |
| 2 | Assistente conversacional (texto, voz, memória) | Concluída |
| 3 | Percepção visual | Próxima |
| 4 | Percepção auditiva | Planejada |
| 5 | Inteligência multimodal | Planejada |
| 6 | Proatividade | Planejada |
| 7 | Dispositivos vestíveis | Planejada |
| 8 | Produto e expansão | Planejada |

## O que já funciona

- Conversa por texto no terminal, com histórico da sessão.
- Resposta falada (texto para fala local, voz em português).
- Entrada por voz: Enter vazio grava alguns segundos e transcreve.
- Memória permanente local, controlada pelo usuário.

## Como rodar (Windows, PowerShell)

```powershell
git clone https://github.com/shigusta/IRIS.git
cd IRIS
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -e .
Copy-Item .env.example .env
```

Edite o `.env` e preencha `GEMINI_API_KEY` com uma chave de https://aistudio.google.com.

```powershell
python -m iris.main
```

## Comandos no terminal

| Comando | O que faz |
|---------|-----------|
| Enter vazio | Ouve pelo microfone |
| `/lembrar <texto>` | Guarda uma memória permanente |
| `/memorias` | Lista as memórias |
| `/esquecer <n>` ou `/esquecer tudo` | Apaga memórias |
| `/novo` | Reinicia a conversa (mantém as memórias) |
| `/mudo` | Liga ou desliga a voz |
| `sair` | Encerra |

## Testes

```powershell
python -m pytest
```

## Arquitetura

```
src/iris/
  core/        modelo de IA (contrato + implementação Gemini) e personalidade
  voice/       fala, microfone e transcrição
  memory/      memória permanente em SQLite
  interface/   interface de terminal
  vision/      (Fase 3)
  audio/       (Fase 4)
  context/     (Fase 5)
  tools/       (futuro)
```

O núcleo é independente da interface e dos modelos: cada capacidade fica atrás de
um contrato, o que permite trocar o provedor ou o dispositivo sem refazer o sistema.

## Privacidade

- Chaves ficam no `.env`, que não vai para o Git.
- Memórias ficam em `data/iris.db`, local e ignorado pelo Git.
- A IRIS só guarda o que o usuário manda guardar.
- Com o Gemini, as mensagens, as memórias e o áudio enviado para transcrição
  são processados pelo Google. Não guarde nem diga dados sensíveis.