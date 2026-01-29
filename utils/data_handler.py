import json
import os
import pandas as pd
from datetime import datetime

DATA_DIR = 'data'
PROJECTS_FILE = os.path.join(DATA_DIR, 'projects.json')
ENTRIES_FILE = os.path.join(DATA_DIR, 'entries.json')
TIMER_FILE = os.path.join(DATA_DIR, 'active_timer.json')

def _ensure_data_dir():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    
    for file_path in [PROJECTS_FILE, ENTRIES_FILE]:
        if not os.path.exists(file_path):
            with open(file_path, 'w') as f:
                json.dump([], f)
    
    if not os.path.exists(TIMER_FILE):
        with open(TIMER_FILE, 'w') as f:
            json.dump(None, f)

def load_data(file_path):
    _ensure_data_dir()
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except json.JSONDecodeError:
        return [] if file_path != TIMER_FILE else None

def save_data(file_path, data):
    _ensure_data_dir()
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=4, default=str)

# --- Projects ---
def get_projects():
    return load_data(PROJECTS_FILE)

def add_project(name, client, budget, hourly_rate, travel_rate):
    projects = get_projects()
    new_id = max([p['id'] for p in projects], default=0) + 1
    new_project = {
        "id": new_id,
        "name": name,
        "client": client,
        "budget": float(budget),
        "hourly_rate": float(hourly_rate),
        "travel_rate": float(travel_rate),
        "is_archived": False,
        "is_default": False,
        "created_at": datetime.now().strftime("%Y-%m-%d")
    }
    projects.append(new_project)
    save_data(PROJECTS_FILE, projects)
    return new_project

def update_project(project_id, name, client, budget, hourly_rate, travel_rate):
    """Updates an existing project's details."""
    projects = get_projects()
    for p in projects:
        if p['id'] == project_id:
            p['name'] = name
            p['client'] = client
            p['budget'] = float(budget)
            p['hourly_rate'] = float(hourly_rate)
            p['travel_rate'] = float(travel_rate)
            break
    save_data(PROJECTS_FILE, projects)

def delete_project(project_id):
    projects = get_projects()
    projects = [p for p in projects if p['id'] != project_id]
    save_data(PROJECTS_FILE, projects)

def update_project_status(project_id, action):
    projects = get_projects()
    for p in projects:
        if p['id'] == project_id:
            if action == 'archive':
                p['is_archived'] = not p.get('is_archived', False)
            elif action == 'set_default':
                for other in projects:
                    other['is_default'] = False
                p['is_default'] = True
    save_data(PROJECTS_FILE, projects)

# --- Entries ---
def get_entries():
    return load_data(ENTRIES_FILE)

def add_entry(entry_type, data):
    entries = get_entries()
    new_id = max([e.get('id', 0) for e in entries], default=0) + 1
    entry = {
        "id": new_id,
        "type": entry_type,
        "created_at": datetime.now().isoformat()
    }
    entry.update(data)
    entries.append(entry)
    save_data(ENTRIES_FILE, entries)

def update_entries_from_df(df):
    clean_df = df.copy()
    if 'date' in clean_df.columns:
        clean_df['date'] = clean_df['date'].apply(
            lambda x: x.strftime('%Y-%m-%d') if isinstance(x, pd.Timestamp) else str(x)
        )
    for col in clean_df.columns:
        if pd.api.types.is_datetime64_any_dtype(clean_df[col]):
            clean_df[col] = clean_df[col].astype(str)
    data = clean_df.to_dict(orient='records')
    save_data(ENTRIES_FILE, data)

# --- Persistent Timer ---
def get_active_timer():
    return load_data(TIMER_FILE)

def start_timer(project_id, description=""):
    timer_data = {
        "project_id": project_id,
        "start_time": datetime.now().isoformat(),
        "description": description
    }
    save_data(TIMER_FILE, timer_data)

def stop_timer():
    save_data(TIMER_FILE, None)