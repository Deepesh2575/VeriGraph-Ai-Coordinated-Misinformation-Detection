# VeriGraph Ai: Coordinated Misinformation Detection

A hybrid NLP and Graph-ML system that detects coordinated misinformation campaigns using text analysis and network interaction patterns. Complete with a premium 3D Glassmorphism frontend dashboard.

## Overview
This system works by ingesting user connections and post data to build an AI-driven behavioral profile and topological map.

1. **NLP Module** evaluates linguistic sentiment and flags repetitive suspicious phrases.
2. **Graph Module** processes interactions to find dense "communities" and computes spatial features like node centrality.
3. **Fusion Model** fuses the NLP baseline and Graph topology into a Random Forest Classifier to score accounts with a *Coordination Probability*.

## Tech Stack
- **Backend:** Python, FastAPI, Hugging Face Transformers (`distilbert`), NetworkX, Scikit-Learn.
- **Frontend:** React, Vite, `react-force-graph-2d`, Lucide Icons.

## Setup Instructions

### 1. Install Python Dependencies
Ensure you have Python 3.9+ installed.
```bash
pip install -r requirements.txt
```

### 2. Run the Machine Learning Pipeline
This will generate synthetic data, extract features, train the AI model, and save predictions.
```bash
python main.py
```
*Note: This will output metrics for the trained model to the terminal.*

### 3. Start the Backend API Server
Start the FastAPI backend to serve the predictions and the graph topology to the UI.
```bash
python api/server.py
```

### 4. Start the Frontend Dashboard
In a new terminal window, initialize and run the React application:
```bash
cd frontend
npm run dev
```

## Demo Guide
1. Create data and train the AI model by running `main.py` (simulating the ingestion of 1000 users and 5000 posts).
2. Start the Backend and Frontend servers.
3. Open your browser to `http://localhost:5173/`.
4. Investigate the beautiful **Glassmorphic Interactive Dashboard**.
5. Identify the Coordinated Campaign: Coordinated bot accounts are mathematically isolated and highlighted in **red**, while normal baseline users are colored **blue**.

Built for Hackathon demo speed and elegance. Includes dynamic layout and node expansion UI features.
