import networkx as nx
import numpy as np
import matplotlib.pyplot as plt
from spam_strategies import (                                                                             
      build_spam_link_farm,                   
      build_spam_link_exchange,                                                                             
      build_spam_spider_trap,                           
      build_spam_honeypot,                                                                                  
      build_spam_highrank_link,                                                                             
      build_spam_expired_domain,
      TARGET                                                                            
  )
import os
import csv

def build_base_graph():
    G = nx.DiGraph()
    edges = [
        (0, 1), (0, 2), (0, 5),   # hub
        (1, 0), (1, 2),            # authority, loops back
        (2, 3), (2, 4),            # feeds target and low-rank
        (3, 0),                    # target loops to hub
        (4, 0),                    # low-rank loops to hub
        (5, 0),                    # peripheral loops to hub
    ]
    G.add_edges_from(edges)
    return G

def power_iteration(G, alpha, tol=1e-10, max_iter=500):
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

def run_convergence_experiment(graphs_dict, alpha=0.85, tol=1e-10):
    results = []
    for label, G in graphs_dict.items():
        x, residuals, n_iters = power_iteration(G, alpha=alpha, tol=tol)
        lam2 = compute_lambda2(G, alpha=alpha)
        results.append({
            'label':     label,
            'residuals': residuals,
            'n_iters':   n_iters,
            'lambda2':   lam2,
        })
    return results

def run_alpha_test(graphs_dict, alphas, tol=1e-10, max_iter=500):                                                                                
      """                                                                                                                                           
      For each graph and each alpha, run power_iteration and compute lambda2.                                                                       
      Returns dict: {label: {alphas, n_iters, lambda2}}                                                                                             
      """
      results = {}
      for label, G in graphs_dict.items():
          iters_list, lam2_list = [], []
          for alpha in alphas:
              _, _, n_iters = power_iteration(G, alpha=alpha, tol=tol, max_iter=max_iter)
              lam2 = compute_lambda2(G, alpha=alpha)
              iters_list.append(n_iters)
              lam2_list.append(lam2)
          results[label] = {
              'alphas':  np.array(alphas),
              'n_iters': np.array(iters_list),
              'lambda2': np.array(lam2_list),
          }
      return results

def print_summary(conv_results):
    print(f"\n{'Graph':<20} | {'lambda_2':>9} | {'iterations':>10} | {'final_res':>12}")
    print(f"{'-'*20}-+-{'-'*9}-+-{'-'*10}-+-{'-'*12}")
    for r in conv_results:
        print(f"{r['label']:<20} | {r['lambda2']:9.6f} | {r['n_iters']:10d} | "
            f"{r['residuals'][-1]:12.3e}")

def plot_spam_boost(graphs_dict, outdir, target=TARGET, alpha=0.85):
    """Motivation figure: rank boost of target at alpha=0.85."""
    base_label = list(graphs_dict.keys())[0]
    pr_base = nx.pagerank(graphs_dict[base_label], alpha=alpha)
    labels, boosts = [], []
    for label, G in graphs_dict.items():
        if label == base_label:
            continue
        pr = nx.pagerank(G, alpha=alpha)
        labels.append(label)
        boosts.append(pr[target] - pr_base[target])

    fig, ax = plt.subplots(figsize=(8, 4))
    colors = ['tab:green' if b > 0 else 'tab:red' for b in boosts]
    ax.bar(labels, boosts, color=colors)
    ax.axhline(0, color='black', lw=0.8)
    ax.set_ylabel('Rank boost  (PR_spam − PR_base)')
    ax.set_title(f'Spam Effectiveness at α={alpha}  [motivation]')
    ax.tick_params(axis='x', rotation=15)
    plt.tight_layout()
    fig.savefig(os.path.join(outdir, f"fig1_spam_boost_alpha{str(alpha).replace('.','')}.png"),
                  dpi=150, bbox_inches='tight')
    
def plot_convergence_curves(conv_results, outdir, alpha=0.85):
    """
    Semi-log residual vs iteration.
    Dashed line = theoretical slope: res[0] * |λ₂|^k
    """
    fig, ax = plt.subplots(figsize=(9, 5))
    colors = plt.cm.tab10(np.linspace(0, 1, len(conv_results)))
    for r, color in zip(conv_results, colors):
        iters = np.arange(1, len(r['residuals']) + 1)
        ax.semilogy(iters, r['residuals'], color=color, lw=1.8,
                    label=f"{r['label']}  (λ₂={r['lambda2']:.4f})")
        # Theoretical convergence bound
        slope = r['residuals'][0] * r['lambda2'] ** iters
        ax.semilogy(iters, slope, color=color, lw=1, ls='--', alpha=0.5)
    ax.set_xlabel('Iteration $k$')
    ax.set_ylabel(r'$\|x_k - x_{k-1}\|_1$')
    ax.set_title('Power Method Convergence per Spam Graph\n'
                '(solid = actual, dashed = theoretical bound $r_0 \\cdot |\\lambda_2|^k$)')
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    fig.savefig(os.path.join(outdir, f"fig2_convergence_residuals_alpha{str(alpha).replace('.','')}.png"),
                  dpi=150, bbox_inches='tight')

def plot_iterations_bar(conv_results, outdir, alpha=0.85):
    """Dual-axis: bars = iterations to convergence, red line = |λ₂|."""
    labels   = [r['label']   for r in conv_results]
    iters    = [r['n_iters'] for r in conv_results]
    lam2s    = [r['lambda2'] for r in conv_results]
    x = np.arange(len(labels))

    fig, ax1 = plt.subplots(figsize=(8, 4))
    ax1.bar(x, iters, color='steelblue', alpha=0.8, label='Iterations')
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, rotation=15, ha='right')
    ax1.set_ylabel('Iterations to convergence')

    ax2 = ax1.twinx()
    ax2.plot(x, lam2s, 'ro-', lw=2, label=r'$|\lambda_2|$')
    ax2.set_ylabel(r'$|\lambda_2(G_\alpha)|$', color='red')
    ax2.tick_params(axis='y', labelcolor='red')

    ax1.set_title(r'Iterations to Convergence and $|\lambda_2|$ per Spam Type  (α=0.85)')
    lines1, labs1 = ax1.get_legend_handles_labels()
    lines2, labs2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labs1 + labs2, loc='upper left')
    plt.tight_layout()
    fig.savefig(os.path.join(outdir, f"fig3_iterations_vs_lambda2_alpha{str(alpha).replace('.','')}.png"),
                  dpi=150, bbox_inches='tight')

def plot_iterations_vs_alpha(sweep_results, outdir):
    fig, ax = plt.subplots(figsize=(9, 5))
    for label, r in sweep_results.items():
        ax.plot(r['alphas'], r['n_iters'], lw=1.8, label=label)
    ax.set_xlabel(r'Damping factor $\alpha$')
    ax.set_ylabel('Iterations to convergence')
    ax.set_title('Power Method: Iterations to Convergence vs α per Spam Type')
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    fig.savefig(os.path.join(outdir, 'fig2_iterations_vs_alpha.png'), dpi=150, bbox_inches='tight')

def plot_lambda2_vs_alpha(sweep_results, outdir):
      fig, ax = plt.subplots(figsize=(9, 5))
      for label, r in sweep_results.items():
          ax.plot(r['alphas'], r['lambda2'], lw=1.8, label=label)
      ax.set_xlabel(r'$\alpha$')
      ax.set_ylabel(r'$|\lambda_2(G_\alpha)|$')
      ax.set_title(r'Second Eigenvalue $|\lambda_2|$ vs $\alpha$ per Spam Type')
      ax.legend(fontsize=8)
      ax.grid(True, alpha=0.3)
      plt.tight_layout()
      fig.savefig(os.path.join(outdir, 'fig3_lambda2_vs_alpha.png'), dpi=150, bbox_inches='tight')

def save_summary_csv(conv_results, outdir, alpha):                                                                                                
    path = os.path.join(outdir, f"convergence_summary_alpha{str(alpha).replace('.','')}.csv")                                                     
    with open(path, 'w', newline='') as f:                                                                                                        
        writer = csv.writer(f)                                                                                                                    
        writer.writerow(['graph', 'lambda_2', 'iterations', 'final_residual'])
        for r in conv_results:
            writer.writerow([r['label'], r['lambda2'], r['n_iters'], r['residuals'][-1]])
    print(f"Saved: {path}")

def save_residuals_csv(conv_results, outdir, alpha):
    path = os.path.join(outdir, f"residuals_per_iteration_alpha{str(alpha).replace('.','')}.csv")
    with open(path, 'w', newline='') as f:
        writer = csv.writer(f)
        max_iters = max(len(r['residuals']) for r in conv_results)
        writer.writerow(['iteration'] + [r['label'] for r in conv_results])
        for k in range(max_iters):
            row = [k + 1]
            for r in conv_results:
                row.append(r['residuals'][k] if k < len(r['residuals']) else '')
            writer.writerow(row)
    print(f"Saved: {path}")
    
def main():
    ALPHAS = np.linspace(0.01, 0.99, 60)
    OUTDIR = 'results'
    os.makedirs(OUTDIR, exist_ok=True)
    
    G_base = build_base_graph()

    print(f"Nodes: {G_base.number_of_nodes()}, Edges: {G_base.number_of_edges()}")
    print(f"Strongly connected: {nx.is_strongly_connected(G_base)}")

    graphs = {
        'Base':           G_base,
        'Link Farm':      build_spam_link_farm(G_base),
        'Link Exchange':  build_spam_link_exchange(G_base),
        'Spider Trap':    build_spam_spider_trap(G_base),
        'Honeypot':       build_spam_honeypot(G_base),
        'Blog Link':      build_spam_highrank_link(G_base),
        'Expired Domain': build_spam_expired_domain(G_base),
    }

    alpha_results = run_alpha_test(graphs, ALPHAS, tol=1e-10)

    snapshot_a_085 = run_convergence_experiment(graphs, alpha=0.85, tol=1e-10)
    print_summary(snapshot_a_085)
    save_summary_csv(snapshot_a_085, OUTDIR, alpha=0.85)
    save_residuals_csv(snapshot_a_085, OUTDIR, alpha=0.85)
    
    plot_spam_boost(graphs, OUTDIR, target=TARGET, alpha=0.85)
    plot_iterations_vs_alpha(alpha_results, OUTDIR)
    plot_lambda2_vs_alpha(alpha_results, OUTDIR)
    plot_iterations_bar(snapshot_a_085, OUTDIR)
    plot_convergence_curves(snapshot_a_085, OUTDIR, alpha=0.85)
    plt.show()

if __name__ == '__main__':
    main()
    