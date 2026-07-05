import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  

os.makedirs("plots", exist_ok=True)
sns.set_theme(style="whitegrid")

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "")
DB_NAME = os.getenv("DB_NAME", "")
DB_USER = os.getenv("DB_USER", "")
DB_PASS = os.getenv("DB_PASS", "")
DB_SCHEMA = os.getenv("DB_SCHEMA", "public")
CSV_FILE = "boat_rentals_cleaned.csv"


def load_from_db():
    import psycopg2
    conn = psycopg2.connect(
        host=DB_HOST, port=DB_PORT, database=DB_NAME,
        user=DB_USER, password=DB_PASS, sslmode="require"
    )
    with conn.cursor() as cursor:
        cursor.execute(f"SET search_path TO {DB_SCHEMA};")

    query_wear = """
        SELECT bt.type_name AS boat_label,
               COUNT(r.rental_id)::FLOAT / 100.0 AS wear_coefficient
        FROM boat_types bt
        JOIN boats b ON bt.type_id = b.type_id
        LEFT JOIN rentals r ON b.boat_id = r.boat_id
        GROUP BY bt.type_name
        ORDER BY wear_coefficient DESC;
    """
    query_colors = """
        SELECT color, COUNT(*) AS total_boats
        FROM boats
        GROUP BY color
        ORDER BY total_boats DESC;
    """
    query_top3 = """
        SELECT bt.type_name AS boat_label,
               COUNT(r.rental_id)::FLOAT / 100.0 AS wear_coefficient_at_date
        FROM boat_types bt
        JOIN boats b ON bt.type_id = b.type_id
        LEFT JOIN rentals r ON b.boat_id = r.boat_id
            AND r.start_datetime <= '2020-12-31 23:59:59'
        GROUP BY bt.type_name
        ORDER BY wear_coefficient_at_date DESC
        LIMIT 3;
    """
    df_wear   = pd.read_sql_query(query_wear, conn)
    df_colors = pd.read_sql_query(query_colors, conn)
    df_top3   = pd.read_sql_query(query_top3, conn)
    conn.close()
    return df_wear, df_colors, df_top3


def load_from_csv():
    df = pd.read_csv(CSV_FILE)
    df['start_datetime'] = pd.to_datetime(df['start_datetime'])

    df_wear = df.groupby('boat_type').size().reset_index(name='total_rentals')
    df_wear['wear_coefficient'] = df_wear['total_rentals'] / 100.0
    df_wear = df_wear.sort_values('wear_coefficient', ascending=False)
    df_wear = df_wear.rename(columns={'boat_type': 'boat_label'})

    df_colors = df['color'].value_counts().reset_index()
    df_colors.columns = ['color', 'total_boats']

    df_2020 = df[df['start_datetime'] <= '2020-12-31 23:59:59']
    df_top3 = df_2020.groupby('boat_type').size().reset_index(name='total_rentals')
    df_top3['wear_coefficient_at_date'] = df_top3['total_rentals'] / 100.0
    df_top3 = df_top3.sort_values('wear_coefficient_at_date', ascending=False).head(3)
    df_top3 = df_top3.rename(columns={'boat_type': 'boat_label'})

    return df_wear, df_colors, df_top3


# Пробуем подключиться к БД, при ошибке читаем из CSV
try:
    print("Подключение к базе данных...")
    df_wear, df_colors, df_top3 = load_from_db()
    print("Данные загружены из PostgreSQL.")
except Exception as e:
    print(f"Подключение к БД недоступно ({e})")
    print(f"Загрузка данных из {CSV_FILE}...")
    df_wear, df_colors, df_top3 = load_from_csv()
    print("Данные загружены из CSV.")


# ДИАГРАММА 1: Коэффициент изношенности плавсредств
plt.figure(figsize=(12, 6))
ax = sns.barplot(data=df_wear.head(15), x="wear_coefficient", y="boat_label", color="#4878a0")
for p in ax.patches:
    ax.annotate(f"{p.get_width():.2f}",
                (p.get_width(), p.get_y() + p.get_height() / 2.),
                ha='left', va='center', fontsize=11, xytext=(5, 0),
                textcoords='offset points')
plt.title("Коэффициент изношенности плавсредств (Кол-во прокатов / 100)", fontsize=14, fontweight='bold')
plt.xlabel("Коэффициент износа", fontsize=12)
plt.ylabel("Плавсредство", fontsize=12)
plt.tight_layout()
plt.savefig("plots/plot1_wear_coefficient.png", dpi=300)
plt.close()
print("- График 1 сохранён: plots/plot1_wear_coefficient.png")


# ДИАГРАММА 2: Распределение плавсредств по цветам
color_map = {'Красный': '#ff4d4d', 'Синий': '#3399ff', 'Зеленый': '#33cc33',
             'Желтый': '#ffff33', 'Белый': '#f2f2f2'}
colors = [color_map.get(c, '#8c8c8c') for c in df_colors['color']]

plt.figure(figsize=(8, 8))
plt.pie(df_colors['total_boats'], labels=df_colors['color'], autopct='%1.1f%%',
        startangle=140, colors=colors,
        wedgeprops={'edgecolor': 'black', 'linewidth': 1})
plt.title("Распределение плавсредств по цветам в реестре", fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig("plots/plot2_boat_colors.png", dpi=300)
plt.close()
print("- График 2 сохранён: plots/plot2_boat_colors.png")


# ДИАГРАММА 3: TOP-3 плавсредств по износу на 31.12.2020
plt.figure(figsize=(8, 5))
ax = sns.barplot(data=df_top3, x="boat_label", y="wear_coefficient_at_date", color="#4878a0")
plt.title("TOP-3 плавсредств по износу на 31.12.2020", fontsize=14, fontweight='bold')
plt.xlabel("Плавсредство", fontsize=12)
plt.ylabel("Коэффициент износа", fontsize=12)
for p in ax.patches:
    ax.annotate(f"{p.get_height():.2f}",
                (p.get_x() + p.get_width() / 2., p.get_height()),
                ha='center', va='bottom', xytext=(0, 5),
                textcoords='offset points', fontsize=11)
plt.tight_layout()
plt.savefig("plots/plot3_top3_wear.png", dpi=300)
plt.close()
print("- График 3 сохранён: plots/plot3_top3_wear.png")

print("\n[УСПЕХ] Все графики успешно сгенерированы!")