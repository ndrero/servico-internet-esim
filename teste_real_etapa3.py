import os
from flask import Flask
from blueprint_etapa3 import registrar_rota_etapa3
from clientes import Clientes, limpar_cpf
from grafo_globalsim import (
    consulta_final_integrada,
    criar_grafo_padrao,
    planejar_viagem_multi_destinos_btree,
)
from json_handler import json_read
from pacotes import Pacotes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def carregar_estruturas_reais():
    paises_hash = json_read("paises.json")
    clientes_reais = Clientes()
    pacotes_reais = Pacotes()
    grafo = criar_grafo_padrao()
    return clientes_reais, pacotes_reais, paises_hash, grafo


def executar_testes_reais():
    clientes_reais, pacotes_reais, paises_hash, grafo = carregar_estruturas_reais()

    print("Total de clientes na Árvore B:", clientes_reais.tamanho())
    print("Resumo da Árvore B:", clientes_reais.resumo())

    primeiro_cpf = None
    if not clientes_reais.df.empty:
        primeiro_cpf = limpar_cpf(clientes_reais.df.iloc[0]["cpf"])

    if not primeiro_cpf:
        print("Nenhum cliente encontrado em clientes.json.")
        return

    cli = clientes_reais.buscar(primeiro_cpf)
    pacote_info = pacotes_reais.buscar(cli["pacote"]) if cli and cli.get("pacote") else None

    print("\n=== BFS e DFS a partir de BR ===")
    print("BFS:", " -> ".join(grafo.bfs("BR")))
    print("DFS:", " -> ".join(grafo.dfs("BR")))

    print("\n=== Consulta Final Integrada (Cliente real da B-Tree x Hash x Grafo) ===")
    res_consulta = consulta_final_integrada(
        chave_cliente=primeiro_cpf,
        destino_codigo="IT",
        arvore_b_clientes=clientes_reais,
        tabela_hash_paises_ou_pacotes=paises_hash,
        grafo=grafo,
        origem_codigo="BR",
        pacote_info=pacote_info,
    )
    print(res_consulta["texto"])

    print("\n=== Planejamento Multi-Destino pela B-Tree ===")
    res_viagem = planejar_viagem_multi_destinos_btree(
        chave_cliente=primeiro_cpf,
        lista_destinos=["PT", "FR", "IT"],
        arvore_b_clientes=clientes_reais,
        grafo=grafo,
        origem_inicial="BR",
    )
    print("OK:", res_viagem["ok"], "| Latência total:", res_viagem.get("latencia_total_ms"), "ms")
    for p in res_viagem.get("pernas", []):
        print(" ", p["origem"], "->", p["destino"], ":", p["caminho_formatado"], f"({p['latencia_ms']} ms)")


def subir_tela_etapa3_com_dados_reais():
    clientes_reais, pacotes_reais, paises_hash, grafo = carregar_estruturas_reais()
    app = Flask(__name__, template_folder=os.path.join(BASE_DIR, "templates"))
    registrar_rota_etapa3(
        app,
        arvore_b_clientes=clientes_reais,
        tabela_hash_paises=paises_hash,
        df_clientes=clientes_reais.df,
        grafo=grafo,
        pacotes_btree=pacotes_reais,
    )
    app.run(debug=True, port=5051)


if __name__ == "__main__":
    executar_testes_reais()
    subir_tela_etapa3_com_dados_reais()