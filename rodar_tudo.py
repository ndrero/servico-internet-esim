import main as app_principal
from blueprint_etapa3 import registrar_rota_etapa3
from grafo_globalsim import criar_grafo_padrao

registrar_rota_etapa3(
    app=app_principal.app,
    arvore_b_clientes=app_principal.clientes,
    tabela_hash_paises=app_principal.paises,
    df_clientes=app_principal.clientes.df,
    grafo=criar_grafo_padrao(),
    pacotes_btree=app_principal.pacotes,
)

if __name__ == "__main__":
    app_principal.app.run(debug=True, port=5000)
    