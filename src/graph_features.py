import pandas as pd
import networkx as nx
import community as community_louvain # python-louvain
import numpy as np

def extract_graph_features(interactions_path="data/interactions.csv", output_path="data/graph_features.csv"):
    print("Building interaction graph...")
    df = pd.read_csv(interactions_path)
    
    G = nx.from_pandas_edgelist(df, 'source', 'target', create_using=nx.Graph())
    
    # 1. Degree Centrality
    deg_centrality = nx.degree_centrality(G)
    
    # 2. PageRank (identify important nodes)
    pr = nx.pagerank(G, alpha=0.85)
    
    # 3. Community Detection (Louvain)
    print("Running community detection...")
    partition = community_louvain.best_partition(G)
    
    # Analyze communities: we compute the size and edge-density (approximate density via counting) of each community
    community_size = {}
    for node, comm in partition.items():
        community_size[comm] = community_size.get(comm, 0) + 1
        
    features = []
    for node in G.nodes():
        comm = partition[node]
        features.append({
            'user_id': node,
            'degree_centrality': deg_centrality[node],
            'pagerank': pr[node],
            'community_id': comm,
            'community_size': community_size[comm]
        })
        
    df_graph = pd.DataFrame(features)
    df_graph.to_csv(output_path, index=False)
    print("Graph features extracted.")
    return df_graph

if __name__ == "__main__":
    extract_graph_features()
