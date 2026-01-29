# 📊 ProjectTracker

**A Simple Tool for Freelancers to Track Time, Costs, and Projects.**

ProjectTracker is a web-based application that helps you keep track of your work. You can log the hours you work, track travel distances and expenses, and generate professional PDF reports (invoices) for your clients.

---

## 🛠️ Installation Guide (For Beginners)

If you are new to coding, don't worry! Follow these steps to get the app running on your computer.

### 1. Install Python

This application is built with Python. You need to have Python installed on your computer.

* **Windows/Mac/Linux:** Download it from [python.org](https://www.python.org/downloads/).
* *Tip: During installation on Windows, make sure to check the box that says **"Add Python to PATH"**.*

### 2. Download the Project Files

Ensure you have all the project files in one folder on your computer. Your folder structure should look like this:

```text
ProjectTracker/
├── assets/
│   └── style.css
├── utils/
│   ├── analytics.py
│   ├── data_handler.py
│   └── pdf_generator.py
├── app.py
├── entries.json
├── projects.json
├── active_timer.json
└── requirements.txt

```

### 3. Open the Terminal

You need a "Terminal" (Mac) or "Command Prompt" (Windows) to tell the computer what to do.

* **Windows:** Press `Start`, type `cmd`, and hit Enter.
* **Mac:** Press `Cmd + Space`, type `Terminal`, and hit Enter.

### 4. Navigate to the Folder

You need to tell the terminal to look at your project folder.
Type `cd` (which means "change directory"), press **Space**, and then drag your `ProjectTracker` folder into the terminal window. It will paste the path for you.
It should look something like:

```bash
cd C:\Users\YourName\Documents\ProjectTracker

```

Press **Enter**.

### 5. Install Requirements

The app needs a few special tools (libraries) to work. Install them by typing this command and pressing Enter:

```bash
pip install -r requirements.txt

```

*Wait for the text to stop scrolling. If it says "Successfully installed...", you are ready!*

---

## 🚀 How to Run the App

Whenever you want to use the tool, open your terminal, navigate to the folder (Step 4 above), and type:

```bash
streamlit run app.py

```

A browser window should automatically open loading your new application! (If not, the terminal will show a link like `http://localhost:8501`—just copy and paste that into your browser).

---

## 📖 User Manual

### 1. 📂 Project Management (Start Here!)

Before you can track time, you need a project.

1. Go to the **Projects** tab in the sidebar.
2. Click **"➕ Create New Project"**.
3. Fill in the details:
* **Budget:** How much money is allowed for this project.
* **Hourly Rate:** How much you charge per hour (e.g., $100).
* **Travel Rate:** How much you charge per kilometer (e.g., $0.70).


4. Click **Create Project**.
5. *Optional:* Click the "Default" button on a project to make it the auto-selected choice for new entries.

### 2. ⏱️ Time Tracking

You can log work in two ways:

* **Live Timer:**
* Select your project and type a description.
* Click **▶️ Start Timer**. You can close the browser tab; the timer will keep running.
* When finished, come back and click **⏹️ STOP**. The cost is calculated automatically (`Hours x Hourly Rate`).


* **Manual Entry:**
* Switch to the "Manual Entry" tab.
* Select "Input Mode":
* **Duration:** Type "1:30" (1 hour 30 mins) or "1.5".
* **Start/End Time:** Pick specifically when you started and finished.


* Click **Log Entry**.



### 3. 💸 Expenses & Travel

* **Expenses:** Log fixed costs like software licenses, hardware, or meals.
* **Travel:** Enter the distance in kilometers. The app automatically calculates the cost based on the **Travel Rate** you set for that project.

### 4. 📊 Dashboard & Reports

This is where you see your progress.

* **Analytics:** See total hours and earnings.
* **Filters:**
* **Date Range:** Pick a start and end date to see work done in that period.
* **Project Filter:** Select one specific project to see only its data.


* **Invoices (PDF Export):**
1. Select a project from the dropdown list.
2. Click **Generate PDF**.
3. A professional summary will be created. Click **⬇️ Download PDF** to save it and send it to your client.



### 5. 📝 Data Manager

Made a mistake?

* Go to **Data Manager**.
* You can edit rows directly in the table (change dates, descriptions, or project IDs).
* **Important:** If you change the "Hours" manually here, the "Cost" will not update automatically. Click the **"🔄 Recalculate All Costs"** button to fix the math for all entries.
* Click **💾 Save Changes** to apply your edits permanently.

---

## ❓ Troubleshooting

**Q: The app won't start and says `ModuleNotFoundError`?**
A: You might have missed Step 5 in installation. Run `pip install -r requirements.txt` again.

**Q: I changed the hourly rate of a project, but old entries didn't change cost?**
A: Changing a project rate only affects *new* entries. To update old ones:

1. Go to **Data Manager**.
2. Click **"🔄 Recalculate All Costs"**. This will update every entry to match the *current* project rate.

**Q: The PDF export looks weird?**
A: Ensure you have filtered the dashboard correctly. If no data appears in the PDF, check if the date range on the dashboard covers the dates you logged your work.