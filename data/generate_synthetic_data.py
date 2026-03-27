import pandas as pd
import numpy as np
import random
import os
from datetime import datetime, timedelta

def generate_synthetic_data(num_users=1000, num_posts=5000, num_interactions=10000, output_dir="data"):
    print("Generating synthetic data...")
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Users
    # 10% are bots (coordinated campaign)
    num_bots = int(num_users * 0.1)
    num_normals = num_users - num_bots
    
    users = []
    for i in range(num_normals):
        users.append({"user_id": f"U_{i}", "is_bot": 0, "type": "normal"})
    for i in range(num_normals, num_users):
        users.append({"user_id": f"U_{i}", "is_bot": 1, "type": "bot"})
        
    df_users = pd.DataFrame(users)
    df_users.to_csv(os.path.join(output_dir, "users.csv"), index=False)
    
    # 2. Posts & Text
    # Bot narrative texts
    bot_narratives = [
        "The election is totally rigged in state X! Do not trust the latest ballot counts! #StopTheSteal",
        "Just saw evidence of massive voter fraud happening right now in the central district. Share this! #RiggedElection",
        "Thousands of dead people voted yesterday. The system is broken. We need to recount everything immediately! #Fraud",
        "Mainstream media is lying about the polls. The real numbers are being hidden from us! Wake up! #ElectionFraud"
    ]
    
    # Normal texts
    normal_topics = [
        "Just had a great coffee at the new shop downtown. Highly recommend!",
        "Can't wait for the weekend. Going hiking in the mountains.",
        "Did anyone catch the game last night? Crazy finish!",
        "Working on a new coding project today. Python is so fun to write.",
        "Happy birthday to my best friend! Have a wonderful day.",
        "Just finished reading an amazing sci-fi book.",
        "What's everyone having for dinner tonight?",
        "Beautiful sunset today, feeling grateful."
    ]
    
    posts = []
    base_time = datetime(2023, 10, 1, 12, 0, 0)
    
    # Bots post within a very tight 2-hour window
    bot_base_time = base_time + timedelta(days=5, hours=14) 
    
    for i in range(num_posts):
        is_bot_post = random.random() < 0.2
        if is_bot_post:
            u_id = f"U_{random.randint(num_normals, num_users-1)}"
            text = random.choice(bot_narratives)
            # High similarity, tight timeframe
            time_offset = timedelta(minutes=random.randint(0, 120))
            post_time = bot_base_time + time_offset
            is_campaign = 1
        else:
            u_id = f"U_{random.randint(0, num_normals-1)}"
            text = random.choice(normal_topics) + f" {random.randint(100, 999)}"
            time_offset = timedelta(days=random.randint(0, 10), hours=random.randint(0, 23))
            post_time = base_time + time_offset
            is_campaign = 0
            
        posts.append({
            "post_id": f"P_{i}",
            "user_id": u_id,
            "text": text,
            "timestamp": post_time.isoformat(),
            "is_campaign": is_campaign
        })
        
    df_posts = pd.DataFrame(posts)
    df_posts.to_csv(os.path.join(output_dir, "posts.csv"), index=False)
    
    # 3. Interactions (Graph Edges)
    interactions = []
    # Normal interactions: random pairs
    for _ in range(int(num_interactions * 0.7)):
        src = f"U_{random.randint(0, num_normals-1)}"
        tgt = f"U_{random.randint(0, num_users-1)}" # normal can interact with anyone
        if src != tgt:
            interactions.append({"source": src, "target": tgt, "type": "retweet"})
            
    # Coordinated interactions: bots interacting heavily with each other
    for _ in range(int(num_interactions * 0.3)):
        src = f"U_{random.randint(num_normals, num_users-1)}"
        tgt = f"U_{random.randint(num_normals, num_users-1)}"
        if src != tgt:
            interactions.append({"source": src, "target": tgt, "type": "retweet"})
            
    df_interactions = pd.DataFrame(interactions)
    df_interactions.to_csv(os.path.join(output_dir, "interactions.csv"), index=False)
    
    print("Done. Generated users.csv, posts.csv, interactions.csv in data/")

if __name__ == "__main__":
    generate_synthetic_data()
