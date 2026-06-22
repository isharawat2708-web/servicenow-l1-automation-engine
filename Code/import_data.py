import os
import random
import pandas as pd
from datetime import datetime, timedelta
from faker import Faker

# Initialize Faker and set seeds for reproducibility
fake = Faker()
Faker.seed(42)
random.seed(42)

# ServiceNow-specific category, subcategory, and assignment group mappings
SN_MAPPINGS = {
    "software": {
        "subcategories": ["sap_fiori", "outlook", "teams"],
        "assignment_groups": ["ERP Application Support", "Collaboration Tools Team"],
        "templates": [
            "Getting a HTTP 504 gateway timeout error when launching SAP Fiori app.",
            "Fiori launchpad is frozen. Cannot submit my timesheet for approval.",
            "Outlook keeps crashing every time I try to open an email with attachments.",
            "Microsoft Teams microphone input is completely distorted and choppy during client calls.",
            "Cannot send outgoing emails. They are stuck in my Outlook outbox."
        ],
        "priority_weights": [0.05, 0.15, 0.60, 0.20] # P1, P2, P3, P4
    },
    "network": {
        "subcategories": ["vpn", "wifi", "internal_servers"],
        "assignment_groups": ["Network Operations Center (NOC)", "Global Security Infrastructure"],
        "templates": [
            "GlobalProtect VPN disconnects every 10 minutes while working from home.",
            "Cannot connect to the corporate network via VPN. Stuck on 'Connecting' status.",
            "Internet speed is completely throttled when connected to the Noida office network.",
            "Wi-Fi in the 4th-floor main conference room keeps dropping client connections.",
            "Unable to access internal staging environments, getting a network timeout error."
        ],
        "priority_weights": [0.15, 0.45, 0.30, 0.10]
    },
    "inquiry": {
        "subcategories": ["active_directory", "mfa", "access_request"],
        "assignment_groups": ["Identity & Access Management (IAM)", "IT Service Desk Tier 1"],
        "templates": [
            "My Active Directory account is locked out after entering the wrong password.",
            "Need to reset my windows domain password, forgot it over the long weekend.",
            "MFA prompt is not sending notifications to my Microsoft Authenticator app.",
            "New contractor needs access mapped for the shared department drive.",
            "Received 'Access Denied' when trying to log into the corporate HR cloud portal."
        ],
        "priority_weights": [0.01, 0.09, 0.70, 0.20]
    }
}

# Real ServiceNow Choice List constants
CATEGORIES = list(SN_MAPPINGS.keys())
CATEGORY_WEIGHTS = [0.35, 0.25, 0.40] # Distribution profile
STATES = ["1", "2", "3", "6", "7"] # 1: New, 2: In Progress, 3: On Hold, 6: Resolved, 7: Closed
CONTACT_TYPES = ["self-service", "email", "phone", "walk-in"]
CONTACT_WEIGHTS = [0.55, 0.30, 0.12, 0.03]

def generate_description(template_text):
    """Adds enterprise noise (signatures/greetings) to form the full description field."""
    greetings = ["Hi Support,", "Team,", "Hello,", "URGENT:", ""]
    sign_offs = [
        f"\n\nThanks,\n{fake.name()}\nEmp ID: {random.randint(10000, 99999)}", 
        f"\n\nRegards,\nSent from my corporate device", 
        ""
    ]
    return f"{random.choice(greetings)} {template_text}{random.choice(sign_offs)}".strip()

def generate_servicenow_dataset(num_records=5000):
    print(f"Generating {num_records} ServiceNow incident records...")
    
    data = []
    start_date = datetime.now() - timedelta(days=90)
    
    # Pre-generate a list of dummy engineers for assignment mapping
    engineers = [fake.name() for _ in range(30)]
    
    for i in range(num_records):
        # ServiceNow Standard ID Format: INCXXXXXXX
        number = f"INC{1000000 + i}"
        
        # Determine category and trace back corresponding dependencies
        category = random.choices(CATEGORIES, weights=CATEGORY_WEIGHTS, k=1)[0]
        mapping = SN_MAPPINGS[category]
        
        subcategory = random.choice(mapping["subcategories"])
        assignment_group = random.choice(mapping["assignment_groups"])
        short_description = random.choice(mapping["templates"])
        description = generate_description(short_description)
        
        # Priorities map to ServiceNow standards (1 - Critical down to 4 - Low)
        priority = random.choices(["1", "2", "3", "4"], weights=mapping["priority_weights"], k=1)[0]
        
        # Timestamps
        sys_created_on = start_date + timedelta(
            seconds=random.randint(0, int((datetime.now() - start_date).total_seconds()))
        )
        # Updates happen anytime between 30 mins to 5 days after creation
        sys_updated_on = sys_created_on + timedelta(minutes=random.randint(30, 7200))
        
        # State logic: older tickets should be closed/resolved, new ones open
        if sys_created_on > (datetime.now() - timedelta(days=3)):
            state = random.choice(["1", "2", "3"]) # Open states
            assigned_to = random.choice(engineers) if state != "1" else ""
        else:
            state = random.choices(["6", "7"], weights=[0.2, 0.8], k=1)[0] # Resolved/Closed
            assigned_to = random.choice(engineers)

        data.append({
            "number": number,
            "sys_created_on": sys_created_on.strftime("%Y-%m-%d %H:%M:%S"),
            "sys_updated_on": sys_updated_on.strftime("%Y-%m-%d %H:%M:%S"),
            "short_description": short_description,
            "description": description,
            "category": category,
            "subcategory": subcategory,
            "priority": priority,
            "state": state,
            "contact_type": random.choices(CONTACT_TYPES, weights=CONTACT_WEIGHTS, k=1)[0],
            "assignment_group": assignment_group,
            "assigned_to": assigned_to
        })
        
    df = pd.DataFrame(data)
    return df.sort_values(by="sys_created_on").reset_index(drop=True)

if __name__ == "__main__":
    output_dir = "data"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "servicenow_incidents_raw.csv")
    
    df_snow = generate_servicenow_dataset(5000)
    df_snow.to_csv(output_path, index=False)
    
    print(f"\nSuccess! Schema exported to: {output_path}")
    print("\nVerified ServiceNow Backend Schema Fields Generated:")
    print(list(df_snow.columns))
