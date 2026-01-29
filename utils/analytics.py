import pandas as pd
import plotly.express as px
import datetime

def get_projects_df(projects_data):
    if not projects_data:
        return pd.DataFrame(columns=["id", "name", "client", "budget", "travel_rate"])
    return pd.DataFrame(projects_data)

def get_entries_df(entries_data):
    expected_cols = [
        "id", "project_id", "date", "type", "value", 
        "cost", "description", "category", "origin", "destination"
    ]
    if not entries_data:
        return pd.DataFrame(columns=expected_cols)
    
    df = pd.DataFrame(entries_data)
    
    # Ensure all columns exist
    for col in expected_cols:
        if col not in df.columns:
            df[col] = None
            
    # Convert date safely
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors='coerce')
        
    return df

def filter_by_date(df, start_date, end_date):
    if df.empty or not start_date or not end_date:
        return df
    # Ensure comparison works by converting inputs to timestamps
    mask = (df['date'] >= pd.to_datetime(start_date)) & (df['date'] <= pd.to_datetime(end_date))
    return df.loc[mask]

def calculate_grouped_kpis(entries_df, projects_df):
    """
    Returns a dataframe with totals per project
    """
    if entries_df.empty:
        return pd.DataFrame()

    # 1. Sum Hours AND Labor Cost
    # We aggregate both value (hours) and cost (money) for Time entries
    time_stats = entries_df[entries_df['type'] == 'Time'].groupby('project_id')[['value', 'cost']].sum().reset_index()
    time_stats = time_stats.rename(columns={'value': 'Total Hours', 'cost': 'Labor Cost'})
    
    # 2. Sum Expenses
    expenses = entries_df[entries_df['type'] == 'Expense'].groupby('project_id')['cost'].sum().reset_index(name='Expenses')
    
    # 3. Sum Travel Cost
    travel_cost = entries_df[entries_df['type'] == 'Travel'].groupby('project_id')['cost'].sum().reset_index(name='Travel Cost')
    
    # 4. Sum Travel Distance
    travel_dist = entries_df[entries_df['type'] == 'Travel'].groupby('project_id')['value'].sum().reset_index(name='Travel km')

    # Base Summary DataFrame
    if projects_df.empty:
        summary = pd.DataFrame({'id': entries_df['project_id'].unique(), 'name': 'Unknown'})
    else:
        summary = projects_df[['id', 'name', 'client']].copy()

    # --- Merges ---
    
    # Merge 1: Time Stats (Hours + Labor Cost)
    summary = summary.merge(time_stats, left_on='id', right_on='project_id', how='left')
    summary = summary.drop(columns=['project_id'], errors='ignore')
    
    # Merge 2: Expenses
    summary = summary.merge(expenses, left_on='id', right_on='project_id', how='left')
    summary = summary.drop(columns=['project_id'], errors='ignore')
    
    # Merge 3: Travel Cost
    summary = summary.merge(travel_cost, left_on='id', right_on='project_id', how='left')
    summary = summary.drop(columns=['project_id'], errors='ignore')
    
    # Merge 4: Travel Dist
    summary = summary.merge(travel_dist, left_on='id', right_on='project_id', how='left')
    summary = summary.drop(columns=['project_id'], errors='ignore')
    
    # Fill NaN with 0 to allow addition
    summary = summary.fillna(0)
    
    # --- FIX: Include Labor Cost in Total ---
    summary['Total Cost'] = summary['Labor Cost'] + summary['Expenses'] + summary['Travel Cost']
    
    return summary

def plot_project_breakdown(summary_df):
    if summary_df.empty:
        return None
    
    # Melt for stacked/grouped bar chart
    melted = summary_df.melt(
        id_vars=['name'], 
        value_vars=['Total Hours', 'Total Cost'], 
        var_name='Metric', 
        value_name='Value'
    )
    
    fig = px.bar(
        melted, 
        x='name', 
        y='Value', 
        color='Metric', 
        barmode='group',
        title="Project Comparison: Hours vs Costs"
    )
    
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor='rgba(128, 128, 128, 0.2)'),
        margin=dict(l=20, r=20, t=40, b=20)
    )
    return fig