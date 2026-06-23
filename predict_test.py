import joblib

# 1. Load the trained model artifact
model_path = "models/l1_routing_model.pkl"
try:
    model = joblib.load(model_path)
    print("🤖 AI Ticket Router Loaded Successfully!\n")
except FileNotFoundError:
    print("❌ Error: Could not find the trained model file. Did you run classifier.py first?")
    exit()

# 2. Simulate incoming real-world messy user text
test_tickets = [
    "URGENT: My screen is frozen on the sap fiori launchpad and I cannot enter vendor invoices!! Please fix ASAP.",
    "Hey, I am working from home today and my globalprotect keeps dropping connection every few minutes. Can't access staging.",
    "Can someone reset my windows domain password? locked out after typing it wrong three times."
]

# 3. Predict the correct routing group
for ticket in test_tickets:
    prediction = model.predict([ticket])[0]
    print(f"Ticket text: '{ticket}'")
    print(f"👉 Recommended Route: 🎯 [{prediction}]\n" + "-"*50)