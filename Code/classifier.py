import os
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, accuracy_score
import joblib

def train_routing_model():
    print("Loading preprocessed dataset...")
    # Read the clean data generated in Week 2
    df = pd.read_csv("data/servicenow_incidents_clean.csv")
    
    # Drop rows with missing text values
    df = df.dropna(subset=['cleaned_text', 'assignment_group'])
    
    # X = Features (The text of the ticket), y = Target Label (The group to route to)
    X = df['cleaned_text']
    y = df['assignment_group']
    
    print("Step 1: Splitting data into Training (80%) and Testing (20%) sets...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    
    print("Step 2: Building Machine Learning Pipeline (TF-IDF + Logistic Regression)...")
    # A Pipeline chains vectorization and model training together into a single object
    model_pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(ngram_range=(1, 2))),
        ('classifier', LogisticRegression(max_iter=1000, C=1.0, random_state=42))
    ])
    
    print("Step 3: Training the model on historical tickets...")
    model_pipeline.fit(X_train, y_train)
    
    print("Step 4: Evaluating model performance on unseen test data...")
    y_pred = model_pipeline.predict(X_test)
    
    # Calculate performance metrics
    accuracy = accuracy_score(y_test, y_pred)
    print("\n" + "="*60)
    print(f"MODEL TRAINING COMPLETE | Overall Accuracy: {accuracy:.2%}")
    print("="*60)
    print("\nDetailed Classification Report:")
    print(classification_report(y_test, y_pred))
    
    # Step 5: Save the trained model artifact to disk
    models_dir = "models"
    os.makedirs(models_dir, exist_ok=True)
    model_path = os.path.join(models_dir, "l1_routing_model.pkl")
    
    joblib.dump(model_pipeline, model_path)
    print(f"Success! Model artifact safely serialized and saved to: {model_path}")

if __name__ == "__main__":
    train_routing_model()