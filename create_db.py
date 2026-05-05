import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from faker import Faker
import random
import time

fake = Faker('uk_UA')

# ====================== НАЛАШТУВАННЯ ======================
DB_NAME = "rent_office"
USER = "postgres"
PASSWORD = "postgres"
HOST = "localhost"
PORT = "5432"

def wait_for_db():
    """Чекаємо поки PostgreSQL повністю запуститься"""
    print("⏳ Чекаємо запуску PostgreSQL...")
    for i in range(10):
        try:
            conn = psycopg2.connect(
                host=HOST, port=PORT, user=USER, password=PASSWORD, database="postgres"
            )
            conn.close()
            print("✅ PostgreSQL готовий!")
            return True
        except:
            print(f"   Спроба {i+1}/10...")
            time.sleep(2)
    print("❌ Не вдалося підключитися до PostgreSQL")
    return False

def create_database():
    conn = psycopg2.connect(
        host=HOST, port=PORT, user=USER, password=PASSWORD, database="postgres"
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cur = conn.cursor()
    
    # Перевіряємо чи існує база
    cur.execute(f"SELECT 1 FROM pg_database WHERE datname = '{DB_NAME}'")
    if not cur.fetchone():
        cur.execute(f"CREATE DATABASE {DB_NAME}")
        print(f"✅ База даних '{DB_NAME}' створена!")
    else:
        print(f"✅ База даних '{DB_NAME}' вже існує.")
    
    cur.close()
    conn.close()

def create_tables_and_data():
    conn = psycopg2.connect(
        host=HOST, port=PORT, user=USER, password=PASSWORD, database=DB_NAME
    )
    cur = conn.cursor()

    # Видаляємо старі таблиці
    cur.execute("DROP TABLE IF EXISTS leases CASCADE;")
    cur.execute("DROP TABLE IF EXISTS premises CASCADE;")
    cur.execute("DROP TABLE IF EXISTS renters CASCADE;")

    # Створення таблиць
    cur.execute("""
        CREATE TABLE renters (
            renter_id SERIAL PRIMARY KEY,
            company_name VARCHAR(150) NOT NULL,
            director VARCHAR(100),
            phone VARCHAR(25)
        );
    """)

    cur.execute("""
        CREATE TABLE premises (
            premise_id SERIAL PRIMARY KEY,
            area NUMERIC(8,2) NOT NULL,
            rent_per_m2 NUMERIC(10,2) NOT NULL,
            floor INTEGER CHECK (floor > 0),
            has_phone BOOLEAN DEFAULT FALSE,
            renovation VARCHAR(50) CHECK (renovation IN ('звичайне', 'поліпшене', 'євро'))
        );
    """)

    cur.execute("""
        CREATE TABLE leases (
            lease_id SERIAL PRIMARY KEY,
            start_date DATE NOT NULL,
            duration_days INTEGER NOT NULL CHECK (duration_days > 0),
            purpose VARCHAR(50) CHECK (purpose IN ('офіс', 'кіоск', 'склад')),
            renter_id INTEGER REFERENCES renters(renter_id) ON DELETE CASCADE,
            premise_id INTEGER REFERENCES premises(premise_id) ON DELETE CASCADE
        );
    """)

    print("✅ Таблиці успішно створено.")

    # === ЗАПОВНЕННЯ ДАНИМИ ===
    # 5 Орендарів
    for _ in range(5):
        cur.execute("INSERT INTO renters (company_name, director, phone) VALUES (%s, %s, %s)",
                    (fake.company(), fake.name(), fake.phone_number()))

    # 11 Приміщень
    renovations = ['звичайне', 'поліпшене', 'євро']
    for _ in range(11):
        cur.execute("""
            INSERT INTO premises (area, rent_per_m2, floor, has_phone, renovation)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            round(random.uniform(30, 400), 2),
            round(random.uniform(200, 550), 2),
            random.randint(1, 15),
            random.choice([True, False]),
            random.choice(renovations)
        ))

    # 11 Договорів
    cur.execute("SELECT renter_id FROM renters")
    renter_ids = [row[0] for row in cur.fetchall()]

    cur.execute("SELECT premise_id FROM premises")
    premise_ids = [row[0] for row in cur.fetchall()]

    purposes = ['офіс', 'кіоск', 'склад']

    for _ in range(11):
        cur.execute("""
            INSERT INTO leases (start_date, duration_days, purpose, renter_id, premise_id)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            fake.date_between(start_date='-2y', end_date='today'),
            random.randint(60, 1095),
            random.choice(purposes),
            random.choice(renter_ids),
            random.choice(premise_ids)
        ))

    conn.commit()
    print("✅ Дані успішно заповнені (5 орендарів, 11 приміщень, 11 договорів)!")
    
    cur.close()
    conn.close()

if __name__ == "__main__":
    if wait_for_db():
        create_database()
        create_tables_and_data()
    else:
        print("❌ Не вдалося підключитися до бази. Перевір Docker!")