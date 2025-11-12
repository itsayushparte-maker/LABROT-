import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
from datetime import datetime

# Create plots directory if it doesn't exist
if not os.path.exists('plots'):
    os.makedirs('plots')

def load_data():
    """
    Load the COVID-19 datasets from local files
    """
    print("Loading COVID-19 datasets...")
    
    # Load the datasets
    confirmed = pd.read_csv("time_series_covid19_confirmed_global.csv")
    deaths = pd.read_csv("time_series_covid19_deaths_global.csv")
    recovered = pd.read_csv("time_series_covid19_recovered_global.csv")
    
    print(f"Confirmed dataset shape: {confirmed.shape}")
    print(f"Deaths dataset shape: {deaths.shape}")
    print(f"Recovered dataset shape: {recovered.shape}")
    
    return confirmed, deaths, recovered

def clean_data(confirmed, deaths, recovered):
    """
    Clean and preprocess the data
    """
    print("Cleaning and preprocessing data...")
    
    # Handle missing values - fill NaN with 0
    confirmed = confirmed.fillna(0)
    deaths = deaths.fillna(0)
    recovered = recovered.fillna(0)
    
    # Ensure numeric columns (except Country/Region) are actually numeric
    date_columns = [col for col in confirmed.columns if col not in ['Province/State', 'Country/Region', 'Lat', 'Long']]
    for col in date_columns:
        confirmed[col] = pd.to_numeric(confirmed[col], errors='coerce')
        deaths[col] = pd.to_numeric(deaths[col], errors='coerce')
        if col in recovered.columns:  # Recovered dataset might have different columns
            recovered[col] = pd.to_numeric(recovered[col], errors='coerce')
    
    # Fill NaN values with 0 after conversion
    confirmed = confirmed.fillna(0)
    deaths = deaths.fillna(0)
    recovered = recovered.fillna(0)
    
    # Aggregate data by country (some countries have data split by province/state)
    # First, we need to ensure that only numeric columns are summed
    confirmed_numeric = confirmed.select_dtypes(include=[np.number])
    confirmed_non_numeric = confirmed.select_dtypes(exclude=[np.number])
    confirmed_agg = confirmed.groupby('Country/Region')[confirmed_numeric.columns].sum().reset_index()
    # Add back non-numeric columns (like Country/Region)
    confirmed_agg = confirmed_agg.merge(confirmed_non_numeric.drop_duplicates('Country/Region'), on='Country/Region', how='left')
    
    deaths_numeric = deaths.select_dtypes(include=[np.number])
    deaths_non_numeric = deaths.select_dtypes(exclude=[np.number])
    deaths_agg = deaths.groupby('Country/Region')[deaths_numeric.columns].sum().reset_index()
    # Add back non-numeric columns (like Country/Region)
    deaths_agg = deaths_agg.merge(deaths_non_numeric.drop_duplicates('Country/Region'), on='Country/Region', how='left')
    
    recovered_numeric = recovered.select_dtypes(include=[np.number])
    recovered_non_numeric = recovered.select_dtypes(exclude=[np.number])
    recovered_agg = recovered.groupby('Country/Region')[recovered_numeric.columns].sum().reset_index()
    # Add back non-numeric columns (like Country/Region)
    recovered_agg = recovered_agg.merge(recovered_non_numeric.drop_duplicates('Country/Region'), on='Country/Region', how='left')
    
    # Remove the Lat and Long columns as they're not needed after aggregation
    if 'Lat' in confirmed_agg.columns and 'Long' in confirmed_agg.columns:
        confirmed_agg = confirmed_agg.drop(['Lat', 'Long'], axis=1)
    if 'Lat' in deaths_agg.columns and 'Long' in deaths_agg.columns:
        deaths_agg = deaths_agg.drop(['Lat', 'Long'], axis=1)
    if 'Lat' in recovered_agg.columns and 'Long' in recovered_agg.columns:
        recovered_agg = recovered_agg.drop(['Lat', 'Long'], axis=1)
    
    return confirmed_agg, deaths_agg, recovered_agg

def combine_datasets(confirmed, deaths, recovered):
    """
    Combine the three datasets into a unified DataFrame
    """
    print("Combining datasets...")
    
    # Get only the date columns (exclude identifier columns)
    date_columns_confirmed = [col for col in confirmed.columns if col not in ['Province/State', 'Country/Region', 'Lat', 'Long']]
    date_columns_deaths = [col for col in deaths.columns if col not in ['Province/State', 'Country/Region', 'Lat', 'Long']]
    date_columns_recovered = [col for col in recovered.columns if col not in ['Province/State', 'Country/Region', 'Lat', 'Long']]
    
    # Melt the data to convert from wide to long format
    confirmed_melted = confirmed.melt(id_vars=['Country/Region'], 
                                      value_vars=date_columns_confirmed,
                                      var_name='Date', 
                                      value_name='Confirmed')
    deaths_melted = deaths.melt(id_vars=['Country/Region'], 
                                value_vars=date_columns_deaths,
                                var_name='Date', 
                                value_name='Deaths')
    recovered_melted = recovered.melt(id_vars=['Country/Region'], 
                                      value_vars=date_columns_recovered,
                                      var_name='Date', 
                                      value_name='Recovered')
    
    # Convert date strings to datetime objects
    confirmed_melted['Date'] = pd.to_datetime(confirmed_melted['Date'])
    deaths_melted['Date'] = pd.to_datetime(deaths_melted['Date'])
    recovered_melted['Date'] = pd.to_datetime(recovered_melted['Date'])
    
    # Merge the datasets
    merged = confirmed_melted.merge(deaths_melted, 
                                    on=['Country/Region', 'Date'], 
                                    how='outer')
    merged = merged.merge(recovered_melted, 
                          on=['Country/Region', 'Date'], 
                          how='outer')
    
    # Fill NaN values with 0
    merged = merged.fillna(0)
    
    # Calculate Active cases
    merged['Active'] = merged['Confirmed'] - merged['Deaths'] - merged['Recovered']
    
    return merged

def generate_summary_stats(df):
    """
    Generate summary statistics by country and globally
    """
    print("Generating summary statistics...")
    
    # Latest date in the dataset
    latest_date = df['Date'].max()
    latest_data = df[df['Date'] == latest_date]
    
    # Global statistics
    global_confirmed = latest_data['Confirmed'].sum()
    global_deaths = latest_data['Deaths'].sum()
    global_recovered = latest_data['Recovered'].sum()
    global_active = latest_data['Active'].sum()
    
    print("\n=== GLOBAL STATISTICS ===")
    print(f"As of {latest_date.strftime('%Y-%m-%d')}:")
    print(f"Total Confirmed Cases: {global_confirmed:,}")
    print(f"Total Deaths: {global_deaths:,}")
    print(f"Total Recovered: {global_recovered:,}")
    print(f"Total Active Cases: {global_active:,}")
    print(f"Global Mortality Rate: {(global_deaths/global_confirmed)*100:.2f}%")
    print(f"Global Recovery Rate: {(global_recovered/global_confirmed)*100:.2f}%")
    
    # Country-level statistics
    country_stats = latest_data.groupby('Country/Region').agg({
        'Confirmed': 'sum',
        'Deaths': 'sum',
        'Recovered': 'sum',
        'Active': 'sum'
    }).reset_index()
    
    # Calculate rates
    country_stats['Mortality_Rate'] = (country_stats['Deaths'] / country_stats['Confirmed']) * 100
    country_stats['Recovery_Rate'] = (country_stats['Recovered'] / country_stats['Confirmed']) * 100
    
    # Replace inf and nan values with 0
    country_stats = country_stats.replace([np.inf, -np.inf], np.nan).fillna(0)
    
    return country_stats

def identify_top_countries(country_stats):
    """
    Identify top 10 affected countries based on confirmed cases and fatalities
    """
    print("Identifying top 10 affected countries...")
    
    # Top 10 countries by confirmed cases
    top_confirmed = country_stats.nlargest(10, 'Confirmed')
    print("\n=== TOP 10 COUNTRIES BY CONFIRMED CASES ===")
    for idx, row in top_confirmed.iterrows():
        print(f"{row['Country/Region']}: {row['Confirmed']:,.0f} confirmed cases")
    
    # Top 10 countries by deaths
    top_deaths = country_stats.nlargest(10, 'Deaths')
    print("\n=== TOP 10 COUNTRIES BY DEATHS ===")
    for idx, row in top_deaths.iterrows():
        print(f"{row['Country/Region']}: {row['Deaths']:,.0f} deaths")
    
    return top_confirmed, top_deaths

def trend_analysis(df):
    """
    Perform trend analysis for total confirmed cases, deaths, and recoveries over time
    """
    print("Performing trend analysis...")
    
    # Global trend over time
    daily_totals = df.groupby('Date').agg({
        'Confirmed': 'sum',
        'Deaths': 'sum',
        'Recovered': 'sum',
        'Active': 'sum'
    }).reset_index()
    
    return daily_totals

def create_visualizations(df, daily_totals, top_confirmed, top_deaths):
    """
    Create visualizations for the analysis
    """
    print("Creating visualizations...")
    
    # Set style
    plt.style.use('seaborn-v0_8')
    sns.set_palette("husl")
    
    # 1. Line chart showing global trends over time
    plt.figure(figsize=(12, 8))
    plt.plot(daily_totals['Date'], daily_totals['Confirmed'], label='Confirmed', linewidth=2)
    plt.plot(daily_totals['Date'], daily_totals['Deaths'], label='Deaths', linewidth=2)
    plt.plot(daily_totals['Date'], daily_totals['Recovered'], label='Recovered', linewidth=2)
    plt.plot(daily_totals['Date'], daily_totals['Active'], label='Active', linewidth=2)
    plt.xlabel('Date')
    plt.ylabel('Number of Cases')
    plt.title('Global COVID-19 Trends Over Time')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('plots/global_trends.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # 2. Bar chart for top 10 affected countries by confirmed cases
    plt.figure(figsize=(12, 8))
    plt.barh(top_confirmed['Country/Region'], top_confirmed['Confirmed'], color='skyblue')
    plt.xlabel('Number of Confirmed Cases')
    plt.title('Top 10 Countries by Confirmed Cases')
    plt.grid(axis='x', alpha=0.3)
    plt.tight_layout()
    plt.savefig('plots/top10_confirmed.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # 3. Bar chart for top 10 countries by deaths
    plt.figure(figsize=(12, 8))
    plt.barh(top_deaths['Country/Region'], top_deaths['Deaths'], color='salmon')
    plt.xlabel('Number of Deaths')
    plt.title('Top 10 Countries by Deaths')
    plt.grid(axis='x', alpha=0.3)
    plt.tight_layout()
    plt.savefig('plots/top10_deaths.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # 4. Pie chart showing percentage distribution of deaths and recoveries
    latest_date = df['Date'].max()
    latest_data = df[df['Date'] == latest_date]
    
    total_confirmed = latest_data['Confirmed'].sum()
    total_deaths = latest_data['Deaths'].sum()
    total_recovered = latest_data['Recovered'].sum()
    total_active = latest_data['Active'].sum()
    
    plt.figure(figsize=(10, 10))
    labels = ['Deaths', 'Recovered', 'Active']
    sizes = [total_deaths, total_recovered, total_active]
    colors = ['salmon', 'lightgreen', 'skyblue']
    plt.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
    plt.title('Global Distribution of COVID-19 Cases')
    plt.axis('equal')
    plt.tight_layout()
    plt.savefig('plots/case_distribution.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # 5. Heatmap showing correlation among variables
    correlation_data = df[['Confirmed', 'Deaths', 'Recovered', 'Active']]
    correlation_matrix = correlation_data.corr()
    
    plt.figure(figsize=(8, 6))
    sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0)
    plt.title('Correlation Matrix of COVID-19 Variables')
    plt.tight_layout()
    plt.savefig('plots/correlation_heatmap.png', dpi=300, bbox_inches='tight')
    plt.close()

def save_cleaned_data(df):
    """
    Save the cleaned dataset to a CSV file
    """
    print("Saving cleaned dataset...")
    df.to_csv('covid19_cleaned.csv', index=False)
    print("Cleaned dataset saved as 'covid19_cleaned.csv'")

def main():
    """
    Main function to run the complete analysis
    """
    print("=== COVID-19 DATA ANALYSIS PROJECT ===")
    print("Using JHU CSSE Dataset")
    
    # Step 1: Load data
    confirmed, deaths, recovered = load_data()
    
    # Step 2: Clean data
    confirmed_clean, deaths_clean, recovered_clean = clean_data(confirmed, deaths, recovered)
    
    # Step 3: Combine datasets
    combined_data = combine_datasets(confirmed_clean, deaths_clean, recovered_clean)
    
    # Step 4: Generate summary statistics
    country_stats = generate_summary_stats(combined_data)
    
    # Step 5: Identify top countries
    top_confirmed, top_deaths = identify_top_countries(country_stats)
    
    # Step 6: Trend analysis
    daily_totals = trend_analysis(combined_data)
    
    # Step 7: Create visualizations
    create_visualizations(combined_data, daily_totals, top_confirmed, top_deaths)
    
    # Step 8: Save cleaned data
    save_cleaned_data(combined_data)
    
    print("\n=== ANALYSIS COMPLETE ===")
    print("Summary statistics and visualizations have been generated.")
    print("Cleaned dataset saved as 'covid19_cleaned.csv'")
    print("Plots saved in the 'plots' directory.")

if __name__ == "__main__":
    main()