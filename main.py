import networkx as nx
import matplotlib.pyplot as plt
from datos import zonas, conexiones

grafo = nx.Graph()

grafo.add_nodes_from(zonas)
grafo.add_weighted_edges_from(conexiones)

posiciones = {
    "San Miguel": (0, 3),
    "Pueblo Libre": (2, 3),
    "Jesús María": (4, 3),
    "Lince": (6, 3),
    "San Isidro": (4, 1),
    "Miraflores": (1, -1),
    "Surco": (5, -1),
    "La Molina": (8, 0)
}

plt.figure(figsize=(13, 8))

nx.draw(
    grafo,
    posiciones,
    with_labels=True,
    node_color="#BDE0FE",
    node_size=3500,
    font_size=10,
    font_weight="bold",
    edge_color="#64748B",
    width=2
)

pesos = nx.get_edge_attributes(grafo, "weight")

nx.draw_networkx_edge_labels(
    grafo,
    posiciones,
    edge_labels=pesos
)

plt.title("Red logística de FastDelivery Perú")
plt.tight_layout()
plt.savefig("Evidencia_01_Grafo.png", dpi=300)
plt.show()
origen = "Miraflores"
destino = "La Molina"

# Algoritmo de Dijkstra
ruta_dijkstra = nx.dijkstra_path(
    grafo, origen, destino, weight="weight"
)

tiempo_dijkstra = nx.dijkstra_path_length(
    grafo, origen, destino, weight="weight"
)

# Algoritmo de Floyd-Warshall
predecesores, distancias = nx.floyd_warshall_predecessor_and_distance(
    grafo, weight="weight"
)

ruta_floyd = nx.reconstruct_path(
    origen, destino, predecesores
)

tiempo_floyd = distancias[origen][destino]

# Resultados
print("\n===== ALGORITMO DIJKSTRA =====")
print("Ruta:", " -> ".join(ruta_dijkstra))
print("Tiempo:", tiempo_dijkstra, "minutos")

print("\n===== ALGORITMO FLOYD-WARSHALL =====")
print("Ruta:", " -> ".join(ruta_floyd))
print("Tiempo:", tiempo_floyd, "minutos")

import pandas as pd

# Simulacion de congestion vehicular
grafo_congestion = grafo.copy()

grafo_congestion["Miraflores"]["Surco"]["weight"] = 28
grafo_congestion["Surco"]["La Molina"]["weight"] = 24

ruta_aleatoria = [
    "Miraflores",
    "San Miguel",
    "Pueblo Libre",
    "Jesús María",
    "Lince",
    "La Molina"
]

ruta_optimizada = nx.dijkstra_path(
    grafo_congestion,
    origen,
    destino,
    weight="weight"
)

alternativas = {
    "Aleatoria": ruta_aleatoria,
    "Sin considerar congestion": ruta_dijkstra,
    "Optimizada": ruta_optimizada
}

resultados = []

for nombre, ruta in alternativas.items():
    tiempo = sum(
        grafo_congestion[a][b]["weight"]
        for a, b in zip(ruta, ruta[1:])
    )

    resultados.append({
        "Alternativa": nombre,
        "Tiempo (min)": tiempo,
        "Zonas visitadas": len(ruta),
        "Cumple 45 min": "Si" if tiempo <= 45 else "No"
    })

tabla = pd.DataFrame(resultados)

print("\n===== COMPARACION DE RUTAS =====")
print(tabla.to_string(index=False))

tabla.to_csv(
    "Evidencia_03_Comparacion.csv",
    index=False,
    encoding="utf-8-sig"
)
# Generar imagen de la tabla comparativa
fig, ax = plt.subplots(figsize=(12, 3.5))

ax.axis("off")

tabla_visual = ax.table(
    cellText=tabla.values,
    colLabels=tabla.columns,
    cellLoc="center",
    colWidths=[0.34, 0.20, 0.23, 0.23],
    loc="center"
)

tabla_visual.auto_set_font_size(False)
tabla_visual.set_fontsize(11)
tabla_visual.scale(1, 2.3)

for (fila, columna), celda in tabla_visual.get_celld().items():

    celda.set_edgecolor("#CBD5E1")

    if fila == 0:
        celda.set_facecolor("#1E3A5F")
        celda.set_text_props(
            color="white",
            weight="bold"
        )

    elif fila == 3:
        celda.set_facecolor("#DCFCE7")

    else:
        celda.set_facecolor("#F1F5F9")

plt.title(
    "Comparación de alternativas de entrega",
    fontsize=16,
    fontweight="bold",
    pad=20
)

plt.savefig(
    "Evidencia_03_Comparacion.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()
# EXPERIMENTO: ESCENARIOS DE CONGESTION

grafo_moderado = grafo.copy()

for a, b in grafo_moderado.edges():
    grafo_moderado[a][b]["weight"] = round(
        grafo[a][b]["weight"] * 1.30, 2
    )

escenarios = {
    "Normal": grafo,
    "Moderada": grafo_moderado,
    "Alta localizada": grafo_congestion
}

resultados_escenarios = []

for nombre, red in escenarios.items():

    ruta = nx.dijkstra_path(
        red, origen, destino, weight="weight"
    )

    tiempo = nx.dijkstra_path_length(
        red, origen, destino, weight="weight"
    )

    resultados_escenarios.append({
        "Escenario": nombre,
        "Tiempo": round(tiempo, 2),
        "Zonas": len(ruta),
        "Cumple": "Si" if tiempo <= 45 else "No"
    })

    print(nombre, ":", " -> ".join(ruta))

tabla_escenarios = pd.DataFrame(resultados_escenarios)

print(tabla_escenarios.to_string(index=False))

# Generar grafico
fig, ax = plt.subplots(figsize=(10, 5))

barras = ax.bar(
    tabla_escenarios["Escenario"],
    tabla_escenarios["Tiempo"],
    color=["#60A5FA", "#F59E0B", "#EF4444"],
    width=0.5
)

ax.bar_label(barras, fmt="%.1f min", padding=5)

ax.axhline(
    y=45,
    color="#475569",
    linestyle="--",
    label="Limite de entrega: 45 min"
)

ax.set_title(
    "Tiempo minimo segun escenario de congestion",
    fontsize=15,
    fontweight="bold"
)

ax.set_ylabel("Tiempo de desplazamiento (min)")
ax.set_ylim(0, 55)
ax.legend()
ax.grid(axis="y", alpha=0.2)
ax.set_axisbelow(True)

plt.tight_layout()

plt.savefig(
    "Evidencia_04_Escenarios.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()
from itertools import permutations

pedidos = [
    ("Miraflores", "Lince"),
    ("San Isidro", "Pueblo Libre"),
    ("Jesús María", "San Miguel")
]

zonas_pedidos = list(dict.fromkeys(
    zona for pedido in pedidos for zona in pedido
))

mejor_ruta = None
mejor_tiempo = float("inf")
mejores_entregas = {}

# Evaluar todas las rutas posibles
for ruta in permutations(grafo_congestion.nodes):

    if ruta[0] != "Miraflores":
        continue

    for longitud in range(6, 9):

        recorrido = ruta[:longitud]

        if not set(zonas_pedidos).issubset(recorrido):
            continue

        if not all(
            recorrido.index(a) < recorrido.index(b)
            for a, b in pedidos
        ):
            continue

        if not all(
            grafo_congestion.has_edge(a, b)
            for a, b in zip(recorrido, recorrido[1:])
        ):
            continue

        tiempos = {recorrido[0]: 0}

        for a, b in zip(recorrido, recorrido[1:]):
            tiempos[b] = (
                tiempos[a] +
                grafo_congestion[a][b]["weight"]
            )

        entregas = {
            i + 1: tiempos[b] - tiempos[a]
            for i, (a, b) in enumerate(pedidos)
        }

        tiempo_total = tiempos[recorrido[-1]]

        if all(t <= 45 for t in entregas.values()):

            if tiempo_total < mejor_tiempo:
                mejor_tiempo = tiempo_total
                mejor_ruta = recorrido
                mejores_entregas = entregas

print("\n===== OPTIMIZACION DE TRES PEDIDOS =====")

if mejor_ruta:
    print("Ruta:", " -> ".join(mejor_ruta))
    print("Tiempo total:", mejor_tiempo, "minutos")

    for pedido, tiempo in mejores_entregas.items():
        print("Pedido", pedido, ":", tiempo, "minutos")
else:
    print("No existe una ruta factible")

if mejor_ruta:

    fig, ax = plt.subplots(figsize=(11, 4))

    ax.axis("off")

    datos_entregas = [
        [
            f"Pedido {i}",
            f"{tiempo} min",
            "Cumple"
        ]
        for i, tiempo in mejores_entregas.items()
    ]

    t = ax.table(
        cellText=datos_entregas,
        colLabels=[
            "Pedido",
            "Tiempo de entrega",
            "Limite de 45 min"
        ],
        cellLoc="center",
        loc="center"
    )

    t.auto_set_font_size(False)
    t.set_fontsize(12)
    t.scale(1, 2)

    for (fila, columna), celda in t.get_celld().items():
        celda.set_edgecolor("#CBD5E1")

        if fila == 0:
            celda.set_facecolor("#1E3A5F")
            celda.set_text_props(color="white", weight="bold")
        else:
            celda.set_facecolor("#DCFCE7")

    plt.title(
        f"Optimizacion de tres pedidos\n"
        f"Tiempo total del recorrido: {mejor_tiempo} min",
        fontsize=15,
        fontweight="bold"
    )

    plt.savefig(
        "Evidencia_05_Pedidos.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()
if mejor_ruta:

    fig, ax = plt.subplots(figsize=(14, 8))

    aristas_optimas = list(
        zip(mejor_ruta, mejor_ruta[1:])
    )

    aristas_criticas = [
        ("Miraflores", "Surco"),
        ("Surco", "La Molina")
    ]

    nx.draw_networkx_nodes(
        grafo_congestion,
        posiciones,
        node_color=[
            "#BBF7D0" if zona in mejor_ruta else "#BFDBFE"
            for zona in grafo_congestion.nodes
        ],
        node_size=3500,
        ax=ax
    )

    nx.draw_networkx_labels(
        grafo_congestion,
        posiciones,
        font_size=10,
        font_weight="bold",
        ax=ax
    )

    nx.draw_networkx_edges(
        grafo_congestion,
        posiciones,
        edge_color="#CBD5E1",
        width=2,
        ax=ax
    )

    nx.draw_networkx_edges(
        grafo_congestion,
        posiciones,
        edgelist=aristas_criticas,
        edge_color="#DC2626",
        width=3,
        style="dashed",
        ax=ax
    )

    nx.draw_networkx_edges(
        grafo_congestion,
        posiciones,
        edgelist=aristas_optimas,
        edge_color="#16A34A",
        width=4,
        arrows=True,
        arrowstyle="-|>",
        arrowsize=20,
        node_size=3500,
        ax=ax
    )

    nx.draw_networkx_edge_labels(
        grafo_congestion,
        posiciones,
        edge_labels=nx.get_edge_attributes(
            grafo_congestion, "weight"
        ),
        font_size=11,
        ax=ax
    )

    from matplotlib.lines import Line2D

    leyenda = [
        Line2D([0], [0], color="#16A34A",
               lw=4, label="Ruta optima"),
        Line2D([0], [0], color="#DC2626",
               lw=3, linestyle="--",
               label="Tramos congestionados"),
        Line2D([0], [0], color="#CBD5E1",
               lw=2, label="Otras conexiones")
    ]

    ax.legend(handles=leyenda, loc="upper right")

    ax.set_title(
        f"Ruta optima de FastDelivery Peru\n"
        f"3 pedidos - Tiempo total: {mejor_tiempo} minutos",
        fontsize=17,
        fontweight="bold",
        pad=25
    )

    ax.set_xlabel("Coordenada X")
    ax.set_ylabel("Coordenada Y")

    ax.set_axis_on()
    ax.tick_params(
        left=True,
        bottom=True,
        labelleft=True,
        labelbottom=True
    )

    ax.grid(alpha=0.15)

    plt.savefig(
        "Evidencia_06_Ruta_Optima.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()
    # EVIDENCIA 02: Comparacion de algoritmos

fig, ax = plt.subplots(figsize=(12, 3))

ax.axis("off")

datos_algoritmos = [
    [
        "Dijkstra",
        " → ".join(ruta_dijkstra),
        f"{tiempo_dijkstra} min"
    ],
    [
        "Floyd-Warshall",
        " → ".join(ruta_floyd),
        f"{tiempo_floyd} min"
    ]
]

t = ax.table(
    cellText=datos_algoritmos,
    colLabels=["Algoritmo", "Ruta encontrada", "Tiempo"],
    colWidths=[0.25, 0.55, 0.20],
    cellLoc="center",
    loc="center"
)

t.auto_set_font_size(False)
t.set_fontsize(12)
t.scale(1, 2.3)

for (fila, columna), celda in t.get_celld().items():

    celda.set_edgecolor("#CBD5E1")

    if fila == 0:
        celda.set_facecolor("#1E3A5F")
        celda.set_text_props(color="white", weight="bold")
    else:
        celda.set_facecolor("#DCFCE7")

plt.title(
    "Resultados de los algoritmos de camino mínimo",
    fontsize=16,
    fontweight="bold"
)

plt.savefig(
    "Evidencia_02_Algoritmos.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()