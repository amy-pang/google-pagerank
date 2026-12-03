import networkx as nx
import numpy as np
import matplotlib.pyplot as plt

def build_base_graph():
    G = nx.DiGraph()
    edges = [
        # TODO
    ]
    G.add_edges_from(edges)
    return G

def main():
    ALPHAS = np.linspace(0.01, 0.99, 50)

    G_base = build_base_graph()
    