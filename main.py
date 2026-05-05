import psycopg2
from tabulate import tabulate
from datetime import datetime

# ====================== НАЛАШТУВАННЯ ======================
DB_CONFIG = {
    "host": "localhost",
    "database": "rent_office",
    "user": "postgres",
    "password": "postgres"
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def print_table(query: str, title: str):
    """Виводить результат запиту у красивому табличному вигляді"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(query)
        rows = cur.fetchall()
        if not rows:
            print(f"\n=== {title} ===\nДаних не знайдено.")
            return
        
        headers = [desc[0] for desc in cur.description]
        print(f"\n=== {title} ===")
        print(tabulate(rows, headers=headers, tablefmt="pretty"))
    except Exception as e:
        print(f"Помилка при виконанні запиту '{title}': {e}")
    finally:
        cur.close()
        conn.close()

# ====================== ОСНОВНА ПРОГРАМА ======================
def main():
    print("=== Лабораторна робота №9. Варіант 11 - Облік орендної плати ===\n")
    
    conn = get_connection()
    cur = conn.cursor()
    
    # Вивід структури та даних всіх таблиць
    tables = ["renters", "premises", "leases"]
    for table in tables:
        print_table(f"SELECT * FROM {table} ORDER BY 1;", f"Таблиця: {table.upper()}")
    
    # ====================== ЗАПИТИ ЗА ВАРІАНТОМ 11 ======================
    
    # 1. Всі орендарі, які орендують приміщення під склад
    print_table("""
        SELECT DISTINCT r.company_name, r.director, r.phone
        FROM renters r
        JOIN leases l ON r.renter_id = l.renter_id
        WHERE l.purpose = 'склад'
        ORDER BY r.company_name;
    """, "1. Орендарі приміщень під склад")

    # 2. Загальна орендна плата за кожне приміщення (обчислювальне поле)
    print_table("""
        SELECT 
            p.premise_id,
            p.area,
            p.rent_per_m2,
            p.renovation,
            ROUND(p.area * p.rent_per_m2, 2) AS total_rent_per_month
        FROM premises p
        ORDER BY total_rent_per_month DESC;
    """, "2. Загальна орендна плата за кожне приміщення")

    # 3. Загальна площа приміщень за типом оздоблення (підсумковий)
    print_table("""
        SELECT 
            renovation,
            COUNT(*) as count_premises,
            ROUND(SUM(area), 2) as total_area
        FROM premises
        GROUP BY renovation
        ORDER BY total_area DESC;
    """, "3. Загальна площа за типом оздоблення")

    # 4. Кінцева дата дії кожного договору (обчислювальне поле)
    print_table("""
        SELECT 
            l.lease_id,
            r.company_name,
            p.premise_id,
            l.start_date,
            l.duration_days,
            (l.start_date + l.duration_days * INTERVAL '1 day')::date AS end_date
        FROM leases l
        JOIN renters r ON l.renter_id = r.renter_id
        JOIN premises p ON l.premise_id = p.premise_id
        ORDER BY end_date;
    """, "4. Кінцева дата дії договорів оренди")

    # 5. Кількість приміщень за призначенням і типом оздоблення (перехресний запит)
    print_table("""
        SELECT 
            renovation,
            COUNT(CASE WHEN purpose = 'офіс' THEN 1 END) AS office,
            COUNT(CASE WHEN purpose = 'кіоск' THEN 1 END) AS kiosk,
            COUNT(CASE WHEN purpose = 'склад' THEN 1 END) AS warehouse,
            COUNT(*) AS total
        FROM leases l
        JOIN premises p ON l.premise_id = p.premise_id
        GROUP BY renovation
        ORDER BY renovation;
    """, "5. Кількість приміщень за типом оздоблення та призначенням")

    # 6. Приміщення за обраним типом оздоблення (запит з параметром)
    renovation_type = 'євро'   # ← Зміни тут на 'звичайне', 'поліпшене' або 'євро'
    print_table(f"""
        SELECT 
            p.premise_id,
            p.area,
            p.rent_per_m2,
            p.floor,
            p.has_phone,
            ROUND(p.area * p.rent_per_m2, 2) AS monthly_rent
        FROM premises p
        WHERE p.renovation = '{renovation_type}'
        ORDER BY p.area DESC;
    """, f"6. Приміщення з оздобленням '{renovation_type}'")

    print("\n=== Всі запити успішно виконані! ===")

if __name__ == "__main__":
    main()