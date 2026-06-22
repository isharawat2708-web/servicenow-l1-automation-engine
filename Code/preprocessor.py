import pandas as pd
import re
import spacy

# Load the English NLP model
nlp = spacy.load("en_core_web_sm")

def clean_noise_with_regex(text):
    """Strips out standard email greetings, signatures, and employee IDs."""
    if not isinstance(text, str):
        return ""
    
    # 1. Convert to lowercase
    text = text.lower()
    
    # 2. Remove common email greetings
    text = re.sub(r'^(hi support|team|hello|urgent:)\s*,*', '', text)
    
    # 3. Remove signature blocks (Thanks, Regards and everything after)
    text = re.sub(r'(thanks|regards|sent from my).*$', '', text, flags=re.IGNORECASE|re.DOTALL)
    
    # 4. Remove standalone numbers/Employee IDs (e.g., Emp ID: 12345)
    text = re.sub(r'\bemp id:\s*\d+\b', '', text)
    text = re.sub(r'\b\d{5,}\b', '', text) 
    
    return text.strip()

def spacy_lemmatize(text):
    """Tokenizes text, removes stop words/punctuation, and reduces words to base form."""
    doc = nlp(text)
    clean_tokens = []
    
    for token in doc:
        # Avoid removing critical IT acronyms like VPN, MFA, SAP or ERP as stop words
        is_it_jargon = token.text.upper() in ["SAP", "VPN", "MFA", "ERP", "FIORI"]
        
        # Remove stop words (the, is, at) and punctuation, unless it's critical IT jargon
        if (not token.is_stop and not token.is_punct) or is_it_jargon:
            # Use lemma_ (e.g., 'crashing' or 'crashed' becomes 'crash')
            clean_tokens.append(token.lemma_)
            
    return " ".join(clean_tokens)

def run_preprocessing_pipeline():
    print("Loading raw ServiceNow dataset...")
    df = pd.read_csv("data/servicenow_incidents_raw.csv")
    
    print("Step 1: Stripping email signatures and greetings...")
    df['text_no_noise'] = df['description'].apply(clean_noise_with_regex)
    
    print("Step 2: Tokenizing and lemmatizing text (this may take a minute)...")
    df['cleaned_text'] = df['text_no_noise'].apply(spacy_lemmatize)
    
    # Drop intermediate columns to keep things tidy
    df_final = df.drop(columns=['text_no_noise'])
    
    # Save the processed dataset
    output_path = "data/servicenow_incidents_clean.csv"
    df_final.to_csv(output_path, index=False)
    print(f"Success! Cleaned dataset saved to {output_path}")

if __name__ == "__main__":
    run_preprocessing_pipeline()