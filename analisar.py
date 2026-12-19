"""Analisa dois conjuntos de dados fictícios. Apenas lê o CSV e o JSON do projeto."""

import csv
import json
from pathlib import Path
from collections import defaultdict, deque
from typing import NamedTuple

PASTA = Path(__file__).resolve().parent
JANELA = 60
MIN_DOCUMENTOS = 5


class Evento(NamedTuple):
    segundo: int
    estacao: str
    processo: str
    evento: str
    recurso: str


def ler_eventos():
    with (PASTA / "eventos.csv").open(encoding="utf-8", newline="") as arquivo:
        dados = csv.reader(arquivo)
        if next(dados) != list(Evento._fields):
            raise ValueError("Cabeçalho inesperado")
        return [Evento(int(t), *campos) for t, *campos in dados]


def classificar(eventos):
    """Preserva a maior prioridade observada por estação e instância de processo."""
    filas = defaultdict(deque)
    sinais = {}
    for e in sorted(eventos, key=lambda x: x.segundo):
        chave = (e.estacao, e.processo)
        fila = filas[chave]
        while fila and e.segundo - fila[0].segundo > JANELA:
            fila.popleft()

        arquivos = (*chave, "arquivos")
        entrada = (*chave, "entrada")
        if e.evento in {"alteracao", "aviso_resgate"}:
            documentos = {x.recurso for x in fila if x.evento == "alteracao"}
            if e.evento == "alteracao":
                documentos.add(e.recurso)
            if len(documentos) >= MIN_DOCUMENTOS:
                sinais.setdefault(arquivos, ("Revisar", e.segundo))
                if e.evento == "aviso_resgate" and sinais[arquivos][0] != "Alta":
                    sinais[arquivos] = ("Alta", e.segundo)
        elif e.evento == "permissao_entrada":
            sinais.setdefault(entrada, ("Revisar", e.segundo))
        elif e.evento == "saida_bloqueada":
            inicio = next((x.segundo for x in fila if x.evento == "permissao_entrada"), None)
            if inicio is not None and sinais[entrada][0] != "Alta":
                if any(x.evento == "gravacao_local" and inicio < x.segundo < e.segundo
                       for x in fila):
                    sinais[entrada] = ("Alta", e.segundo)
        fila.append(e)
    return sinais


def comparar(referencia, copia):
    """Compara textos em memória, sem usar os nomes de documentos como caminhos."""
    ausentes = sorted(referencia.keys() - copia.keys())
    diferentes = sorted(k for k in referencia.keys() & copia.keys() if referencia[k] != copia[k])
    extras = sorted(copia.keys() - referencia.keys())
    return ausentes, diferentes, extras


def relatorio():
    eventos = ler_eventos()
    sinais = classificar(eventos)
    altas = sum(nivel == "Alta" for nivel, _ in sinais.values())
    linhas = [
        "# Resultado da análise defensiva",
        "",
        f"**{len(eventos)} eventos sintéticos** · {altas} casos de prioridade alta · "
        f"{len(sinais) - altas} casos para revisão",
        "",
        "O instante indica quando o caso atingiu a maior prioridade registrada.",
        "",
        "| Estação | Processo | Categoria | Instante | Prioridade |",
        "|---|---|---|---:|---|",
    ]
    for (pc, proc, grupo), (nivel, t) in sorted(sinais.items()):
        linhas.append(f"| {pc} | {proc} | {grupo} | {t} s | {nivel} |")
    linhas += [
        "",
        "## Verificação de cópias fictícias",
        "",
        "| Cópia | Ausentes | Conteúdo diferente | Extras | Resultado |",
        "|---|---|---|---|---|",
    ]
    dados = json.loads((PASTA / "copias.json").read_text(encoding="utf-8"))
    referencia = dados.pop("referencia")
    for nome, copia in dados.items():
        diferencas = comparar(referencia, copia)
        colunas = " | ".join(", ".join(lista) or "—" for lista in diferencas)
        resultado = "Divergente" if any(diferencas) else "Idêntica à referência"
        linhas.append(f"| {nome} | {colunas} | {resultado} |")
    linhas += [
        "",
        "A classificação indica o que investigar primeiro. Uma saída bloqueada não "
        "comprova transmissão. A comparação das cópias verifica apenas os textos do JSON.",
        "",
        "[Método e interpretação](README.md) · [Eventos](eventos.csv) · [Cópias](copias.json)",
    ]
    return "\n".join(linhas)


if __name__ == "__main__":
    print(relatorio())
