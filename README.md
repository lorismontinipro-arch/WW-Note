# 📊 Financial Analysis Application with Streamlit

This is an interactive web application for analyzing financial data, featuring an integrated AI chatbot and multiple analytical dashboards.

---

## 📖 How to Use This App: A Step-by-Step Guide for Everyone

This guide is designed for non-technical users. You don't need any programming knowledge to use this application. Follow these steps to get started.

### Part 1: Starting the Application for the First Time

1.  **Find the `start_app.bat` file:** In the folder containing the application files, locate the file named `start_app.bat`. It has a gear icon.

2.  **Double-click to start:** Double-click on this file to launch the application.

3.  **What happens next (this is all normal):**
    *   A **black window** (called a terminal or console) will pop up. **This window is the engine of the application.** It needs to stay open as long as you are using the app. You can minimize it, but **do not close it**, or the application will stop.
    *   Your default web browser (like Chrome, Firefox, or Edge) should automatically open a new tab with the application. It might take a few seconds to load.
    *   If a new tab doesn't open, look at the black window. It will provide a link (URL) that you can copy and paste into your browser's address bar. It usually looks like this: `http://localhost:8501`.

### Part 2: Loading Your Data File

When the app opens, you will see a sidebar on the left. The first step is to load your data.

1.  **Prepare your data file:**
    *   Have your data file ready. The application works best with **CSV** and **Excel** files.
    *   For convenience, you can place your file inside the `Data test` folder, but it can be anywhere on your computer.

2.  **Load the file into the application:**
    *   On the sidebar, click the **"Choose a file"** button.
    *   Your computer's file explorer will open. Navigate to where you saved your data file, select it, and click "Open".
    *   After selecting the file, its name will appear in the sidebar. Now, click the blue **"Load data"** button.

3.  **Wait for the confirmation:**
    *   A progress bar will appear with the text "Loading in progress...". During this time, the application is reading your file and preparing it for analysis.
    *   When it's done, a success message will appear in the sidebar, for example: "✅ 2000 rows loaded.". This means your data is ready!

### Part 3: Navigating the Dashboards and Analyzing

The application is organized into several tabs at the top. Click on any tab to explore a different analysis.

*   **Automatic Analysis:** This is the main dashboard. It gives you a powerful overview by comparing different time periods (e.g., this year vs. last year). Simply select the periods you want to analyze from the dropdown menus and click the "Run analysis" button.
*   **Country Analysis:** This tab lets you zoom in on a single country. Select a country from the list to see a detailed breakdown of its financial performance.
*   **WW Dynamic:** This is a flexible tool for creating your own summary tables. You can filter by geographical zone, country, or business division, and then select three time periods to see how they compare side-by-side.
*   **Chatbot:** Ask questions about your data in simple language. For example, you can type "What is the total cost for France?" or "Compare sales between Germany and Italy". The AI will analyze the data and give you a direct answer.
*   **Clustering:** This advanced tool automatically groups countries that have similar financial profiles. It helps you discover hidden trends, like which markets are behaving similarly or which countries are outliers.
*   **Forecast:** This tool uses the historical data from your file to predict future costs and trends. It's useful for planning and budgeting.

### Part 4: How to Refresh with a New Data File

When you receive an updated data file and want to analyze it:

1.  **First, reset the application:** In the left sidebar, at the very bottom, click the **"🔄 Reset data"** button. This is a crucial step to clear out the old data and ensure your new analysis is accurate.
2.  **Load the new file:** After resetting, simply follow the steps in **Part 2** again to upload your new file.

### Part 5: Exporting Your Results

You can easily save and share your findings.

*   **Export to HTML:** In the "Automatic Analysis" tab, after you run an analysis, an **"Export to HTML"** button appears. Clicking this downloads a complete, self-contained report. This HTML file is like a mini-webpage that you can save, open in any browser (even offline), or send to colleagues via email.
*   **Download Tables:** Most tables shown in the application have a small download icon at the top-right. You can use this to save the table's data as a CSV file, which you can then open in Excel.

### Simple Troubleshooting

*   **The application doesn't start:**
    *   Make sure you are double-clicking the `start_app.bat` file.
    *   Check that the `start_app.bat` file is in the same main folder as the `app.py` file.
*   **Error when loading a file:**
    *   Ensure your file is a standard CSV or Excel file.
    *   Make sure the file is not currently open in another program (like Excel) while you are trying to upload it. Close it first, then try again.

---

## 🚀 For Technical Users: Installation and Details

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Install Dependencies
From the project's root directory, run the following command in your terminal:
```bash
pip install -r requirements.txt
```

### Run the Application
To start the application manually, run:
```bash
streamlit run app.py
```
The application will be available at: `http://localhost:8501`

## 📁 Project Structure

```
financial_analysis_app/
├── app.py                          # Main Streamlit application script
├── start_app.bat                   # Easy-start script for Windows users
├── requirements.txt                # List of Python dependencies
├── README.md                       # This documentation file
├── Data test/                      # Recommended folder for your data files
│   └── WW Test.csv                 # Example data file
└── utils/                          # Utility modules for the app
    ├── data_processing.py          # Functions for cleaning and preparing data
    └── visualizations.py           # Functions for creating charts and graphs
```

---

**Version**: 1.2.0  
**Last Updated**: October 2025
