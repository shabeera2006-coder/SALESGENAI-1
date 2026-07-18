# SalesGenAI/database.py
import sqlite3
import random
from datetime import datetime, timedelta

def init_db():
    conn = sqlite3.connect('sales.db')
    cursor = conn.cursor()

    # Create Tables
    cursor.executescript('''
        DROP TABLE IF EXISTS activities;
        DROP TABLE IF EXISTS company_analysis;
        DROP TABLE IF EXISTS leads;
        DROP TABLE IF EXISTS contacts;
        DROP TABLE IF EXISTS companies;
        DROP TABLE IF EXISTS users;

        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            name TEXT NOT NULL
        );

        CREATE TABLE companies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            industry TEXT,
            website TEXT,
            revenue TEXT,
            employees TEXT,
            location TEXT,
            status TEXT
        );

        CREATE TABLE contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id INTEGER,
            name TEXT NOT NULL,
            title TEXT,
            email TEXT,
            phone TEXT,
            FOREIGN KEY (company_id) REFERENCES companies(id)
        );

        CREATE TABLE leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id INTEGER,
            title TEXT NOT NULL,
            value INTEGER,
            stage TEXT,
            score INTEGER,
            created_at DATE,
            FOREIGN KEY (company_id) REFERENCES companies(id)
        );

        CREATE TABLE activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lead_id INTEGER,
            type TEXT,
            description TEXT,
            date DATE,
            FOREIGN KEY (lead_id) REFERENCES leads(id)
        );

        CREATE TABLE company_analysis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id INTEGER,
            executive_summary TEXT,
            ai_recommendation TEXT,
            lead_conversion_before TEXT,
            lead_conversion_after TEXT,
            response_time_before TEXT,
            response_time_after TEXT,
            sales_productivity_before TEXT,
            sales_productivity_after TEXT,
            pipeline_visibility_before TEXT,
            pipeline_visibility_after TEXT,
            customer_satisfaction_before TEXT,
            customer_satisfaction_after TEXT,
            forecast_accuracy_before TEXT,
            forecast_accuracy_after TEXT,
            revenue_growth TEXT,
            FOREIGN KEY (company_id) REFERENCES companies(id)
        );
    ''')

    # Seed User
    cursor.execute("INSERT INTO users (username, password, name) VALUES ('admin', 'password', 'System Admin')")

    # Seed Data Prep
    ai_companies = [
        "OpenAI", "Anthropic", "Google DeepMind", "Microsoft AI", "Meta AI", 
        "NVIDIA AI", "Mistral AI", "Cohere", "Perplexity AI", "Hugging Face", 
        "Stability AI", "xAI", "Runway", "ElevenLabs", "Scale AI", 
        "Databricks", "Snowflake", "C3 AI", "UiPath", "DataRobot"
    ]
    
    first_names = ["John", "Sarah", "Michael", "Emma", "David", "Olivia", "James", "Sophia", "Robert", "Isabella"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez"]
    titles = ["CTO", "VP of Engineering", "Director of AI", "Head of Data", "Lead Researcher", "CEO", "Product Manager"]
    stages = ["Discovery", "Qualification", "Proposal", "Negotiation", "Closed Won", "Closed Lost"]
    act_types = ["Email", "Call", "Meeting", "Demo", "Follow-up"]

    base_date = datetime.now()

    for idx, company in enumerate(ai_companies, 1):
        # Insert Company
        cursor.execute('''
            INSERT INTO companies (name, industry, website, revenue, employees, location, status) 
            VALUES (?, 'Artificial Intelligence', ?, ?, ?, 'San Francisco, CA', 'Active')
        ''', (company, f"www.{company.lower().replace(' ', '')}.com", f"${random.randint(10, 500)}M", f"{random.randint(50, 5000)}"))
        
        company_id = cursor.lastrowid

        # Insert 3 Contacts
        for _ in range(3):
            name = f"{random.choice(first_names)} {random.choice(last_names)}"
            cursor.execute('''
                INSERT INTO contacts (company_id, name, title, email, phone) 
                VALUES (?, ?, ?, ?, ?)
            ''', (company_id, name, random.choice(titles), f"{name.lower().replace(' ', '.')}@{company.lower().replace(' ', '')}.com", f"+1-555-{random.randint(100,999)}-{random.randint(1000,9999)}"))

        # Insert 2-4 Leads
        num_leads = random.randint(2, 4)
        for _ in range(num_leads):
            cursor.execute('''
                INSERT INTO leads (company_id, title, value, stage, score, created_at) 
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (company_id, f"Enterprise License - {company}", random.randint(50000, 500000), random.choice(stages), random.randint(40, 99), (base_date - timedelta(days=random.randint(1, 90))).strftime('%Y-%m-%d')))
            
            lead_id = cursor.lastrowid

            # Insert 5 Activities per lead (to ensure enough activities, we distribute them)
            for _ in range(5):
                cursor.execute('''
                    INSERT INTO activities (lead_id, type, description, date) 
                    VALUES (?, ?, ?, ?)
                ''', (lead_id, random.choice(act_types), f"Discussed platform integration and AI capabilities.", (base_date - timedelta(days=random.randint(1, 30))).strftime('%Y-%m-%d')))

        # Insert Company Analysis
        cursor.execute('''
            INSERT INTO company_analysis (
                company_id, executive_summary, ai_recommendation, 
                lead_conversion_before, lead_conversion_after, 
                response_time_before, response_time_after, 
                sales_productivity_before, sales_productivity_after, 
                pipeline_visibility_before, pipeline_visibility_after, 
                customer_satisfaction_before, customer_satisfaction_after, 
                forecast_accuracy_before, forecast_accuracy_after, revenue_growth
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            company_id, 
            f"{company} represents a high-value strategic target in the AI sector. Their recent growth indicates strong demand for advanced analytics and automation tools.", 
            "Prioritize multi-threading across engineering and product teams. Push for a technical deep-dive demo within the next 14 days.",
            "12%", "28% (+16%)", 
            "24 Hours", "2 Hours", 
            "Baseline", "+45% Output", 
            "Fragmented", "Unified & Real-time", 
            "7.2/10", "9.4/10", 
            "65%", "92%", 
            "+34% YoY"
        ))

    conn.commit()
    conn.close()
    print("Database 'sales.db' created and seeded successfully with 20 AI companies.")

if __name__ == '__main__':
    init_db()