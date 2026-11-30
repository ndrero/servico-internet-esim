from collections import deque
import heapq
from typing import Any, Dict, List, Optional, Set, Tuple


class GrafoGlobalSIM:
    """Grafo ponderado da rede internacional da GlobalSIM (pesos = latência em ms)."""

    def __init__(self) -> None:
        self.adjacencia: Dict[str, Dict[str, int]] = {}
        self.nomes_paises: Dict[str, str] = {}

    def adicionar_pais(self, codigo: str, nome: str) -> None:
        codigo = codigo.strip().upper()
        self.nomes_paises[codigo] = nome
        self.adjacencia.setdefault(codigo, {})

    def adicionar_conexao(
        self, origem: str, destino: str, latencia_ms: int, bidirecional: bool = True
    ) -> None:
        origem = origem.strip().upper()
        destino = destino.strip().upper()
        self.adicionar_pais(origem, self.nomes_paises.get(origem, origem))
        self.adicionar_pais(destino, self.nomes_paises.get(destino, destino))
        self.adjacencia[origem][destino] = int(latencia_ms)
        if bidirecional:
            self.adjacencia[destino][origem] = int(latencia_ms)

    def existe_no(self, codigo: str) -> bool:
        return codigo.strip().upper() in self.adjacencia

    def bfs(self, inicio: str) -> List[str]:
        """Busca em Largura (Breadth-First Search)."""
        inicio = inicio.strip().upper()
        if inicio not in self.adjacencia:
            return []

        visitados: Set[str] = {inicio}
        fila: deque[str] = deque([inicio])
        ordem: List[str] = []

        while fila:
            atual = fila.popleft()
            ordem.append(atual)
            for vizinho in self.adjacencia[atual]:
                if vizinho not in visitados:
                    visitados.add(vizinho)
                    fila.append(vizinho)

        return ordem

    def dfs(self, inicio: str) -> List[str]:
        """Busca em Profundidade (Depth-First Search)."""
        inicio = inicio.strip().upper()
        if inicio not in self.adjacencia:
            return []

        visitados: Set[str] = set()
        ordem: List[str] = []

        def _visitar(no: str) -> None:
            visitados.add(no)
            ordem.append(no)
            for vizinho in self.adjacencia[no]:
                if vizinho not in visitados:
                    _visitar(vizinho)

        _visitar(inicio)
        return ordem

    def dijkstra(self, origem: str, destino: str) -> Optional[Tuple[int, List[str]]]:
        """Retorna (menor_latencia_ms, caminho_de_codigos) via Dijkstra."""
        origem = origem.strip().upper()
        destino = destino.strip().upper()

        if origem not in self.adjacencia or destino not in self.adjacencia:
            return None

        distancias: Dict[str, float] = {no: float("inf") for no in self.adjacencia}
        anteriores: Dict[str, Optional[str]] = {no: None for no in self.adjacencia}
        distancias[origem] = 0
        heap: List[Tuple[int, str]] = [(0, origem)]

        while heap:
            lat_atual, atual = heapq.heappop(heap)
            if atual == destino:
                break
            if lat_atual > distancias[atual]:
                continue

            for vizinho, peso in self.adjacencia[atual].items():
                nova_lat = lat_atual + peso
                if nova_lat < distancias[vizinho]:
                    distancias[vizinho] = nova_lat
                    anteriores[vizinho] = atual
                    heapq.heappush(heap, (nova_lat, vizinho))

        if distancias[destino] == float("inf"):
            return None

        caminho: List[str] = []
        passo: Optional[str] = destino
        while passo is not None:
            caminho.append(passo)
            passo = anteriores[passo]
        caminho.reverse()

        return int(distancias[destino]), caminho

    def formatar_rota(self, rota: List[str]) -> str:
        return " → ".join(self.nomes_paises.get(cod, cod) for cod in rota)

    def exportar_vis(
        self,
        rota_destaque: Optional[List[str]] = None,
        apenas_consulta: bool = False,
    ) -> Dict[str, Any]:
        """Gera o diagrama completo da rede ou o diagrama exclusivo da consulta realizada."""
        rota_destaque = [c.strip().upper() for c in (rota_destaque or []) if c.strip()]

        posicoes_e_cores: Dict[str, Tuple[int, int, str, str]] = {
            "BR": (-180, -150, "#c8eab8", "#4d7c3f"),
            "US": (180, -150, "#bce3fa", "#3b6e8c"),
            "PT": (-180, -30, "#f7cfa0", "#8c5d2a"),
            "CA": (180, -30, "#dcd0fa", "#5b4b8a"),
            "ES": (-260, 95, "#f5b5b5", "#8c3b3b"),
            "FR": (-95, 95, "#faebb6", "#8a7528"),
            "JP": (220, 95, "#f2c6eb", "#824578"),
            "IT": (-95, 215, "#bdeef5", "#2d6e78"),
        }

        if apenas_consulta and rota_destaque:
            nos_unicos: List[str] = []
            for c in rota_destaque:
                if c not in nos_unicos:
                    nos_unicos.append(c)

            espacamento = 165
            offset_x = -((len(nos_unicos) - 1) * espacamento) // 2

            nodes = []
            for idx, cod in enumerate(nos_unicos):
                nome = self.nomes_paises.get(cod, cod)
                _, _, bg, border = posicoes_e_cores.get(cod, (0, 0, "#d9ebfb", "#0f4a96"))
                papel = (
                    "Origem"
                    if idx == 0
                    else ("Destino" if idx == len(nos_unicos) - 1 else f"Salto {idx}")
                )
                nodes.append({
                    "id": cod,
                    "label": f"{cod}\n{nome}\n({papel})",
                    "nome": nome,
                    "x": offset_x + idx * espacamento,
                    "y": 0,
                    "bg": bg,
                    "border": "#0f4a96",
                    "destacado": True,
                })

            edges = []
            for i in range(len(rota_destaque) - 1):
                u, v = rota_destaque[i], rota_destaque[i + 1]
                lat = self.adjacencia.get(u, {}).get(v, 0)
                edges.append({
                    "from": u,
                    "to": v,
                    "label": f"{i + 1}º ({lat} ms)",
                    "latencia_ms": lat,
                    "destacada": True,
                    "direcionada": True,
                })

            return {"nodes": nodes, "edges": edges, "modo": "consulta"}

        arestas_destaque: Set[Tuple[str, str]] = set()
        for i in range(len(rota_destaque) - 1):
            a, b = rota_destaque[i], rota_destaque[i + 1]
            arestas_destaque.add((a, b) if a < b else (b, a))

        nodes = []
        for cod, nome in self.nomes_paises.items():
            x, y, bg, border = posicoes_e_cores.get(cod, (0, 0, "#ffffff", "#5b86b5"))
            nodes.append({
                "id": cod,
                "label": f"{cod}\n{nome}",
                "nome": nome,
                "x": x,
                "y": y,
                "bg": bg,
                "border": border,
                "destacado": cod in rota_destaque,
            })

        edges = []
        vistas: Set[Tuple[str, str]] = set()
        for u, vizinhos in self.adjacencia.items():
            for v, lat in vizinhos.items():
                chave = (u, v) if u < v else (v, u)
                if chave in vistas:
                    continue
                vistas.add(chave)
                edges.append({
                    "from": u,
                    "to": v,
                    "label": str(lat),
                    "latencia_ms": lat,
                    "destacada": chave in arestas_destaque,
                    "direcionada": False,
                })

        return {"nodes": nodes, "edges": edges, "modo": "rede"}


def criar_grafo_padrao() -> GrafoGlobalSIM:
    g = GrafoGlobalSIM()
    paises = {
        "BR": "Brasil",
        "US": "Estados Unidos",
        "PT": "Portugal",
        "CA": "Canadá",
        "ES": "Espanha",
        "FR": "França",
        "JP": "Japão",
        "IT": "Itália",
    }
    for cod, nome in paises.items():
        g.adicionar_pais(cod, nome)

    for u, v, lat in [
        ("BR", "US", 80),
        ("BR", "PT", 120),
        ("US", "CA", 20),
        ("PT", "ES", 30),
        ("PT", "FR", 40),
        ("CA", "JP", 110),
        ("FR", "IT", 25),
    ]:
        g.adicionar_conexao(u, v, lat)

    return g


def resolver_cliente_btree(arvore_b: Any, chave: Any, df_clientes: Any = None) -> Optional[Dict[str, Any]]:
    """Busca na Árvore B e resolve o registro (dict, objeto ou índice de DataFrame)."""
    elemento = arvore_b.buscar(chave)
    if elemento is None:
        return None
    if isinstance(elemento, dict):
        return elemento
    if hasattr(elemento, "__dict__"):
        return vars(elemento)
    if df_clientes is not None:
        try:
            if hasattr(df_clientes, "loc") and elemento in df_clientes.index:
                return df_clientes.loc[elemento].to_dict()
            if hasattr(df_clientes, "iloc"):
                return df_clientes.iloc[int(elemento)].to_dict()
        except Exception:
            pass
    return {"chave_btree": chave, "elemento": elemento}


def consulta_final_integrada(
    chave_cliente: Any,
    destino_codigo: str,
    arvore_b_clientes: Any,
    tabela_hash_paises_ou_pacotes: Dict[str, Any],
    grafo: GrafoGlobalSIM,
    origem_codigo: str = "BR",
    df_clientes: Any = None,
    pacote_info: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Executa os 6 passos da Consulta Final Integrada."""
    destino = destino_codigo.strip().upper()
    origem = origem_codigo.strip().upper()

    cliente = resolver_cliente_btree(arvore_b_clientes, chave_cliente, df_clientes)
    if not cliente:
        return {"ok": False, "erro": f"Cliente '{chave_cliente}' não encontrado na Árvore B."}

    entrada_hash = tabela_hash_paises_ou_pacotes.get(destino)
    if entrada_hash is None:
        for _, val in tabela_hash_paises_ou_pacotes.items():
            if isinstance(val, dict) and destino in [c.upper() for c in val.get("paises", [])]:
                entrada_hash = val
                break

    cobertura_disponivel = entrada_hash is not None
    codigo_pacote = cliente.get("pacote") or cliente.get("codigo_pacote") or "N/A"
    p_info = pacote_info if isinstance(pacote_info, dict) else {}

    origem_ok = grafo.existe_no(origem)
    destino_ok = grafo.existe_no(destino)

    rota_codigos: List[str] = []
    latencia_total: Optional[int] = None
    saltos_detalhados: List[Dict[str, Any]] = []

    if cobertura_disponivel and origem_ok and destino_ok:
        res = grafo.dijkstra(origem, destino)
        if res:
            latencia_total, rota_codigos = res
            acumulado = 0
            for i in range(len(rota_codigos) - 1):
                u, v = rota_codigos[i], rota_codigos[i + 1]
                lat_salto = grafo.adjacencia[u][v]
                acumulado += lat_salto
                saltos_detalhados.append({
                    "ordem": i + 1,
                    "de_cod": u,
                    "de_nome": grafo.nomes_paises.get(u, u),
                    "para_cod": v,
                    "para_nome": grafo.nomes_paises.get(v, v),
                    "latencia_ms": lat_salto,
                    "acumulada_ms": acumulado,
                })

    nome_destino = (
        entrada_hash.get("pais")
        if isinstance(entrada_hash, dict) and entrada_hash.get("pais")
        else grafo.nomes_paises.get(destino, destino)
    )
    tecnologia = (
        entrada_hash.get("tecnologia")
        if isinstance(entrada_hash, dict) and entrada_hash.get("tecnologia")
        else p_info.get("tecnologia", "5G")
    )

    ok = bool(cobertura_disponivel and rota_codigos)

    texto_formatado = "\n".join([
        "CONSULTA DE CONECTIVIDADE",
        f"Cliente: {cliente.get('nome', chave_cliente)}",
        f"eSIM: {cliente.get('esim', 'N/A')}",
        f"Status: {str(cliente.get('status', 'Ativo')).capitalize()}",
        f"Pacote: {p_info.get('nome', codigo_pacote)}",
        f"Dados: {p_info.get('dados', cliente.get('dados', 'N/A'))}",
        f"Validade: {p_info.get('validade', cliente.get('validade', 'N/A'))}",
        f"Destino: {nome_destino}",
        f"Cobertura: {'Disponível' if ok else 'Indisponível'}",
        f"Tecnologia: {tecnologia}",
        "Melhor rota:",
        grafo.formatar_rota(rota_codigos) if rota_codigos else "Indisponível",
        f"Latência estimada: {f'{latencia_total} ms' if latencia_total is not None else 'Indisponível'}",
    ])

    return {
        "ok": ok,
        "erro": None if ok else f"Sem rota ou cobertura disponível de {origem} para {destino}.",
        "texto": texto_formatado,
        "cliente": cliente,
        "pacote": codigo_pacote,
        "origem": origem,
        "destino": destino,
        "nome_destino": nome_destino,
        "cobertura": "Disponível" if ok else "Indisponível",
        "tecnologia": tecnologia,
        "melhor_rota": rota_codigos,
        "melhor_rota_nomes": grafo.formatar_rota(rota_codigos) if rota_codigos else "Indisponível",
        "latencia_ms": latencia_total,
        "saltos": saltos_detalhados,
        "bfs": grafo.bfs(origem),
        "dfs": grafo.dfs(origem),
        "grafo_vis": grafo.exportar_vis(rota_destaque=rota_codigos, apenas_consulta=ok),
    }


def planejar_viagem_multi_destinos_btree(
    chave_cliente: Any,
    lista_destinos: List[str],
    arvore_b_clientes: Any,
    grafo: GrafoGlobalSIM,
    origem_inicial: str = "BR",
    df_clientes: Any = None,
) -> Dict[str, Any]:
    """Diferencial: planejamento de múltiplos destinos consultando cliente na Árvore B + Dijkstra."""
    cliente = resolver_cliente_btree(arvore_b_clientes, chave_cliente, df_clientes)
    if not cliente:
        return {"ok": False, "erro": f"Cliente '{chave_cliente}' não encontrado na Árvore B."}

    atual = origem_inicial.strip().upper()
    pernas = []
    saltos_detalhados: List[Dict[str, Any]] = []
    latencia_acumulada = 0
    nos_percorridos: List[str] = [atual] if grafo.existe_no(atual) else []

    for dest_raw in lista_destinos:
        dest = dest_raw.strip().upper()
        if not dest:
            continue
        rota_res = grafo.dijkstra(atual, dest)
        if not rota_res:
            return {
                "ok": False,
                "cliente": cliente,
                "erro": f"Sem rota no grafo entre {atual} e {dest}.",
            }
        lat_perna, caminho_perna = rota_res
        latencia_acumulada += lat_perna
        pernas.append({
            "origem": atual,
            "destino": dest,
            "latencia_ms": lat_perna,
            "caminho": caminho_perna,
            "caminho_formatado": grafo.formatar_rota(caminho_perna),
        })
        for i in range(len(caminho_perna) - 1):
            u, v = caminho_perna[i], caminho_perna[i + 1]
            lat_salto = grafo.adjacencia[u][v]
            prev_acum = saltos_detalhados[-1]["acumulada_ms"] if saltos_detalhados else 0
            saltos_detalhados.append({
                "ordem": len(saltos_detalhados) + 1,
                "de_cod": u,
                "de_nome": grafo.nomes_paises.get(u, u),
                "para_cod": v,
                "para_nome": grafo.nomes_paises.get(v, v),
                "latencia_ms": lat_salto,
                "acumulada_ms": prev_acum + lat_salto,
            })
        for no in caminho_perna:
            if not nos_percorridos or nos_percorridos[-1] != no:
                nos_percorridos.append(no)
        atual = dest

    return {
        "ok": True,
        "cliente": cliente,
        "pernas": pernas,
        "saltos": saltos_detalhados,
        "latencia_total_ms": latencia_acumulada,
        "nos_percorridos": nos_percorridos,
        "bfs_origem": grafo.bfs(nos_percorridos[0]) if nos_percorridos else [],
        "dfs_origem": grafo.dfs(nos_percorridos[0]) if nos_percorridos else [],
        "grafo_vis": grafo.exportar_vis(rota_destaque=nos_percorridos, apenas_consulta=True),
    }