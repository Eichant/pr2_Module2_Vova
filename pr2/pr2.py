import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os

# Налаштування відображення
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

# Завантаження даних
def load_stores_data():
    df = pd.read_excel(r'C:\Users\venga\OneDrive\Desktop\pr2\StoresData.xlsx', sheet_name='Stores-Data')
    return df

# Аналіз для варіанту 6: Store -> State -> Store Type
def analyze_variant_6(df):
    print("=== ВАРІАНТ 6: Store -> State -> Store Type ===")
    
    # Мапимо коди штатів на назви
    state_map = {
        1: 'NSW', 2: 'Victoria', 3: 'Queensland', 4: 'South Australia',
        5: 'Western Australia', 6: 'Tasmania', 7: 'Northern Territory', 8: 'ACT'
    }
    
    location_map = {
        1: 'Strip', 2: 'Mall', 3: 'Country'
    }
    
    df['State_Name'] = df['State (Num)'].map(state_map)
    df['Location_Name'] = df['Loc\'n (Num)'].map(location_map)
    
    # Аналіз по штатах та типах локацій
    state_location_analysis = df.groupby(['State_Name', 'Location_Name']).agg({
        'Sales $m': ['sum', 'mean', 'count'],
        'Wages $m': 'mean',
        'No. Staff': 'mean',
        'GrossProfit': 'sum'
    }).round(3)
    
    print("\n1. Аналіз продажів по штатах та типах локацій:")
    print(state_location_analysis)
    
    # Детальний аналіз для Mall локацій (аналог Supermarket)
    mall_analysis = df[df['Location_Name'] == 'Mall'].groupby('State_Name').agg({
        'Sales $m': ['sum', 'mean', 'count'],
        'Store No.': list
    })
    
    print("\n2. Детальний аналіз для Mall (Supermarket):")
    print(mall_analysis)
    
    return df, state_location_analysis, mall_analysis

# Візуалізація результатів
def create_visualizations(df, state_location_analysis, mall_analysis):
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    
    # Графік 1: Загальні продажі по штатах
    sales_by_state = df.groupby('State_Name')['Sales $m'].sum().sort_values(ascending=False)
    axes[0, 0].bar(sales_by_state.index, sales_by_state.values, color='skyblue')
    axes[0, 0].set_title('Загальні продажі по штатах ($ млн)')
    axes[0, 0].set_ylabel('Продажі ($ млн)')
    axes[0, 0].tick_params(axis='x', rotation=45)
    
    # Графік 2: Розподіл типів локацій по штатах
    location_by_state = pd.crosstab(df['State_Name'], df['Location_Name'])
    location_by_state.plot(kind='bar', ax=axes[0, 1])
    axes[0, 1].set_title('Розподіл типів локацій по штатах')
    axes[0, 1].set_ylabel('Кількість магазинів')
    axes[0, 1].tick_params(axis='x', rotation=45)
    axes[0, 1].legend(title='Тип локації')
    
    # Графік 3: Середні продажі по типах локацій
    avg_sales_by_location = df.groupby('Location_Name')['Sales $m'].mean()
    axes[1, 0].pie(avg_sales_by_location.values, 
                   labels=avg_sales_by_location.index, 
                   autopct='%1.1f%%', 
                   colors=['#ff9999','#66b3ff','#99ff99'])
    axes[1, 0].set_title('Середні продажі по типах локацій')
    
    # Графік 4: Деталізація - Mall по штатах
    mall_sales = df[df['Location_Name'] == 'Mall'].groupby('State_Name')['Sales $m'].sum()
    axes[1, 1].bar(mall_sales.index, mall_sales.values, color='orange')
    axes[1, 1].set_title('Продажі Mall (Supermarket) по штатах')
    axes[1, 1].set_ylabel('Продажі ($ млн)')
    axes[1, 1].tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    plt.show()
    
    # Додаткові OLAP-візуалізації
    create_detailed_analysis(df)

# Детальний OLAP-аналіз
def create_detailed_analysis(df):
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
   
    
    # Drill Down 1: Аналіз продуктивності по штатах та типах
    productivity = df.groupby(['State_Name', 'Location_Name']).agg({
        'Sales $m': 'sum',
        'No. Staff': 'sum'
    })
    productivity['Sales_per_Staff'] = productivity['Sales $m'] / productivity['No. Staff']
    
    productivity_pivot = productivity['Sales_per_Staff'].unstack()
    productivity_pivot.plot(kind='bar', ax=axes[0, 0])
    axes[0, 0].set_title('Продажі на одного співробітника\n(по штатах та типах локацій)')
    axes[0, 0].set_ylabel('Продажі на співробітника ($ млн)')
    axes[0, 0].tick_params(axis='x', rotation=45)
    
    # Drill Down 2: Аналіз витрат на рекламу
    adv_analysis = df.groupby(['State_Name', 'Location_Name'])['Adv.$\'000'].mean().unstack()
    adv_analysis.plot(kind='bar', ax=axes[0, 1])
    axes[0, 1].set_title('Середні витрати на рекламу\n(по штатах та типах локацій)')
    axes[0, 1].set_ylabel('Витрати на рекламу ($ тис)')
    axes[0, 1].tick_params(axis='x', rotation=45)
    
    # Drill Down 3: Аналіз конкурентів
    comp_analysis = df.groupby(['State_Name', 'Location_Name'])['Competitors'].mean().unstack()
    comp_analysis.plot(kind='bar', ax=axes[1, 0])
    axes[1, 0].set_title('Середня кількість конкурентів\n(по штатах та типах локацій)')
    axes[1, 0].set_ylabel('Кількість конкурентів')
    axes[1, 0].tick_params(axis='x', rotation=45)
    
    # Drill Down 4: Аналіз парковок
    parking_analysis = df.groupby(['State_Name', 'Location_Name'])['Car Spaces'].mean().unstack()
    parking_analysis.plot(kind='bar', ax=axes[1, 1])
    axes[1, 1].set_title('Середня кількість парковок\n(по штатах та типах локацій)')
    axes[1, 1].set_ylabel('Кількість парковок')
    axes[1, 1].tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    plt.show()

# Головна функція
def main():
    print("Завантаження даних FOODmart...")
    df = load_stores_data()
    
    print(f"Завантажено {len(df)} записів про магазини")
    print("\nПерші 5 записів:")
    print(df.head())
    
    print("\nВиконання OLAP-аналізу для варіанту 6...")
    df, state_analysis, mall_analysis = analyze_variant_6(df)
    
    print("\nСтворення OLAP-візуалізацій...")
    create_visualizations(df, state_analysis, mall_analysis)
    
    # Зведена статистика
    print("\n=== ЗВЕДЕНА СТАТИСТИКА ===")
    total_stores = len(df)
    total_sales = df['Sales $m'].sum()
    avg_sales = df['Sales $m'].mean()
    
    print(f"Загальна кількість магазинів: {total_stores}")
    print(f"Загальні продажі: ${total_sales:.2f} млн")
    print(f"Середні продажі на магазин: ${avg_sales:.2f} млн")
    
    # Аналіз по типах локацій
    location_stats = df.groupby('Location_Name').agg({
        'Sales $m': ['count', 'sum', 'mean'],
        'Store No.': 'count'
    })
    print("\nСтатистика по типах локацій:")
    print(location_stats)

if __name__ == "__main__":
    main()