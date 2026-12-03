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

def power_iteration(G, alpha, tol, max_iter):
    n = G.number_of_nodes()
    M = nx.google_matrix(G, alpha=alpha)
    x = np.ones(n) / n
    residuals = []
    for k in range(max_iter):
        x_new = M.T @ x
        x_new /= x_new.sum()
        res = np.linalg.norm(x_new - x, 1)
        residuals.append(res)
        x = x_new
        if res < tol:
            break
    return x, residuals, k + 1

def compute_lambda2(G, alpha):
    M = nx.google_matrix(G, alpha=alpha)
    evals = np.linalg.eigvals(M)
    mags = np.abs(evals)
    return float(np.sort(mags)[::-1][1])

def run_convergence_experiment(graphs_dict, alpha, tol):
    results = []
    for label, G in graphs_dict.items():
        x, residuals, n_iters = power_iteration(G, alpha=alpha, tol=tol)
        lam2 = compute_lambda2(G, alpha=alpha)
        results.append({
            'label': label,
            'residuals': residuals,
            'n_iters': n_iters,
            'lambda2': lam2
        })
    return results
          
def main():
    ALPHAS = np.linspace(0.01, 0.99, 50)

    G_base = build_base_graph()
    