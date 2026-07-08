import psycopg2

def init_sql():
    try:
        # Connect to the running Docker container
        conn = psycopg2.connect(
            host="localhost",
            database="collateral_management",
            user="admin",
            password="develop_password123",
            port="5432"
        )
        cursor = conn.cursor()

        # 1. Create Derivatives Trades Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS trades (
                trade_id VARCHAR(50) PRIMARY KEY,
                counterparty VARCHAR(100) NOT NULL,
                notional_amount NUMERIC(15, 2) NOT NULL,
                currency VARCHAR(10) NOT NULL,
                maturity_date DATE NOT NULL
            );
        """)

        # 2. Create Valuations (Mark-to-Market) Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS valuations (
                valuation_id SERIAL PRIMARY KEY,
                trade_id VARCHAR(50) REFERENCES trades(trade_id),
                valuation_date DATE NOT NULL,
                bank_valuation NUMERIC(15, 2) NOT NULL,
                counterparty_valuation NUMERIC(15, 2) NOT NULL
            );
        """)

        conn.commit()
        print("✅ PostgreSQL tables created successfully!")
        
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"❌ Error initializing PostgreSQL: {e}")

if __name__ == "__main__":
    init_sql()