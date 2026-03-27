from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
import json
import os
import uvicorn
import pickle

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class LiveData(BaseModel):
    user_id: str
    text: str
    target_user: str

@app.get("/api/graph")
def get_graph_data():
    if not os.path.exists("data/final_results.csv") or not os.path.exists("data/interactions.csv"):
        return {"error": "Pipeline has not been run yet."}
        
    df_nodes = pd.read_csv("data/final_results.csv")
    df_edges = pd.read_csv("data/interactions.csv")
    
    nodes = []
    edges = []
    
    if len(df_edges) > 1000:
        df_edges = df_edges.tail(1000) # Get recent 1000 dynamically to include our injected live data
        
    active_nodes = set(df_edges['source']).union(set(df_edges['target']))
    
    for _, row in df_nodes.iterrows():
        n_id = row['user_id']
        if n_id in active_nodes:
            prob = row['coord_prob'] if 'coord_prob' in row and not pd.isna(row['coord_prob']) else 0.0
            is_bot = int(row['is_bot']) if 'is_bot' in row and not pd.isna(row['is_bot']) else (1 if prob > 0.5 else 0)
            
            nodes.append({
                "id": n_id,
                "label": n_id,
                "val": 5 if prob > 0.5 else 2,
                "color": "#ef4444" if prob > 0.5 else "#3b82f6",
                "is_bot": is_bot,
                "probability": float(prob)
            })
            
    for _, row in df_edges.iterrows():
        edges.append({
            "source": row['source'],
            "target": row['target']
        })
        
    return {"nodes": nodes, "links": edges}

@app.get("/api/stats")
def get_stats():
    if not os.path.exists("data/final_results.csv"):
        return {"error": "Data missing"}
        
    df = pd.read_csv("data/final_results.csv")
    total_users = len(df)
    flagged_users = len(df[df['coord_prob'] > 0.5])
    avg_prob = df['coord_prob'].mean()
    
    return {
        "totalNodes": total_users,
        "flaggedNodes": flagged_users,
        "averageCoordScore": float(avg_prob),
        "precisionWarning": flagged_users > (total_users * 0.05)
    }

@app.post("/api/analyze")
def analyze_live_data(data: LiveData):
    # 1. NLP Feature Extraction
    text_len = len(data.text)
    upper_ratio = sum(1 for c in data.text if c.isupper()) / (len(data.text) + 1e-5)
    has_hashtag = 1 if '#' in data.text else 0
    negative_words = ['rigged', 'fraud', 'steal', 'broken', 'hidden', 'fake', 'lying', 'illegal', 'conspiracy']
    words = data.text.lower().split()
    negativity_score = sum(1 for w in words if any(nw in w for nw in negative_words)) / (len(words) + 1e-5)
    num_posts = 1
    
    # 2. Graph Feature approximates
    degree_centrality = 0.05
    pagerank = 0.005
    community_size = 50
    
    prob = 0.0
    model_path = "models/rf_model.pkl"
    if os.path.exists(model_path):
        with open(model_path, "rb") as f:
            clf = pickle.load(f)
        features = [[text_len, upper_ratio, has_hashtag, negativity_score, num_posts, degree_centrality, pagerank, community_size]]
        prob = clf.predict_proba(features)[0][1]
    
    # 3. Append to datasets
    df_nodes = pd.read_csv("data/final_results.csv")
    new_node = pd.DataFrame([{
        "user_id": data.user_id,
        "coord_prob": prob,
        "is_bot": 1 if prob > 0.5 else 0,
        "is_flagged": True if prob > 0.5 else False
    }])
    df_nodes = pd.concat([df_nodes, new_node], ignore_index=True)
    df_nodes.to_csv("data/final_results.csv", index=False)
    
    df_edges = pd.read_csv("data/interactions.csv")
    new_edge = pd.DataFrame([{
        "source": data.user_id,
        "target": data.target_user,
        "type": "retweet"
    }])
    df_edges = pd.concat([df_edges, new_edge], ignore_index=True)
    df_edges.to_csv("data/interactions.csv", index=False)
    
    return {"message": "Success", "coord_prob": prob, "is_bot": prob > 0.5}

if __name__ == "__main__":
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
