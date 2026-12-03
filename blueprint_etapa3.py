import os
from flask import Blueprint, render_template, request
from grafo_globalsim import (
    consulta_final_integrada,
    criar_grafo_padrao,
    planejar_viagem_multi_destinos_btree,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
etapa3_bp = Blueprint("etapa3", __name__, template_folder=os.path.join(BASE_DIR, "templates"))
_grafo_padrao = criar_grafo_padrao()


def registrar_rota_etapa3(app, arvore_b_clientes, tabela_hash_paises, df_clientes=None, grafo=None, pacotes_btree=None):
    g = grafo or _grafo_padrao

    @app.route("/rede-etapa3", methods=["GET", "POST"])
    def rede_etapa3():
        chave = ""
        origem = "BR"
        destinos_texto = "IT"
        resultado = None
        erro = None

        if request.method == "POST":
            chave = (request.form.get("chave") or "").strip()
            origem = (request.form.get("origem") or "BR").strip().upper()
            destinos_texto = (request.form.get("destinos") or "").strip()
            lista_dest = [
                d.strip().upper()
                for d in destinos_texto.replace(";", ",").split(",")
                for d in d.split()
                if d.strip()
            ]

            chave_busca = int(chave) if chave.isdigit() else chave

            if len(lista_dest) > 1:
                resultado = planejar_viagem_multi_destinos_btree(
                    chave_cliente=chave_busca,
                    lista_destinos=lista_dest,
                    arvore_b_clientes=arvore_b_clientes,
                    grafo=g,
                    origem_inicial=origem,
                    df_clientes=df_clientes,
                )
            elif len(lista_dest) == 1:
                pacote_info = None
                if pacotes_btree is not None:
                    cli_temp = arvore_b_clientes.buscar(chave_busca)
                    if isinstance(cli_temp, dict) and cli_temp.get("pacote"):
                        pacote_info = pacotes_btree.buscar(cli_temp["pacote"])

                resultado = consulta_final_integrada(
                    chave_cliente=chave_busca,
                    destino_codigo=lista_dest[0],
                    arvore_b_clientes=arvore_b_clientes,
                    tabela_hash_paises_ou_pacotes=tabela_hash_paises,
                    grafo=g,
                    origem_codigo=origem,
                    df_clientes=df_clientes,
                    pacote_info=pacote_info,
                )
            else:
                erro = "Informe ao menos um destino válido."

            if resultado and not resultado.get("ok"):
                erro = resultado.get("erro")

        grafo_vis = (
            resultado.get("grafo_vis")
            if resultado and resultado.get("grafo_vis")
            else g.exportar_vis()
        )

        return render_template(
            "grafo_globalsim.html",
            chave=chave,
            origem=origem,
            destinos_texto=destinos_texto,
            resultado=resultado,
            erro=erro,
            grafo_vis=grafo_vis,
        )

    app.register_blueprint(etapa3_bp)