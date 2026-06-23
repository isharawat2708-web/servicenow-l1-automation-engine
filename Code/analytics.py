import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans

def run_cluster_analysis():
    print("Loading preprocessed dataset...")
    df = pd.read_csv("data/servicenow_incidents_clean.csv")
    
    # Handle any empty strings that might have happened during preprocessing
    df['cleaned_text'] = df['cleaned_text'].fillna('')
    
    print("Step 1: Converting text to numerical vectors (TF-IDF)...")
    # Convert text to numbers, ignoring terms that appear too frequently or rarely
    vectorizer = TfidfVectorizer(max_df=0.95, min_df=2)
    X = vectorizer.fit_transform(df['cleaned_text'])
    
    print("Step 2: Running K-Means Clustering (Grouping into 4 categories)...")
    # We choose 4 clusters because we know our synthetic data has 4 main problem types
    num_clusters = 4
    kmeans = KMeans(n_clusters=num_clusters, random_state=42, n_init=10)
    df['cluster'] = kmeans.fit_predict(X)
    
    print("\nStep 3: Extracting top keywords per cluster to identify patterns...")
    # Get the coordinates of the cluster centers
    order_centroids = kmeans.cluster_centers_.argsort()[:, ::-1]
    terms = vectorizer.get_feature_names_out()
    
    # Display the results
    print("\n" + "="*50)
    print("AI AUDIT: AUTOMATIC INCIDENT CLUSTERING RESULTS")
    print("="*50)
    
    for i in range(num_clusters):
        print(f"\nCluster {i}:")
        
        # Get the top 5 words driving this cluster
        top_words = [terms[ind] for ind in order_centroids[i, :5]]
        print(f" -> Top Keywords: {', '.join(top_words)}")
        
        # Calculate volume metrics
        cluster_count = len(df[df['cluster'] == i])
        percentage = (cluster_count / len(df)) * 100
        print(f" -> Ticket Volume: {cluster_count} tickets ({percentage:.1f}% of total backlog)")
        
    # Save the clustered data so we can see which ticket belongs where
    df.to_csv("data/servicenow_incidents_clustered.csv", index=False)
    print("\nSuccess! Clustered dataset saved to data/servicenow_incidents_clustered.csv")

if __name__ == "__main__":
    run_cluster_analysis()