import pandas as pd
import random

def generate_mock_data(rows=10):
    data = []
    
    # Common test card patterns (Visa, MC, Amex)
    card_templates = [
        "4111-2222-3333-4444", "5500 1234 5678 9010", 
        "378282246310005", "4222-5555-6666-7777",
        "5105 1051 0510 5105"
    ]
    
    names = ["Alice Smith", "Bob Jones", "Charlie Brown", "Diana Prince", "Edward Norton"]
    domains = ["example.com", "testmail.org", "webmail.net"]

    for i in range(1, rows + 1):
        order_id = f"ORD-{1000 + i}"
        customer_name = random.choice(names)
        
        # Create email based on name
        email = f"{customer_name.replace(' ', '.').lower()}{i}@{random.choice(domains)}"
        
        # Varied phone formats to test your cleaning logic
        phone_formats = [
            f"({random.randint(100,999)}) {random.randint(100,999)}-{random.randint(1000,9999)}",
            f"{random.randint(100,999)}-{random.randint(100,999)}-{random.randint(1000,9999)}",
            f"{random.randint(100,999)} {random.randint(100,999)} {random.randint(1000,9999)}"
        ]
        phone = random.choice(phone_formats)
        
        card_number = random.choice(card_templates)
        billing_zip = str(random.randint(10000, 99999))
        amount = round(random.uniform(10.0, 500.0), 2)

        data.append([order_id, customer_name, email, phone, card_number, billing_zip, amount])

    columns = ['order_id', 'customer_name', 'email', 'phone', 'card_number', 'billing_zip', 'amount']
    df = pd.DataFrame(data, columns=columns)
    
    # Save to CSV
    df.to_csv('Data/orders.csv', index=False)
    print("Successfully created orders.csv with synthetic data.")

if __name__ == "__main__":
    generate_mock_data(15)