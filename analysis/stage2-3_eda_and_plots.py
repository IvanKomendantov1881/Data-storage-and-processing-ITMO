import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")

df = pd.read_csv('boat_rentals_cleaned.csv')

df['start_datetime'] = pd.to_datetime(df['start_datetime'])
df['end_datetime'] = pd.to_datetime(df['end_datetime'])
df['start_hour'] = df['start_datetime'].dt.hour

numeric_cols = ['hourly_rate', 'wear_rating', 'duration_minutes']


# ==========================================
# ОПИСАТЕЛЬНАЯ СТАТИСТИКА
# ==========================================
stats = df[numeric_cols].describe().T
stats.columns = ['count', 'mean', 'std', 'min', '25%', '50%', '75%', 'max']
stats = stats.round(3)

print("=" * 65)
print("ОПИСАТЕЛЬНАЯ СТАТИСТИКА ПО ЧИСЛОВЫМ АТРИБУТАМ")
print("=" * 65)
print(stats.to_string())
print("=" * 65)

# Таблица статистики как изображение
fig, ax = plt.subplots(figsize=(12, 3))
ax.axis('off')

table = ax.table(
    cellText=stats.values,
    rowLabels=stats.index,
    colLabels=stats.columns,
    cellLoc='center',
    loc='center'
)
table.auto_set_font_size(False)
table.set_fontsize(11)
table.scale(1.2, 2)

for (row, col), cell in table.get_celld().items():
    if row == 0 or col == -1:
        cell.set_facecolor('#4472C4')
        cell.set_text_props(color='white', fontweight='bold')
    else:
        cell.set_facecolor('#EEF2FF' if row % 2 == 0 else 'white')

plt.title('Описательная статистика числовых атрибутов датасета',
          fontsize=14, fontweight='bold', pad=20)
plt.tight_layout()
plt.savefig('plot_stats_table.png', dpi=300, bbox_inches='tight')
plt.close()
print("Таблица статистики сохранена: plot_stats_table.png")


# ==========================================
# ГРАФИК 1: Загруженность проката по часам
# ==========================================
plt.figure(figsize=(10, 6))
hour_counts = df['start_hour'].value_counts().sort_index()

ax = sns.barplot(x=hour_counts.index, y=hour_counts.values, color='steelblue')

for p in ax.patches:
    ax.annotate(f"{int(p.get_height())}",
                (p.get_x() + p.get_width() / 2., p.get_height()),
                ha='center', va='bottom', fontsize=9, xytext=(0, 3),
                textcoords='offset points')

plt.title('Распределение количества аренд по часам дня', fontsize=16, pad=15)
plt.xlabel('Час дня', fontsize=12)
plt.ylabel('Количество аренд', fontsize=12)
plt.tight_layout()
plt.savefig('plot1_hourly_demand.png', dpi=300)
plt.close()
print("График 1 сохранён: plot1_hourly_demand.png")


# ==========================================
# ГРАФИК 2: Доля типов плавсредств в прокате
# ==========================================
plt.figure(figsize=(8, 8))
type_counts = df['boat_type'].value_counts()

def make_autopct(values):
    def autopct(pct):
        total = sum(values)
        val = int(round(pct * total / 100.0))
        return f'{pct:.1f}%\n({val} шт.)'
    return autopct

plt.pie(type_counts.values,
        labels=None,
        autopct=make_autopct(type_counts.values),
        colors=sns.color_palette("pastel"),
        startangle=140,
        wedgeprops={"edgecolor": "k", 'linewidth': 1, 'antialiased': True})

plt.title('Доли типов плавсредств в общем количестве прокатов', fontsize=16, pad=15)
plt.legend(title="Тип плавсредства", labels=type_counts.index, loc="best", bbox_to_anchor=(1, 0.5))
plt.tight_layout()
plt.savefig('plot2_boat_types.png', dpi=300)
plt.close()
print("График 2 сохранён: plot2_boat_types.png")


# ==========================================
# ГРАФИК 3: Средний коэффициент износа по производителям
# ==========================================
plt.figure(figsize=(10, 6))

wear_by_maker = df.groupby('manufacturer')['wear_rating'].mean().reset_index()
wear_by_maker = wear_by_maker.sort_values(by='wear_rating', ascending=False)

ax = sns.barplot(data=wear_by_maker, x='wear_rating', y='manufacturer', color='steelblue')

for p in ax.patches:
    ax.annotate(f"{p.get_width():.3f}",
                (p.get_width(), p.get_y() + p.get_height() / 2.),
                ha='left', va='center', fontsize=10, xytext=(5, 0),
                textcoords='offset points')

plt.title('Средний коэффициент износа лодок по производителям', fontsize=16, pad=15)
plt.xlabel('Средний коэффициент износа', fontsize=12)
plt.ylabel('Производитель', fontsize=12)
plt.tight_layout()
plt.savefig('plot3_wear_by_maker.png', dpi=300)
plt.close()
print("График 3 сохранён: plot3_wear_by_maker.png")

print("\n[УСПЕХ] Все графики и статистика успешно сгенерированы!")