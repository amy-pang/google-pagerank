import networkx as nx
import numpy as np
import matplotlib.pyplot as plt

TARGET = 3

def build_spam_link_farm(G_base, n_spam=3, target=TARGET):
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

def build_spam_spider_trap(G_base, trap_size=3, entry_node=1, target=TARGET):
    """Create directed cycle of trape_size nodes, which entry_node links to."""
    G_with_spam = G_base.copy()
    n = G_with_spam.number_of_nodes()
    G_with_spam.remove_edges_from(list(G_with_spam.out_edges(target)))
    trap = [target] + [n + i for i in range(trap_size - 1)]
    for i in range(trap_size):
        G_with_spam.add_edge(trap[i], trap[(i + 1) % trap_size])
    G_with_spam.add_edge(entry_node, trap[1])
    return G_with_spam

def build_spam_honeypot(G_base, target=TARGET):
    """Build a highly-ranked page and redirect towards a spam node."""
    G_with_spam = G_base.copy()
    n = G_with_spam.number_of_nodes()
    honeypot = n
    for credible_node in [0, 1, 2]:
        G_with_spam.add_edge(credible_node, honeypot)
    G_with_spam.add_edge(honeypot, target)
    return G_with_spam

# blog, wiki, or directory posting
def build_spam_highrank_link(G_base, source=0, target=TARGET):
    """Direct a highly-ranked page towards a spam node."""
    G_with_spam = G_base.copy()
    G_with_spam.add_edge(source, target)
    return G_with_spam

def build_spam_expired_domain(G_base, domain_node=2, target=TARGET):
    """Take over an existing node's in-links."""
    G_with_spam = G_base.copy()
    domain_out_edges = list(G_with_spam.out_edges(domain_node))
    G_with_spam.remove_edges_from(domain_out_edges)
    G_with_spam.add_edge(domain_node, target)
    return G_with_spam
