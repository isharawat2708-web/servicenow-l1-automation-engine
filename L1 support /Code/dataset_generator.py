import os
import random
import pandas as pd
from datetime import datetime, timedelta
from faker import Faker

# Initialize Faker and set a seed for reproducibility
fake = Faker()
Faker.seed(42)
random.seed(42)

# Define real-world enterprise IT categories and specific vocabulary
IT_TEMPLATES = {
    "SAP Fiori / ERP": {
        "phrases": [
            "Getting a HTTP 504 gateway timeout error when launching SAP Fiori.",
            "Fiori app is frozen on the launchpad screen. Can't submit my timesheet.",
            "SAP connection dropped mid-transaction. Getting error code 403.",
            "Unable to pull the Q2 inventory report from the ERP module, permissions issue?",
            "Fiori tile for vendor onboarding is missing from my dashboard today."
        ],
        "priority_weights": [0.05, 0.20, 0.60, 0.15] # P1, P2, P3, P4
    },
    "VPN & Network Connectivity": {
        "phrases": [
            "GlobalProtect VPN disconnects every 10 minutes while working from home.",
            "Cannot connect to the corporate network via VPN. Stuck on 'Connecting' status.",
            "Internet speed is completely throttled when connected to the office network.",
            "Wi-Fi in the 4th-floor conference room keeps dropping client connections.",
            "Unable to access internal staging servers, getting network timeout error."
        ],
        "priority_weights": [0.10, 0.40, 0.40, 0.10]
    },
    "Identity & Access Management": {
        "phrases": [
            "My Active Directory account is locked out after entering the wrong password.",
            "Need to reset my windows domain password, forgot it over the weekend.",
            "MFA prompt is not sending notifications to my Microsoft Authenticator app.",
            "New contractor needs access mapped for the shared department drive.",
            "Received 'Access Denied' when trying to log into the corporate HR portal."
        ],
        "priority_weights": [0.01, 0.10, 0.70, 0.19]
    },
    "Collaboration Tools (Outlook/Teams)": {
        "phrases": [
            "Outlook keeps crashing every time I try to open an email with attachments.",
            "Microsoft Teams microphone input is completely distorted and choppy during calls.",
            "Cannot send outgoing emails. They are stuck in my Outlook outbox.",
            "Need a distribution list created for the new project delivery team.",
            "Shared calendar invites are not syncing across my mobile and laptop."
        ],
        "priority_weights": [0.01, 0.05, 0.64, 0.30]
    }
}

PRIORITIES = ["P1", "P2", "P3", "P4"]
# Distribute total volume realistically across categories
CATEGORY_PROBABILITY = [0.25, 0.20, 0.40, 0.15] 

def generate_ticket_text(category):
    """Generates realistic text by combining templates with Faker filler noise."""
    base_phrase = random.choice(IT_TEMPLATES[category]["phrases"])
    
    # Add optional signature blocks or greeting noise to simulate real user emails
    greetings = ["Hi Team,", "Hello support,", "Urgent:", "Hi,", ""]
    sign_offs = [f"\n\nThanks,\n{fake.name()}", f"\n\nRegards,\nEmp ID: {random.randint(10000, 99999)}", ""]
    
    return f"{random.choice(greetings)} {base_phrase}{random.choice(sign_offs)}"

def generate_it_dataset(num_records=5000):
    """Generates a structured dataframe representing an enterprise IT ticket backlog."""
    print(f"Generating {num_records} realistic enterprise IT tickets...")
    
    data = []
    start_date = datetime.now() - timedelta(days=90)
    
    categories = list(IT_TEMPLATES.keys())
    
    for i in range(num_records):
        ticket_id = f"INC-{100000 + i}"
        
        # Pick a category based on predefined weights
        category = random.choices(categories, weights=CATEGORY_PROBABILITY, k=1)[0]
        
        # Pick a priority based on the specific category's weight profile
        priority = random.choices(PRIORITIES, weights=IT_TEMPLATES[category]["priority_weights"], k=1)[0]
        
        raw_text = generate_ticket_text(category)
        
        # Stagger ticket timestamps over the last 90 days
        created_at = start_date + timedelta(
            seconds=random.randint(0, int((datetime.now() - start_date).total_seconds()))
        )
        
        data.append({
            "ticket_id": ticket_id,
            "created_at": created_at.strftime("%Y-%m-%d %H:%M:%S"),
            "raw_text": raw_text,
            "priority": priority,
            "actual_category": category
        })
        
    df = pd.DataFrame(data)
    # Sort chronologically to mimic a real log streaming in
    df = df.sort_values(by="created_at").reset_index(drop=True)
    return df

if __name__ == "__main__":
    output_dir = "data"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "it_tickets_raw.csv")
    
    df_tickets = generate_it_dataset(5000)
    df_tickets.to_csv(output_path, index=False)
    
    print(f"Success! Dataset saved to: {output_path}")
    print("\nDataset Sample:")
    print(df_tickets.head(3))