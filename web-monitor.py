
import csv
import json
import time
import socket
import ssl
import platform
import statistics

from urllib.request import urlopen, Request
from urllib.error import HTTPError, URLError
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from collections import Counter


class Cor:
    VERDE = "\033[92m"
    VERMELHO = "\033[91m"
    AMARELO = "\033[93m"
    AZUL = "\033[94m"
    CIANO = "\033[96m"
    CINZA = "\033[90m"
    NEGRITO = "\033[1m"
    RESET = "\033[0m"


@dataclass
class Resultado:
    categoria: str
    url: str
    url_final: str = ""
    status: int = 0
    tempo_ms: float = 0
    situacao: str = ""
    erro: str = ""


class Monitor:

    def __init__(self, categorias, workers=5, timeout=10):
        self.categorias = categorias
        self.workers = workers
        self.timeout = timeout

    @staticmethod
    def classificar(status):
        if 200 <= status < 400:
            return "ACESSIVEL"

        if status in (401, 403, 429, 451):
            return "RESTRITO"

        if status >= 500:
            return "ERRO_SERVIDOR"

        return "ERRO_HTTP"

    def verificar(self, categoria, url):
        inicio = time.perf_counter()

        resultado = Resultado(
            categoria=categoria,
            url=url
        )

        try:
            request = Request(
                url,
                headers={
                    "User-Agent": "MuseNetworkMonitor/2.0",
                    "Accept": "text/html"
                }
            )

            with urlopen(
                request,
                timeout=self.timeout
            ) as resposta:

                resultado.status = resposta.status
                resultado.url_final = resposta.geturl()
                resultado.situacao = self.classificar(
                    resposta.status
                )

        except HTTPError as erro:
            resultado.status = erro.code
            resultado.url_final = erro.geturl()
            resultado.situacao = self.classificar(erro.code)
            resultado.erro = str(erro)

        except URLError as erro:
            motivo = erro.reason

            if isinstance(motivo, socket.gaierror):
                resultado.situacao = "ERRO_DNS"

            elif isinstance(motivo, ssl.SSLError):
                resultado.situacao = "ERRO_SSL"

            elif isinstance(motivo, TimeoutError):
                resultado.situacao = "TIMEOUT"

            else:
                resultado.situacao = "ERRO_CONEXAO"

            resultado.erro = str(motivo)

        except TimeoutError as erro:
            resultado.situacao = "TIMEOUT"
            resultado.erro = str(erro)

        except ssl.SSLError as erro:
            resultado.situacao = "ERRO_SSL"
            resultado.erro = str(erro)

        except Exception as erro:
            resultado.situacao = "ERRO_INESPERADO"
            resultado.erro = str(erro)

        resultado.tempo_ms = round(
            (time.perf_counter() - inicio) * 1000, 2
        )

        return resultado

    def exibir_resultado(self, resultado, atual, total):

        cores = {
            "ACESSIVEL": Cor.VERDE,
            "RESTRITO": Cor.AMARELO
        }

        cor = cores.get(
            resultado.situacao,
            Cor.VERMELHO
        )

        print(
            f"{Cor.CINZA}[{atual:02}/{total:02}]{Cor.RESET} "
            f"{cor}{resultado.situacao:<16}{Cor.RESET} "
            f"{resultado.url:<38} "
            f"HTTP {resultado.status or '---':>3} | "
            f"{resultado.tempo_ms:>9.2f} ms",
            flush=True
        )

    def executar(self):

        tarefas = [
            (categoria, url)
            for categoria, urls in self.categorias.items()
            for url in urls
        ]

        resultados = []

        with ThreadPoolExecutor(
            max_workers=self.workers
        ) as executor:

            futures = [
                executor.submit(self.verificar, categoria, url)
                for categoria, url in tarefas
            ]

            for indice, future in enumerate(
                as_completed(futures), 1
            ):
                resultado = future.result()
                resultados.append(resultado)

                self.exibir_resultado(
                    resultado,
                    indice,
                    len(tarefas)
                )

        return resultados

    def gerar_relatorio(self, resultados, duracao):

        acessiveis = [
            r for r in resultados
            if r.situacao == "ACESSIVEL"
        ]

        tempos = [
            r.tempo_ms for r in acessiveis
        ]

        contagem = Counter(
            r.situacao for r in resultados
        )

        resumo_categorias = {}

        for categoria in self.categorias:

            grupo = [
                r for r in resultados
                if r.categoria == categoria
            ]

            resumo_categorias[categoria] = {
                "total": len(grupo),
                "situacoes": dict(
                    Counter(r.situacao for r in grupo)
                )
            }

        ranking = sorted(
            acessiveis,
            key=lambda r: r.tempo_ms
        )

        relatorio = {
            "monitor": "Muse Network Monitor",
            "versao": "2.0",
            "data": datetime.now(
                timezone.utc
            ).isoformat(),

            "ambiente": {
                "python": platform.python_version(),
                "sistema": platform.system(),
                "arquitetura": platform.machine()
            },

            "resumo": {
                "total": len(resultados),
                "acessiveis": len(acessiveis),
                "restritos": contagem["RESTRITO"],
                "erros": (
                    len(resultados)
                    - len(acessiveis)
                    - contagem["RESTRITO"]
                ),
                "duracao_segundos": round(duracao, 2),
                "situacoes": dict(contagem)
            },

            "latencia_ms": {
                "media": round(
                    statistics.mean(tempos), 2
                ) if tempos else None,

                "mediana": round(
                    statistics.median(tempos), 2
                ) if tempos else None,

                "minima": min(tempos) if tempos else None,
                "maxima": max(tempos) if tempos else None
            },

            "categorias": resumo_categorias,

            "ranking": [
                asdict(r) for r in ranking
            ],

            "resultados": [
                asdict(r) for r in resultados
            ]
        }

        return relatorio

    @staticmethod
    def exportar(relatorio):

        pasta = Path("muse_reports")
        pasta.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        arquivo_json = pasta / f"monitor_{timestamp}.json"
        arquivo_csv = pasta / f"monitor_{timestamp}.csv"

        arquivo_json.write_text(
            json.dumps(
                relatorio,
                indent=4,
                ensure_ascii=False
            ),
            encoding="utf-8"
        )

        campos = [
            "categoria",
            "url",
            "url_final",
            "status",
            "tempo_ms",
            "situacao",
            "erro"
        ]

        with arquivo_csv.open(
            "w",
            newline="",
            encoding="utf-8"
        ) as arquivo:

            writer = csv.DictWriter(
                arquivo,
                fieldnames=campos
            )

            writer.writeheader()
            writer.writerows(
                relatorio["resultados"]
            )

        return arquivo_json, arquivo_csv

    @staticmethod
    def exibir_resumo(relatorio):

        resumo = relatorio["resumo"]
        latencia = relatorio["latencia_ms"]

        print("\n" + "=" * 90)
        print(f"{Cor.NEGRITO}RESUMO DA EXECUCAO{Cor.RESET}")
        print("=" * 90)

        print(f"Sites verificados: {resumo['total']}")

        print(
            f"{Cor.VERDE}Acessiveis: "
            f"{resumo['acessiveis']}{Cor.RESET}"
        )

        print(
            f"{Cor.AMARELO}Restritos: "
            f"{resumo['restritos']}{Cor.RESET}"
        )

        print(
            f"{Cor.VERMELHO}Erros: "
            f"{resumo['erros']}{Cor.RESET}"
        )

        print(f"Latencia media: {latencia['media']} ms")
        print(f"Latencia mediana: {latencia['mediana']} ms")
        print(f"Tempo total: {resumo['duracao_segundos']} s")

        print("\nRESULTADOS POR CATEGORIA")
        print("-" * 90)

        for categoria, dados in relatorio["categorias"].items():

            sucesso = dados["situacoes"].get("ACESSIVEL", 0)
            total = dados["total"]
            percentual = sucesso / total * 100 if total else 0

            preenchimento = int(percentual / 5)

            barra = (
                "█" * preenchimento
                + "░" * (20 - preenchimento)
            )

            print(
                f"{categoria:<24} "
                f"{Cor.CIANO}{barra}{Cor.RESET} "
                f"{percentual:6.1f}% "
                f"({sucesso}/{total})"
            )

        print("\nTOP 5 - SITES MAIS RAPIDOS")
        print("-" * 90)

        for indice, item in enumerate(
            relatorio["ranking"][:5], 1
        ):
            print(
                f"{indice}. "
                f"{item['url']:<42} "
                f"{item['tempo_ms']:.2f} ms"
            )


if __name__ == "__main__":

    categorias = {
        "Redes sociais": [
            "https://www.facebook.com",
            "https://www.instagram.com",
            "https://www.threads.net",
            "https://www.linkedin.com",
            "https://www.tiktok.com",
            "https://x.com",
            "https://www.reddit.com",
            "https://www.pinterest.com"
        ],

        "Mensageiros": [
            "https://web.whatsapp.com",
            "https://web.telegram.org",
            "https://discord.com"
        ],

        "Videos e streaming": [
            "https://www.youtube.com",
            "https://www.twitch.tv",
            "https://www.netflix.com",
            "https://open.spotify.com"
        ],

        "Inteligencia artificial": [
            "https://chatgpt.com",
            "https://claude.ai",
            "https://gemini.google.com",
            "https://copilot.microsoft.com",
            "https://www.perplexity.ai"
        ],

        "Desenvolvimento": [
            "https://github.com",
            "https://gitlab.com",
            "https://stackoverflow.com"
        ],

        "Sites proprios": [
            "https://tech.thalyson.com",
            "https://cult.thalyson.com"
        ]
    }

    print(f"{Cor.CIANO}{'=' * 90}")
    print("                MUSE NETWORK MONITOR v2.0")
    print(f"{'=' * 90}{Cor.RESET}")

    print(f"Python: {platform.python_version()}")
    print(f"Sistema: {platform.system()}")
    print(f"Arquitetura: {platform.machine()}")
    print(f"Data: {datetime.now().isoformat()}")
    print("Workers: 5")
    print("Timeout: 10 segundos")
    print("-" * 90)

    inicio = time.perf_counter()

    monitor = Monitor(
        categorias,
        workers=5,
        timeout=10
    )

    resultados = monitor.executar()

    duracao = time.perf_counter() - inicio

    relatorio = monitor.gerar_relatorio(
        resultados,
        duracao
    )

    monitor.exibir_resumo(relatorio)

    arquivo_json, arquivo_csv = monitor.exportar(
        relatorio
    )

    print("\nARQUIVOS GERADOS")
    print("-" * 90)
    print(f"JSON: {arquivo_json}")
    print(f"CSV:  {arquivo_csv}")

    print(
        f"\n{Cor.VERDE}"
        "MUSE_PYTHON_EXECUTION_OK"
        f"{Cor.RESET}"
    )
