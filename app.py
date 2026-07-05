import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import pandas as pd
import json

st.set_page_config(page_title="Sistema de Infraestrutura de Data Centers", layout="wide")
st.title("🌐 Teoria dos Grafos e Ontologia para Amortização de Impactos Ambientais por Data Centers ⚡💧")

try:
    with open("dados.json", "r", encoding="utf-8") as f:
        dados_json = json.load(f)
except FileNotFoundError:
    st.error("🚨 Erro: O arquivo 'dados.json' não foi encontrado!")
    st.stop()

G = nx.DiGraph()

for no, atributos in dados_json["grafo"]["vertices"].items():
    G.add_node(no, **atributos)

for aresta in dados_json["grafo"]["arestas"]:
    G.add_edge(aresta["origem"], aresta["destino"], weight=aresta["peso"], tipo=aresta["tipo"])
    if aresta["tipo"] == "comunica_com":
        G.add_edge(aresta["destino"], aresta["origem"], weight=aresta["peso"], tipo=aresta["tipo"])

G_metricas = nx.Graph()
G_metricas.add_nodes_from(G.nodes(data=True))

for aresta in dados_json["grafo"]["arestas"]:
    G_metricas.add_edge(
        aresta["origem"],
        aresta["destino"],
        weight=aresta["peso"],
        tipo=aresta["tipo"]
    )

if nx.is_connected(G_metricas):
    diametro = nx.diameter(G_metricas)
else:
    maior_componente = G_metricas.subgraph(
        max(nx.connected_components(G_metricas), key=len)
    ).copy()
    diametro = nx.diameter(maior_componente)

graus = dict(G_metricas.degree())

grau_medio = sum(graus.values()) / G_metricas.number_of_nodes()

centralidade = nx.betweenness_centrality(G_metricas)

hub = max(centralidade, key=centralidade.get)

def encontrar_todos_ciclos(G):
    """
    Retorna todos os ciclos simples de um grafo não direcionado,
    removendo duplicatas por rotação e inversão.
    """

    DG = nx.DiGraph()

    for u, v in G.edges():
        DG.add_edge(u, v)
        DG.add_edge(v, u)

    vistos = set()
    ciclos = []

    for ciclo in nx.simple_cycles(DG):

        if len(ciclo) < 3:
            continue

        n = len(ciclo)

        rotacoes = [
            tuple(ciclo[i:] + ciclo[:i])
            for i in range(n)
        ]

        inv = list(reversed(ciclo))
        rotacoes_inv = [
            tuple(inv[i:] + inv[:i])
            for i in range(n)
        ]

        chave = min(rotacoes + rotacoes_inv)

        if chave not in vistos:
            vistos.add(chave)
            ciclos.append(list(chave))

    return sorted(ciclos, key=len)

DC = G_metricas.subgraph([
    "DC1",
    "DC2",
    "DC3",
    "DC4",
    "DC5",
    "DC6"
])

graus_dcs = dict(DC.degree())
grau_medio_dcs = sum(graus_dcs.values()) / DC.number_of_nodes()

ciclos = encontrar_todos_ciclos(DC)

tem_ciclo = len(ciclos) > 0

posicoes = {
    "DC1": (0, 2), "DC2": (3, 4), "DC3": (6, 2),
    "Fonte1": (-1, 4), "Fonte2": (-2, 2),
    "Fonte3": (3, 6), "Fonte4": (1.5, 5),
    "Fonte5": (7, 4), "Fonte6": (8, 2),
    
    "DC4": (0, -2), "DC5": (3, -4), "DC6": (6, -2),
    "Fonte7": (-1, -4), "Fonte8": (-2, -2),
    "Fonte9": (3, -6), "Fonte10": (1.5, -5),
    "Fonte11": (7, -4), "Fonte12": (8, -2)
}

aba0, aba1, aba2, aba3 = st.tabs([
    "Grafo Estrutural (Matemático)",
    "Esquema da Ontologia", 
    "Grafo com Ontologia", 
    "Análise Comparativa"
])


with aba0:
    st.header("Análise do Grafo Estrutural")
    st.write(
        "Visão matemática das infraestruturas. "
        "Graus entre parênteses nos vértices."
    )

    col1, col2 = st.columns([2, 1])

    with col1:

        fig_puro, ax_puro = plt.subplots(figsize=(10,8))

        arestas_comun = [
            (u, v) for u, v, d in G.edges(data=True)
            if d["tipo"] == "comunica_com"
        ]

        arestas_abast = [
            (u, v) for u, v, d in G.edges(data=True)
            if d["tipo"] == "abastece"
        ]

        nx.draw_networkx_nodes(
            G,
            posicoes,
            node_color="lightgray",
            node_size=700,
            edgecolors="black",
            ax=ax_puro
        )

        nx.draw_networkx_edges(
            G,
            posicoes,
            edgelist=arestas_comun,
            width=2,
            edge_color="gray",
            arrows=False,
            ax=ax_puro
        )

        nx.draw_networkx_edges(
            G,
            posicoes,
            edgelist=arestas_abast,
            width=1.5,
            edge_color="gray",
            arrowstyle="-|>",
            arrowsize=12,
            ax=ax_puro
        )

        labels = {
            no: f"{no}\n({graus[no]})"
            for no in G.nodes()
        }

        nx.draw_networkx_labels(
            G,
            posicoes,
            labels=labels,
            font_size=9,
            font_weight="bold",
            ax=ax_puro
        )

        edge_labels = {}

        for u, v, d in G.edges(data=True):

            if d["tipo"] == "comunica_com":
                if (v, u) not in edge_labels:
                    edge_labels[(u, v)] = d["weight"]
            else:
                edge_labels[(u, v)] = d["weight"]

        nx.draw_networkx_edge_labels(
            G,
            posicoes,
            edge_labels=edge_labels,
            font_size=8,
            font_color="red",
            ax=ax_puro
        )

        ax_puro.axis("off")
        st.pyplot(fig_puro)

    with col2:

        st.subheader("Métricas da Rede")

        st.metric(
            "Total de Vértices",
            G.number_of_nodes()
        )

        st.metric(
            "Total de Arestas",
            len(arestas_comun)//2 + len(arestas_abast)
        )

        st.metric(
            "Grau Médio (Infraestrutura Total)",
            f"{grau_medio:.2f}"
        )

        st.metric(
            "Grau Médio (somente Rede de Dados)",
            f"{grau_medio_dcs:.2f}"
        )
        
        st.metric(
            "Hub (Betweenness, vértice com mais conexões)",
            hub
        )

        st.metric(
            "Valor de Betweenness",
            f"{centralidade[hub]:.3f}"
        )

        st.metric("Diâmetro do Grafo", diametro)

        st.markdown("---")

        st.subheader("Graus dos vértices")

        df_graus = (
            pd.DataFrame({
                "Vértice": list(graus.keys()),
                "Grau": list(graus.values())
            })
            .sort_values("Grau", ascending=False)
        )

        st.dataframe(df_graus, use_container_width=True)

        st.markdown("---")

        st.subheader("Detecção de ciclos")

        if tem_ciclo:

            st.success(f"O grafo possui {len(ciclos)} ciclos simples.")

            for i, ciclo in enumerate(ciclos, 1):
                st.write(f"**{i}:** {' -- '.join(ciclo)} -- {ciclo[0]}")

        else:
            st.info("Não existem ciclos.")

with aba1:
    st.header("Esquema Conceitual da Ontologia")
    st.write("Modelagem semântica (regras, classes e propriedades) do projeto.")
    
    st.image("diagramaOntologia.png", caption="Diagrama de Classes e Relações Semânticas", use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("1. Classes e Atributos Identificados")
        df_classes = pd.DataFrame([
            {"Classe": "Fonte de Recursos", "Subclasses": "Usina de Energia, Reservatório de Água", "Atributos-Chave": "energia_disponivel, agua_disponivel"},
            {"Classe": "Data Center", "Subclasses": "sem subclasses", "Atributos-Chave": "demanda_energia, demanda_agua"},
            {"Classe": "Região", "Subclasses": "sem subclasses", "Atributos-Chave": "status_critico"}
        ])
        st.table(df_classes)
        
    with c2:
        st.subheader("2. Relações com Semântica Explícita (Triplas)")
        df_relacoes = pd.DataFrame([
            {"Sujeito": "Recurso", "Predicado": "abastece", "Objeto": "Data Center"},
            {"Sujeito": "Data Center", "Predicado": "localizado_em", "Objeto": "Região"},
            {"Sujeito": "Data Center", "Predicado": "comunica_com", "Objeto": "Data Center"}
        ])
        st.table(df_relacoes)
        
    st.markdown("---")
    st.subheader("Gatilho Lógico de Inferência (Regra/Restrição Semântica)")
    st.info("""
    **SE** ('X_disponivel' < 'demanda_X')  
    **ENTÃO** 'status_critico' = TRUE  
    **AÇÃO:** Redirecionar automaticamente os usuários para o Data Center ativo mais próximo que suporte a carga.
    """)

with aba2:
    st.header("Análise com Camada Ontológica")
    st.write(
    "Grafo estrutural enriquecido semanticamente. As região são centradas em cada Data Center (verde), com suas respectivas fontes de energia (amarelo) e água (azul)."
    )
    
    col1_sem, col2_sem = st.columns([2, 1])
    with col1_sem:
        fig_sem, ax_sem = plt.subplots(figsize=(10, 8))
        
        cores_nos = []
        for no in G.nodes():
            if "DC" in no:
                cores_nos.append("#bbffc1")
            elif G.nodes[no].get("subclasse") == "Usina_de_Energia":
                cores_nos.append("#fffeb2")
            else:
                cores_nos.append("#b9d5ff")
                
        nx.draw_networkx_nodes(G, posicoes, node_color=cores_nos, node_size=750, edgecolors="#1565c0", ax=ax_sem)
        
        arestas_comun = [(u, v) for u, v, d in G.edges(data=True) if d['tipo'] == 'comunica_com']
        arestas_abast = [(u, v) for u, v, d in G.edges(data=True) if d['tipo'] == 'abastece']
        
        nx.draw_networkx_edges(G, posicoes, edgelist=arestas_comun, width=2.5, edge_color="#1976d2", arrows=False, ax=ax_sem)
        nx.draw_networkx_edges(G, posicoes, edgelist=arestas_abast, width=1.5, edge_color="gray", style="dashed", arrowstyle="-|>", arrowsize=15, ax=ax_sem)

        labels = {
            no: f"{no}\nG={graus[no]}"
            for no in G.nodes()
        }

        nx.draw_networkx_labels(
            G,
            posicoes,
            labels=labels,
            font_size=9,
            font_weight="bold",
            ax=ax_sem
        )
        
        edge_labels = {}

        for u, v, d in G.edges(data=True):

            if d["tipo"] == "comunica_com":
                if (v, u) not in edge_labels:
                    edge_labels[(u, v)] = d["weight"]
            else:
                edge_labels[(u, v)] = d["weight"]

        nx.draw_networkx_edge_labels(
            G,
            posicoes,
            edge_labels=edge_labels,
            font_size=9,
            font_color="red",
            ax=ax_sem
        )
        
        regioes = {
            "Região DC1": (-2.4, 1.1, 2.6, 3.8),
            "Região DC2": (0.7, 2.8, 3.1, 3.2),
            "Região DC3": (5.2, 1.1, 3.2, 3.8),
            "Região DC4": (-2.4, -4.8, 2.6, 3.8),
            "Região DC5": (0.7, -6.4, 3.1, 3.2),
            "Região DC6": (5.2, -4.8, 3.2, 3.8),
        }

        cores = [
            "#1976d2",
            "#00897b",
            "#ef6c00",
            "#8e24aa",
            "#c62828",
            "#2e7d32",
        ]

        for (nome, (x, y, w, h)), cor in zip(regioes.items(), cores):

            ax_sem.add_patch(
                patches.Rectangle(
                    (x, y),
                    w,
                    h,
                    linewidth=2,
                    edgecolor=cor,
                    facecolor="none",
                    linestyle="--"
                )
            )

            ax_sem.text(
                x + 0.1,
                y + h + 0.15,
                nome,
                fontsize=9,
                color=cor,
                fontweight="bold"
            )
        
        ax_sem.set_xlim(-3.5, 9)
        ax_sem.set_ylim(-7.5, 7.5)
        ax_sem.axis("off")
        st.pyplot(fig_sem)
        
    with col2_sem:
        st.subheader("Significação do Grafo")
        st.markdown("""No grafo, os pesos das arestas são baseados numa métrica de custo abstrato.

        * Fonte -- Data Center: 
        indisponibilidade do recurso 
        (maior, menos recursos disponíveis).

        * Data Center -- Data Center: 
        latência de comunicação 
        (maior, conexão menos eficiente para usuários).
        """)

        
        df_nos = pd.DataFrame.from_dict(
            dados_json["grafo"]["vertices"],
            orient="index"
        )

        df_nos.index.name = "Elemento"

        st.dataframe(
            df_nos[
                ["classe", "regiao"]
            ].sort_values("regiao")
        )


fontes_por_dc = {}

for u, v, d in G.edges(data=True):
    if d["tipo"] == "abastece":
        fontes_por_dc.setdefault(v, []).append(u)

status_dc = {}

for dc in [n for n in G.nodes if n.startswith("DC")]:

    energia_oferta = 0
    agua_oferta = 0

    for fonte in fontes_por_dc.get(dc, []):
        atributos = G.nodes[fonte]

        energia_oferta += atributos.get("energia_disponivel", 0)
        agua_oferta += atributos.get("agua_disponivel", 0)

    energia_demanda = G.nodes[dc].get("demanda_energia", 0)
    agua_demanda = G.nodes[dc].get("demanda_agua", 0)

    critico = (
        energia_oferta < energia_demanda or
        agua_oferta < agua_demanda
    )

    status_dc[dc] = {
        "energia_oferta": energia_oferta,
        "agua_oferta": agua_oferta,
        "energia_demanda": energia_demanda,
        "agua_demanda": agua_demanda,
        "critico": critico
    }

with aba3:

    st.header("Comparação: Grafo Estrutural × Grafo + Ontologia")

    st.write(
        """
        A Ontologia compara a oferta de recursos de cada região das fontes respectivas com a demanda do Data Center correspondente.

        Quando a oferta é insuficiente, o Data Center é marcado como crítico,
        deixando de ser um destino válido para novos usuários e repassando esses usuários para outros DCs que os suportem.
        """
    )

    st.subheader("1. Inferências realizadas")

    tabela = []

    for dc, dados in status_dc.items():

        tabela.append({
            "DC": dc,
            "Energia": f'{dados["energia_oferta"]}/{dados["energia_demanda"]}',
            "Água": f'{dados["agua_oferta"]}/{dados["agua_demanda"]}',
            "Status": "🔴 Crítico" if dados["critico"] else "🟢 Operacional"
        })

    st.table(pd.DataFrame(tabela))

    st.markdown("---")
    st.subheader("2. Mudança de decisão (Antes × Depois da Ontologia)")

    dcs = sorted([n for n in G_metricas.nodes() if n.startswith("DC")])

    dcs_criticos = [dc for dc, dados in status_dc.items() if dados["critico"]]

    if not dcs_criticos:

        st.success(
            "Nenhum Data Center foi considerado crítico. "
            "Neste cenário, a Ontologia não altera a decisão do grafo."
        )

    else:

        st.warning(
            f"A Ontologia identificou {len(dcs_criticos)} Data Center(s) em regiões crítica(s): "
            + ", ".join(dcs_criticos)
        )

        G_sem = G_metricas.copy()

        for dc in dcs_criticos:
            if dc in G_sem:
                G_sem.remove_node(dc)

        for origem in dcs_criticos:

            st.markdown("---")
            st.subheader(f"Região do {origem}")


            st.markdown("### Antes da Ontologia")

            st.success(
                f"""
    Destino escolhido:

    **{origem}**

    O sistema considera apenas a proximidade geográfica,
    portanto envia os usuários para o Data Center local.
    """
            )


            st.markdown("### Depois da Ontologia")

            candidatos = []

            for destino in dcs:

                if destino == origem:
                    continue

                if destino in dcs_criticos:
                    continue

                try:

                    caminho = nx.shortest_path(
                        G_metricas,
                        source=origem,
                        target=destino,
                        weight="weight"
                    )

                    custo = nx.shortest_path_length(
                        G_metricas,
                        source=origem,
                        target=destino,
                        weight="weight"
                    )

                    candidatos.append((destino, custo, caminho))

                except nx.NetworkXNoPath:
                    pass

            if candidatos:

                candidatos.sort(key=lambda x: x[1])

                novo_dc, custo, caminho = candidatos[0]

                st.error(
                f"""
                    A Ontologia detectou que **{origem}** está em estado crítico.

                    • Oferta/Demanda de energia: {status_dc[origem]["energia_oferta"]}/{status_dc[origem]["energia_demanda"]}

                    • Oferta/Demanda de água: {status_dc[origem]["agua_oferta"]}/{status_dc[origem]["agua_demanda"]}

                    Como consequência, o Data Center foi removido da decisão.

                    Novo DC que suporta usuários escolhido:

                    **{novo_dc}**

                    Latência total:

                    **{custo}**
                    """
                )

                st.write("Novo caminho encontrado:")

                st.code(" -- ".join(caminho))

            else:

                st.error(
                    "Após remover os Data Centers críticos, "
                    "não existe outro destino acessível."
                )
