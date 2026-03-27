import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score, precision_recall_fscore_support
import pickle
import os

def train_fusion_model(users_path="data/users.csv", nlp_path="data/nlp_features.csv", 
                       graph_path="data/graph_features.csv", output_dir="models"):
    print("Training Fusion ML Model...")
    os.makedirs(output_dir, exist_ok=True)
    
    # Load all data
    df_users = pd.read_csv(users_path) # Contains ground truth "is_bot"
    df_nlp = pd.read_csv(nlp_path)
    df_graph = pd.read_csv(graph_path)
    
    # Merge
    merged = df_users.merge(df_nlp, on='user_id', how='left').merge(df_graph, on='user_id', how='left')
    
    # Fill NAs for isolated nodes
    merged.fillna(0, inplace=True)
    
    # Define features
    features = [
        'text_len', 'upper_ratio', 'has_hashtag', 'negativity_score', 'num_posts', # NLP
        'degree_centrality', 'pagerank', 'community_size' # Graph
    ]
    
    X = merged[features]
    y = merged['is_bot']
    
    # Train test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Model
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)
    
    # Evaluate
    preds = clf.predict(X_test)
    probs = clf.predict_proba(X_test)[:, 1]
    
    print("Classification Report:")
    print(classification_report(y_test, preds))
    
    # Add predictions back to the whole dataset to be consumed by the UI
    merged['coord_prob'] = clf.predict_proba(merged[features])[:, 1]
    merged['is_flagged'] = merged['coord_prob'] > 0.5
    
    merged.to_csv("data/final_results.csv", index=False)
    
    # Save model
    with open(os.path.join(output_dir, "rf_model.pkl"), "wb") as f:
        pickle.dump(clf, f)
        
    print("Model trained and saved.")
    
    precision, recall, f1, _ = precision_recall_fscore_support(y_test, preds, average='binary')
    return {
        "accuracy": accuracy_score(y_test, preds),
        "precision": precision,
        "recall": recall,
        "f1": f1
    }

if __name__ == "__main__":
    train_fusion_model()
