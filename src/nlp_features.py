import pandas as pd
import numpy as np
from transformers import pipeline
import os
import gc

def extract_nlp_features(posts_path="data/posts.csv", output_path="data/nlp_features.csv"):
    print("Extracting NLP features...")
    df = pd.read_csv(posts_path)
    
    # Simple length and upper case features
    df['text_len'] = df['text'].apply(lambda x: len(str(x)))
    df['upper_ratio'] = df['text'].apply(lambda x: sum(1 for c in str(x) if c.isupper()) / (len(str(x)) + 1e-5))
    df['has_hashtag'] = df['text'].apply(lambda x: 1 if '#' in str(x) else 0)
    
    print("Running text sentiment and analysis...")
    
    # Simple list of negative/toxic/fraud-related words to simulate "negative/toxic/misinfo"
    negative_words = ['rigged', 'fraud', 'steal', 'broken', 'hidden', 'fake', 'lying', 'illegal', 'conspiracy']
    
    def calculate_negativity(text):
        text = str(text).lower()
        words = text.split()
        score = sum(1 for w in words if any(nw in w for nw in negative_words))
        return score / (len(words) + 1e-5)
        
    df['negativity_score'] = df['text'].apply(calculate_negativity)

    
    # Aggregate to user level
    user_nlp_df = df.groupby('user_id').agg({
        'text_len': 'mean',
        'upper_ratio': 'mean',
        'has_hashtag': 'mean',
        'negativity_score': 'mean',
        'post_id': 'count'
    }).reset_index()
    
    user_nlp_df.rename(columns={'post_id': 'num_posts'}, inplace=True)
    user_nlp_df.to_csv(output_path, index=False)
    print("NLP features extracted.")
    return user_nlp_df

if __name__ == "__main__":
    extract_nlp_features()
