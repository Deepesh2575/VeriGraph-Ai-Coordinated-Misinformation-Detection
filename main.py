import os
from data.generate_synthetic_data import generate_synthetic_data
from src.nlp_features import extract_nlp_features
from src.graph_features import extract_graph_features
from src.model import train_fusion_model

def run_pipeline():
    print("="*50)
    print("Starting Coordinated Misinformation Detection Pipeline")
    print("="*50)
    
    # 1. Generate data
    if not os.path.exists("data/users.csv"):
        generate_synthetic_data(num_users=1000, num_posts=5000, num_interactions=10000)
        
    # 2. NLP features
    if not os.path.exists("data/nlp_features.csv"):
        extract_nlp_features()
        
    # 3. Graph features
    if not os.path.exists("data/graph_features.csv"):
        extract_graph_features()
        
    # 4. Train Model and Predict
    results = train_fusion_model()
    
    print("\nPipeline completed successfully!")
    print(f"Final Model Performance -> {results}")
    print("\nYou can now start the frontend to visualize the results!")

if __name__ == "__main__":
    run_pipeline()
