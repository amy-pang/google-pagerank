import networkx as nx
import numpy as np
import matplotlib.pyplot as plt

TARGET = 0

def build_base_graph():
    G = nx.DiGraph()
    edges = [
        # TODO
    ]
    G.add_edges_from(edges)
    return G

# Spam Strategies
def build_spam_link_farm(G_base, target=TARGET, n_spam=3):
    """Add n_spam dangling nodes that point to the target node."""
    G_with_spam = G_base.copy()
    n = G_with_spam.number_of_nodes()
    for i in range(n_spam):
        G_with_spam.add_edge(n + i, target)
    return G_with_spam

def build_spam_link_exchange(G_base, target=TARGET):
    """Add two new nodes that mutually link and both point to the target node."""
    G_with_spam = G_base.copy()
    n = G_with_spam.number_of_nodes()
    spam_node1, spam_node2 = n, n + 1
    G_with_spam.add_edges_from([
        (spam_node1, spam_node2), (spam_node2, spam_node1),
        (spam_node1, target), (spam_node2, target),
        (0, spam_node1), (1, spam_node2)
    ])
    return G_with_spam