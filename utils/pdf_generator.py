from fpdf import FPDF
import pandas as pd
from datetime import datetime

class PDF(FPDF):
    def __init__(self, project_name):
        super().__init__()
        self.project_name = project_name

    def header(self):
        # Logo or Brand Name
        self.set_font('Arial', 'B', 16)
        self.cell(0, 10, 'ProjectTracker Report', 0, 1, 'L')
        
        # Subtitle / Project Name
        self.set_font('Arial', '', 12)
        self.set_text_color(100, 100, 100) # Grey
        self.cell(0, 8, f"Project: {self.project_name}", 0, 1, 'L')
        
        # Draw a line
        self.set_draw_color(200, 200, 200)
        self.line(10, 28, 200, 28)
        self.ln(15)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

def generate_project_pdf(project_name, client_name, stats, entries_df):
    """
    Generates a professional PDF report/invoice.
    """
    pdf = PDF(project_name)
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # --- INFO SECTION ---
    pdf.set_font('Arial', '', 11)
    pdf.set_text_color(0, 0, 0)
    
    # Right column: Date
    pdf.set_xy(120, 35)
    pdf.cell(30, 6, "Date:", 0, 0)
    pdf.cell(40, 6, datetime.today().strftime('%Y-%m-%d'), 0, 1, 'R')
    
    # Left column: Client Info
    pdf.set_xy(10, 35)
    pdf.set_font('Arial', 'B', 11)
    pdf.cell(0, 6, "Bill To:", 0, 1)
    pdf.set_font('Arial', '', 11)
    pdf.cell(0, 6, str(client_name), 0, 1)
    pdf.ln(10)

    # --- SUMMARY BOX ---
    pdf.set_fill_color(240, 240, 240) # Light Grey
    pdf.rect(10, pdf.get_y(), 190, 25, 'F')
    
    pdf.set_y(pdf.get_y() + 5)
    pdf.set_font('Arial', 'B', 10)
    
    # Headers
    start_y = pdf.get_y()
    pdf.set_x(15)
    pdf.cell(40, 6, "Total Hours", 0, 0, 'C')
    pdf.cell(40, 6, "Expenses", 0, 0, 'C')
    pdf.cell(40, 6, "Travel Cost", 0, 0, 'C')
    pdf.cell(45, 6, "TOTAL DUE", 0, 1, 'C')
    
    # Values
    pdf.set_font('Arial', '', 12)
    pdf.set_x(15)
    pdf.cell(40, 8, f"{stats['hours']:.2f} h", 0, 0, 'C')
    pdf.cell(40, 8, f"${stats['expenses']:,.2f}", 0, 0, 'C')
    pdf.cell(40, 8, f"${stats['travel']:,.2f}", 0, 0, 'C')
    
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(45, 8, f"${stats['total_cost']:,.2f}", 0, 1, 'C')
    pdf.ln(15)

    # --- ITEMIZED ENTRIES TABLE ---
    pdf.set_font('Arial', 'B', 10)
    pdf.set_fill_color(50, 50, 50) # Dark header
    pdf.set_text_color(255, 255, 255)
    
    # Table Header
    pdf.cell(30, 8, "Date", 1, 0, 'C', 1)
    pdf.cell(25, 8, "Type", 1, 0, 'C', 1)
    pdf.cell(100, 8, "Description", 1, 0, 'L', 1)
    pdf.cell(35, 8, "Amount", 1, 1, 'R', 1)
    
    # Table Body
    pdf.set_font('Arial', '', 9)
    pdf.set_text_color(0, 0, 0)
    
    alternate = False
    if not entries_df.empty:
        for _, row in entries_df.iterrows():
            fill = 245 if alternate else 255
            pdf.set_fill_color(fill, fill, fill)
            
            # --- FIX: Robust Date Handling ---
            raw_date = str(row['date'])
            
            # Clean up the date string (remove time if present)
            if 'T' in raw_date:
                date_only = raw_date.split('T')[0]
            elif ' ' in raw_date:
                date_only = raw_date.split(' ')[0]
            else:
                date_only = raw_date
            
            # Attempt to reformat to DD.MM.YYYY, fallback to YYYY-MM-DD if it fails
            try:
                date_str = datetime.strptime(date_only, '%Y-%m-%d').strftime('%d.%m.%Y')
            except ValueError:
                date_str = date_only

            # Format Desc (truncate if too long)
            desc = str(row['description'])
            if len(desc) > 60: desc = desc[:57] + "..."
            
            # Format Value/Cost
            if row['type'] == 'Time':
                val_str = f"{row['value']}h"
                cost_str = f"${row['cost']:,.2f}"
            elif row['type'] == 'Travel':
                val_str = f"{row['value']}km"
                cost_str = f"${row['cost']:,.2f}"
            else:
                val_str = "-"
                cost_str = f"${row['cost']:,.2f}"

            # Render Row
            pdf.cell(30, 7, date_str, 1, 0, 'C', 1)
            pdf.cell(25, 7, row['type'], 1, 0, 'C', 1)
            pdf.cell(100, 7, f" {desc}", 1, 0, 'L', 1)
            pdf.cell(35, 7, cost_str, 1, 1, 'R', 1)
            
            alternate = not alternate
    else:
        pdf.cell(190, 10, "No entries found for this selection.", 1, 1, 'C')

    # Output as string/bytes
    return pdf.output(dest='S').encode('latin-1')