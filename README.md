# Hypertension Risk Analytics and Decision-Support Application

**Module:** CMP7005 Programming for Data Analysis (Cardiff Metropolitan University)

**Student:** Sai Charan Japa (st20375062)

## Project purpose
To identify the demographic, lifestyle and clinical characteristics associated with hypertension in a primary care clinic's patient population (5,000 anonymised patients), and to provide an interactive tool that helps GPs and practice nurses understand risk patterns and recognise which patient groups may benefit from earlier blood-pressure checks and lifestyle support.

## Repository structure
| Folder/file | Description |
|---|---|
| `data/hypertension_dataset_5000.csv` | Raw dataset |
| `data/hypertension_cleaned.csv` | Cleaned, feature-engineered dataset exported from the notebook (used by the app) |
| `notebook/st20375062_CMP7005_PRAC1.ipynb` | Analysis notebook: research questions, data understanding, preprocessing, EDA and conclusion |
| `app.py` | Streamlit decision-support application |
| `requirements.txt` | Python libraries needed |

## Requirements
- Python 3.10 or later
- Libraries listed in `requirements.txt` (streamlit, pandas, plotly, scipy, matplotlib, seaborn)

Install them from the main project folder:
```bash
pip install -r requirements.txt
```

## How to view or run the notebook
- **View only:** open `notebook/st20375062_CMP7005_PRAC1.ipynb` on GitHub. All outputs and charts are saved in the file.
- **Run:** open it in Jupyter, VS Code or Google Colab and select **Run All**. The notebook reads the raw data from `../data/` and saves `data/hypertension_cleaned.csv`, which the app uses.

## How to run the app
From the **main project folder** (the folder containing `app.py`):
```bash
streamlit run app.py
```
The app opens at `http://localhost:8501`. If `data/hypertension_cleaned.csv` is missing, run the notebook first.

**In GitHub Codespaces**, use:
```bash
streamlit run app.py --server.enableCORS false --server.enableXsrfProtection false
```
Then open the app from the **Ports** tab (port 8501, globe icon). `localhost:8501` only works inside the Codespace itself.

## App sections
- **Data Overview:** population summary, US vs UK hypertension definition, data-quality decisions, summary statistics and data preview
- **Interactive Exploration:** distributions of clinical measures, prevalence by factor (optional split by gender), lifestyle risk count, two-factor heatmap
- **Key Findings & Limitations:** main findings compared with the user's filtered selection

Sidebar filters (age, gender, family history) update every chart, and **Reset filters** restores the full population.

## Important note
This application supports the exploration of **population-level patterns** for education and decision support. It is **not** a diagnostic or predictive tool for individual patients. Hypertension in this dataset follows the US ACC/AHA 130/80 definition, not the UK NICE diagnostic criteria (≥ 140/90 mmHg confirmed by out-of-office monitoring).
