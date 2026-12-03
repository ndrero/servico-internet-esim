import os
from flask import Flask, redirect
from blueprint_etapa3 import registrar_rota_etapa3
from clientes import Clientes
from grafo_globalsim import criar_grafo_padrao
from json_handler import json_read
from pacotes import Pacotes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def iniciar_app_etapa3():
    # Lê a base real direto do clientes.json (via Clientes) e paises.json
    clientes_reais = Clientes(arquivo=os.path.join(BASE_DIR, "clientes.json"))
    pacotes_reais = Pacotes()
    paises_hash = json_read(os.path.join(BASE_DIR, "paises.json"))
    grafo = criar_grafo_padrao()

    app = Flask(__name__, template_folder=os.path.join(BASE_DIR, "templates"))

    @app.route("/")
    def home_etapa3():
        return redirect("/rede-etapa3")

    registrar_rota_etapa3(
        app,
        arvore_b_clientes=clientes_reais,
        tabela_hash_paises=paises_hash,
        df_clientes=clientes_reais.df,
        grafo=grafo,
        pacotes_btree=pacotes_reais,
    )
    return app


if __name__ == "__main__":
    app = iniciar_app_etapa3()
    app.run(debug=True, port=5051)