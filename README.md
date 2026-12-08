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

## How to run
```bash
pip install -r requirements.txt
streamlit run app.py
```
Run the notebook first if `data/hypertension_cleaned.csv` is missing.

## App sections
- **Data Overview:** population summary, US vs UK hypertension definition, data-quality decisions, summary statistics
- **Interactive Exploration:** distributions, prevalence by factor (optional split by gender), lifestyle risk count, two-factor heatmap
- **Key Findings & Limitations:** main findings compared with the user's filtered selection

## Important note
This application supports the exploration of **population-level patterns** for education and decision support. It is **not** a diagnostic or predictive tool for individual patients. Hypertension in this dataset follows the US ACC/AHA 130/80 definition, not the UK NICE diagnostic criteria.