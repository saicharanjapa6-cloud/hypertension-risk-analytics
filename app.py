"""
Hypertension Risk Explorer - CMP7005 PRAC1 (st20375062)

A population-level decision-support and educational tool for GPs and practice nurses.
It is NOT a diagnostic or predictive tool for individual patients.

Run with:  streamlit run app.py
"""

import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------------------------------------------------------------------
# Page set-up
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Hypertension Risk Explorer", page_icon="🩺", layout="wide")

DATA_PATH = "data/hypertension_cleaned.csv"

# CSV files do not store category order, so the logical order is re-applied here
CATEGORY_ORDERS = {
    "Age_Group": ["18–39", "40–49", "50–59", "60–69", "70+"],
    "Salt_Intake": ["Low", "Normal", "High", "Very High", "Unknown"],
    "Physical_Activity": ["Sedentary", "Light", "Moderate", "Active"],
    "Alcohol_Consumption": ["Occasional", "Moderate", "Heavy", "Unknown"],
    "Smoking_Status": ["Never", "Former", "Current"],
    "Stress_Level": ["Low", "Moderate", "High", "Very High", "Unknown"],
    "Sleep_Group": ["<6 h", "6–6.9 h", "7–8.9 h", "9+ h"],
    "BMI_Category": ["Underweight", "Healthy", "Overweight", "Obese"],
    "Waist_Risk": ["Low", "High", "Very high"],
    "Glucose_Category": ["Normal", "Impaired fasting glucose", "Diabetes range"],
    "Risk_Group": ["0", "1", "2", "3", "4+"],
    "Family_History_HTN": ["No", "Yes"],
    "Gender": ["Female", "Male"],
}

# Plain-English labels for clinical users (instead of column names)
FACTORS = {
    "Age group": "Age_Group",
    "Gender": "Gender",
    "Family history of hypertension": "Family_History_HTN",
    "Salt intake": "Salt_Intake",
    "Physical activity": "Physical_Activity",
    "Alcohol consumption": "Alcohol_Consumption",
    "Smoking status": "Smoking_Status",
    "Stress level": "Stress_Level",
    "Sleep duration": "Sleep_Group",
    "BMI category (NHS)": "BMI_Category",
    "Waist risk (NICE, sex-specific)": "Waist_Risk",
    "Fasting glucose category": "Glucose_Category",
    "Number of lifestyle risks": "Risk_Group",
}

# Numerical measures for the distribution view (blood-pressure readings are excluded because they define the outcome)
MEASURES = {
    "Age (years)": "Age",
    "BMI (kg/m²)": "BMI",
    "Waist circumference (cm)": "Waist_Circumference_cm",
    "Sleep (hours per night)": "Sleep_Hours",
    "Fasting glucose (mg/dL)": "Fasting_Glucose_mg_dL",
    "Cholesterol (mg/dL)": "Cholesterol_mg_dL",
    "Creatinine (mg/dL)": "Creatinine_mg_dL",
}

MIN_GROUP_SIZE = 30  # groups smaller than this are flagged as unreliable


# ---------------------------------------------------------------------------
# Data loading and helper functions
# ---------------------------------------------------------------------------
@st.cache_data
def load_data(path):
    """Load the cleaned dataset, add the two analysis groupings and restore category order."""
    df = pd.read_csv(path)
    df["Sleep_Group"] = pd.cut(df["Sleep_Hours"], bins=[0, 6, 7, 9, 24], right=False,
                               labels=CATEGORY_ORDERS["Sleep_Group"])
    df["Risk_Group"] = pd.cut(df["Lifestyle_Risk_Count"], bins=[-1, 0, 1, 2, 3, 6],
                              labels=CATEGORY_ORDERS["Risk_Group"])
    for col, order in CATEGORY_ORDERS.items():
        df[col] = pd.Categorical(df[col].astype(str), categories=order, ordered=True)
    return df


def prevalence_by(df, col):
    """Patients, hypertensive count and prevalence (%) for each group of a column."""
    table = (df.groupby(col, observed=True)["HTN_Flag"]
               .agg(Patients="count", Hypertensive="sum", Prevalence="mean")
               .reset_index())
    table["Prevalence (%)"] = (table.pop("Prevalence") * 100).round(1)
    return table


def prevalence_chart(table, col, label, overall):
    """Bar chart of prevalence by group, with patient numbers in the hover and an overall reference line."""
    fig = px.bar(table, x=col, y="Prevalence (%)", text="Prevalence (%)",
                 hover_data={"Patients": True, "Hypertensive": True},
                 color_discrete_sequence=["#4C72B0"],
                 labels={col: label})
    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig.add_hline(y=overall, line_dash="dash", line_color="grey",
                  annotation_text=f"Selected population: {overall:.1f}%",
                  annotation_position="top left")
    fig.update_layout(yaxis_range=[0, max(table["Prevalence (%)"].max() * 1.25, overall * 1.25, 10)],
                      margin=dict(t=30, b=10), height=420)
    return fig


# ---------------------------------------------------------------------------
# Load data and build the sidebar
# ---------------------------------------------------------------------------
try:
    data = load_data(DATA_PATH)
except FileNotFoundError:
    st.error(f"Could not find `{DATA_PATH}`. Run the notebook first to create the cleaned dataset.")
    st.stop()

st.sidebar.title("🩺 Hypertension Risk Explorer")
page = st.sidebar.radio("Section", ["Data Overview", "Interactive Exploration", "Key Findings & Limitations"])

st.sidebar.markdown("---")
st.sidebar.subheader("Population filters")
st.sidebar.caption("Filters apply to every chart and figure in the app.")

age_min, age_max = int(data["Age"].min()), int(data["Age"].max())
DEFAULT_FILTERS = {"age_filter": (age_min, age_max + 1),
                   "gender_filter": CATEGORY_ORDERS["Gender"],
                   "family_filter": ["No", "Yes"]}


def reset_filters():
    """Put every sidebar filter back to 'all patients'."""
    for key, value in DEFAULT_FILTERS.items():
        st.session_state[key] = value


for key, value in DEFAULT_FILTERS.items():
    st.session_state.setdefault(key, value)

age_range = st.sidebar.slider("Age range (years)", age_min, age_max + 1, key="age_filter")
genders = st.sidebar.multiselect("Gender", CATEGORY_ORDERS["Gender"], key="gender_filter")
family = st.sidebar.multiselect("Family history of hypertension", ["No", "Yes"], key="family_filter")
st.sidebar.button("↺ Reset filters", on_click=reset_filters, width="stretch")

filtered = data[
    data["Age"].between(age_range[0], age_range[1])
    & data["Gender"].isin(genders)
    & data["Family_History_HTN"].isin(family)
]

st.sidebar.markdown("---")
st.sidebar.metric("Patients selected", f"{len(filtered):,} of {len(data):,}")
st.sidebar.caption("⚠️ Educational, population-level tool. **Not** for diagnosing or predicting "
                   "hypertension in individual patients.")

if filtered.empty:
    st.warning("No patients match the selected filters. Please widen the age range, select "
               "at least one gender and family-history option, or press **Reset filters**.")
    if page != "Key Findings & Limitations":
        st.stop()

overall_prev = filtered["HTN_Flag"].mean() * 100 if not filtered.empty else 0.0


# ---------------------------------------------------------------------------
# Section 1: Data Overview
# ---------------------------------------------------------------------------
if page == "Data Overview":
    st.title("What is our patient population like?")
    st.info("This tool helps GPs and practice nurses explore **population-level patterns** of "
            "hypertension in the clinic's anonymised patient data. It is an educational and "
            "decision-support tool, **not** a diagnostic or predictive tool for individual patients.")

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Patients", f"{len(filtered):,}")
    c2.metric("Hypertension prevalence", f"{overall_prev:.1f}%")
    c3.metric("Age range", f"{filtered['Age'].min():.0f}–{filtered['Age'].max():.0f}")
    c4.metric("Female / Male", f"{(filtered['Gender'] == 'Female').mean() * 100:.0f}% / "
                                 f"{(filtered['Gender'] == 'Male').mean() * 100:.0f}%")
    c5.metric("Family history", f"{(filtered['Family_History_HTN'] == 'Yes').mean() * 100:.0f}%")

    st.warning("**Important — how hypertension is defined in this dataset.** Patients are labelled "
               "hypertensive if their blood pressure is ≥ 130/80 mmHg (US ACC/AHA definition). "
               "UK practice (NICE) diagnoses hypertension from ≥ 140/90 mmHg confirmed by home or "
               f"ambulatory monitoring. Under the UK threshold, prevalence in the selected population "
               f"would be **{filtered['HTN_UK_140_90'].mean() * 100:.1f}%** instead of **{overall_prev:.1f}%**. "
               "Figures here therefore describe *raised blood pressure*, not confirmed UK diagnoses.")

    left, right = st.columns(2)
    with left:
        st.subheader("Age profile of the population")
        age_counts = filtered["Age_Group"].value_counts().reindex(CATEGORY_ORDERS["Age_Group"]).fillna(0)
        fig = px.bar(x=age_counts.index, y=age_counts.values, text=age_counts.values,
                     labels={"x": "Age group", "y": "Patients"},
                     color_discrete_sequence=["#8DA0CB"])
        fig.update_traces(textposition="outside")
        fig.update_layout(height=380, margin=dict(t=20, b=10))
        st.plotly_chart(fig, width="stretch", key="age_chart")
    with right:
        st.subheader("Blood-pressure categories (ACC/AHA)")
        bp_order = ["Normal", "Elevated", "Stage 1 Hypertension", "Stage 2 Hypertension"]
        bp_counts = filtered["BP_Category"].value_counts().reindex(bp_order).fillna(0)
        bp_colours = {"Normal": "#66C2A5", "Elevated": "#FFD92F",
                      "Stage 1 Hypertension": "#FC8D62", "Stage 2 Hypertension": "#E31A1C"}
        fig = px.pie(names=bp_counts.index, values=bp_counts.values, hole=0.45,
                     color=bp_counts.index, color_discrete_map=bp_colours)
        fig.update_traces(sort=False, direction="clockwise")   # keep Normal -> Stage 2 order
        fig.update_layout(height=380, margin=dict(t=20, b=10))
        st.plotly_chart(fig, width="stretch", key="bp_chart")
        st.caption("Stage 1 and Stage 2 count as hypertensive in this dataset. "
                   "Only Stage 2 meets the UK 140/90 threshold.")

    with st.expander("Data quality and preparation — what was done and why it matters"):
        st.markdown(
            "- **5,000 patients, no duplicates.** All records were kept.\n"
            "- **Alcohol was missing for 27% of patients.** These are shown as **'Unknown'** rather "
            "than guessed or removed, because missingness was more common in non-hypertensive patients.\n"
            "- **Small gaps (1–4%)** in waist, sleep, glucose, cholesterol and creatinine were filled with "
            "the median (waist by gender). This has a negligible effect on the overall patterns.\n"
            "- **No outliers were removed**, as extreme values were clinically plausible.\n"
            "- **Blood-pressure readings define the outcome**, so they are not shown as risk factors.\n"
            "- **Groupings use clinical thresholds**: NHS BMI bands, NICE sex-specific waist thresholds "
            "and NICE fasting-glucose levels. No ethnicity data were available, so ethnicity-specific "
            "thresholds could not be applied."
        )

    with st.expander("Summary statistics for the selected patients"):
        st.caption("Numerical measures in their original clinical units (no scaling applied).")
        summary = filtered[list(MEASURES.values())].describe().T.round(2)
        summary.index = list(MEASURES.keys())
        summary = summary.rename(columns={"count": "Patients", "mean": "Mean", "std": "Std dev",
                                          "min": "Min", "25%": "25th pct", "50%": "Median",
                                          "75%": "75th pct", "max": "Max"})
        st.dataframe(summary, width="stretch")
        st.markdown(f"**Dataset structure:** {data.shape[0]:,} patients × 18 original variables "
                    "(9 numerical, 9 categorical), plus derived groupings such as age group, "
                    "BMI category, waist risk and lifestyle risk count.")

    with st.expander("Preview the data"):
        rows = st.selectbox("Rows to show", [5, 10, 20, 50], index=1)
        st.dataframe(filtered.head(rows), width="stretch")


# ---------------------------------------------------------------------------
# Section 2: Interactive Exploration
# ---------------------------------------------------------------------------
elif page == "Interactive Exploration":
    st.title("Explore hypertension patterns")
    st.caption(f"Showing **{len(filtered):,}** patients from the sidebar filters. "
               f"Overall prevalence in this selection: **{overall_prev:.1f}%**.")

    tab0, tab1, tab2, tab3 = st.tabs(["📊 Distributions", "🔍 Compare one factor",
                                      "📈 Combined lifestyle risk", "🔀 Two factors together"])

    # --- Tab 0: distribution of one numerical measure (univariate, split by outcome) --
    with tab0:
        st.markdown("Choose a measure to see how its values are spread in patients **with** and "
                    "**without** hypertension.")
        m_label = st.selectbox("Measure", list(MEASURES.keys()), index=2)
        m_col = MEASURES[m_label]
        chart_type = st.radio("Chart type", ["Histogram", "Box plot"], horizontal=True)
        colours = {"No": "#4C72B0", "Yes": "#C44E52"}
        if chart_type == "Histogram":
            fig = px.histogram(filtered, x=m_col, color="Hypertension", barmode="overlay",
                               histnorm="percent", opacity=0.6, nbins=40,
                               color_discrete_map=colours, category_orders={"Hypertension": ["No", "Yes"]},
                               labels={m_col: m_label})
            fig.update_layout(yaxis_title="% of patients in each group")
        else:
            fig = px.box(filtered, x="Hypertension", y=m_col, color="Hypertension",
                         color_discrete_map=colours, category_orders={"Hypertension": ["No", "Yes"]},
                         labels={m_col: m_label})
        fig.update_layout(height=420, margin=dict(t=20, b=10))
        st.plotly_chart(fig, width="stretch", key="dist_chart")

        medians = filtered.groupby("Hypertension")[m_col].median()
        dp = 2 if filtered[m_col].median() < 10 else 1   # creatinine needs two decimal places
        if {"No", "Yes"}.issubset(medians.index):
            st.markdown(f"**In this selection**, the median {m_label.split(' (')[0].lower()} is "
                        f"**{medians['Yes']:.{dp}f}** in hypertensive patients and **{medians['No']:.{dp}f}** "
                        "in non-hypertensive patients.")
        else:
            st.info("The current selection contains only one hypertension group, so no comparison is possible.")
        st.caption("Histograms show the % within each group, so groups of different sizes can be compared "
                   "fairly. The groups overlap substantially: a single value cannot identify an individual's risk.")

    # --- Tab 1: one factor at a time -------------------------------------------------
    with tab1:
        st.markdown("Choose a factor to see how hypertension prevalence differs between its groups.")
        label = st.selectbox("Factor", list(FACTORS.keys()), index=3)
        col = FACTORS[label]
        table = prevalence_by(filtered, col)

        split = st.checkbox("Split by gender", value=False,
                            disabled=(col == "Gender"),
                            help="Show men and women side by side to see whether the pattern differs.")
        if split and col != "Gender":
            by_gender = (filtered.groupby([col, "Gender"], observed=True)["HTN_Flag"]
                         .agg(Patients="count", Prevalence="mean").reset_index())
            by_gender["Prevalence (%)"] = (by_gender.pop("Prevalence") * 100).round(1)
            fig = px.bar(by_gender, x=col, y="Prevalence (%)", color="Gender", barmode="group",
                         text="Prevalence (%)", hover_data={"Patients": True},
                         color_discrete_map={"Female": "#66C2A5", "Male": "#FC8D62"},
                         category_orders={"Gender": ["Female", "Male"]}, labels={col: label})
            fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
            fig.add_hline(y=overall_prev, line_dash="dash", line_color="grey",
                          annotation_text=f"Selected population: {overall_prev:.1f}%",
                          annotation_position="top left")
            fig.update_layout(yaxis_range=[0, max(by_gender["Prevalence (%)"].max() * 1.25, 10)],
                              margin=dict(t=30, b=10), height=420)
            st.plotly_chart(fig, width="stretch", key="factor_gender_chart")
        else:
            st.plotly_chart(prevalence_chart(table, col, label, overall_prev), width="stretch", key="factor_chart")

        if len(table) >= 2:
            high, low = table.loc[table["Prevalence (%)"].idxmax()], table.loc[table["Prevalence (%)"].idxmin()]
            st.markdown(f"**In this selection**, prevalence is highest for **{high[col]}** "
                        f"({high['Prevalence (%)']:.1f}%, {int(high['Patients'])} patients) and lowest for "
                        f"**{low[col]}** ({low['Prevalence (%)']:.1f}%, {int(low['Patients'])} patients) — "
                        f"a gap of **{high['Prevalence (%)'] - low['Prevalence (%)']:.1f} percentage points**.")
        small = table[table["Patients"] < MIN_GROUP_SIZE]
        if not small.empty:
            st.warning("Some groups have fewer than 30 patients, so their percentages are unreliable: "
                       + ", ".join(f"{g} (n={n})" for g, n in zip(small[col], small["Patients"])))
        if col == "Smoking_Status":
            st.info("Note: former smokers are on average older than current smokers, which inflates "
                    "their prevalence. Try narrowing the age range to compare like with like.")
        with st.expander("Show the numbers"):
            st.dataframe(table, width="stretch", hide_index=True)

    # --- Tab 2: lifestyle risk count -------------------------------------------------
    with tab2:
        st.markdown("Each patient is counted for six modifiable risks: **high/very high salt, sedentary "
                    "activity, heavy alcohol, current smoking, high/very high stress and sleep under 6 hours**.")
        table = prevalence_by(filtered, "Risk_Group")
        st.plotly_chart(prevalence_chart(table, "Risk_Group", "Number of lifestyle risks", overall_prev),
                        width="stretch", key="risk_chart")
        if len(table) >= 2:
            first, last = table.iloc[0], table.iloc[-1]
            st.markdown(f"Prevalence rises from **{first['Prevalence (%)']:.1f}%** with "
                        f"{first['Risk_Group']} risks to **{last['Prevalence (%)']:.1f}%** with "
                        f"{last['Risk_Group']} risks in this selection.")
        st.success("**Clinical takeaway:** across the whole clinic, each extra lifestyle risk is linked to "
                   "roughly 10–13 percentage points higher prevalence, at every age. A quick count of these "
                   "risks can help prioritise patients for blood-pressure checks and lifestyle support.")

    # --- Tab 3: heatmap of two factors -----------------------------------------------
    with tab3:
        st.markdown("Pick two factors to see how they combine. Each cell shows prevalence (%) and the "
                    "number of patients.")
        c1, c2 = st.columns(2)
        row_label = c1.selectbox("Rows", list(FACTORS.keys()), index=0)
        col_label = c2.selectbox("Columns", list(FACTORS.keys()), index=12)
        if row_label == col_label:
            st.info("Please choose two different factors.")
        else:
            r, c = FACTORS[row_label], FACTORS[col_label]
            prev = pd.crosstab(filtered[r], filtered[c], values=filtered["HTN_Flag"], aggfunc="mean") * 100
            counts = pd.crosstab(filtered[r], filtered[c])
            text = prev.round(1).astype(str) + "%<br>(n=" + counts.astype(str) + ")"
            text = text.where(counts > 0, "")
            fig = px.imshow(prev.round(1), color_continuous_scale="Reds", zmin=0, zmax=100, aspect="auto",
                            labels=dict(x=col_label, y=row_label, color="Prevalence (%)"))
            fig.update_traces(text=text.values, texttemplate="%{text}", hovertemplate=
                              f"{row_label}: %{{y}}<br>{col_label}: %{{x}}<br>Prevalence: %{{z:.1f}}%<extra></extra>")
            fig.update_layout(height=480, margin=dict(t=20, b=10))
            st.plotly_chart(fig, width="stretch", key="heatmap_chart")
            st.caption("Cells with few patients (small n) are unreliable and should not be over-interpreted.")


# ---------------------------------------------------------------------------
# Section 3: Key findings and limitations
# ---------------------------------------------------------------------------
else:
    st.title("Key findings and limitations")
    st.caption("The five findings below summarise the **whole clinic population**. "
               "The table underneath compares them with the patients currently selected in the sidebar.")

    st.markdown(
        "1. **Lifestyle risks accumulate.** Prevalence rises from **16.1%** with no modifiable risks to "
        "**62.4%** with four or more, at every age and under the UK definition.\n"
        "2. **Age is the strongest single factor** — from **16.8%** at 18–39 to **62.6%** at 70+. "
        "Men have higher prevalence than women at every age.\n"
        "3. **Salt and physical activity** are the leading modifiable factors (very high salt **53.9%** vs "
        "low **18.3%**; sedentary **49.3%** vs active **18.9%**).\n"
        "4. **Family history** raises prevalence at every age (**44.3%** vs **29.9%**).\n"
        "5. **Waist circumference** separates risk among overweight and obese patients, but did not reveal "
        "hidden risk in patients with a healthy BMI."
    )

    # Compare each key finding for the whole clinic with the patients currently selected in the sidebar
    st.subheader("How do these findings look in your current selection?")
    st.caption(f"Whole clinic: {len(data):,} patients. Your selection: {len(filtered):,} patients "
               "(change the sidebar filters to update this table).")

    def prev_for(df, col, group):
        """Prevalence (%) and patient count for one group, or 'n/a' if the group is too small."""
        subset = df[df[col] == group]
        if len(subset) < MIN_GROUP_SIZE:
            return f"n/a (n={len(subset)})"
        return f"{subset['HTN_Flag'].mean() * 100:.1f}% (n={len(subset):,})"

    comparisons = [
        ("Lifestyle risks", "Risk_Group", "0", "4+"),
        ("Age group", "Age_Group", "18–39", "70+"),
        ("Salt intake", "Salt_Intake", "Low", "Very High"),
        ("Physical activity", "Physical_Activity", "Active", "Sedentary"),
        ("Family history", "Family_History_HTN", "No", "Yes"),
    ]
    rows = []
    for finding, col, low_group, high_group in comparisons:
        rows.append({
            "Finding": finding,
            "Comparison": f"{low_group} vs {high_group}",
            "Whole clinic: lower group": prev_for(data, col, low_group),
            "Whole clinic: higher group": prev_for(data, col, high_group),
            "Your selection: lower group": prev_for(filtered, col, low_group),
            "Your selection: higher group": prev_for(filtered, col, high_group),
        })
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    st.caption("'n/a' means fewer than 30 patients in that group for the current selection, "
               "so a percentage would be unreliable.")

    st.subheader("Limitations — please read before using these figures")
    st.markdown(
        "- Hypertension is defined by the **US 130/80 threshold from a single reading**, not a confirmed "
        "UK diagnosis (≥ 140/90 with out-of-office monitoring).\n"
        "- The data are **cross-sectional**, so they show associations, not causes.\n"
        "- Lifestyle data are **self-reported**, and ethnicity and medication are not recorded.\n"
        "- Comparisons are **unadjusted**: factors overlap (e.g. age), so one factor's pattern may partly "
        "reflect another.\n"
        "- This tool describes **groups of patients**. It must not be used to assess, diagnose or predict "
        "hypertension for an individual."
    )


# ---------------------------------------------------------------------------
# Footer (all pages)
# ---------------------------------------------------------------------------
st.markdown("---")
st.caption("Data: anonymised clinic dataset of 5,000 patients (CMP7005 PRAC1). Analysis and app by "
           "Sai Charan Japa (st20375062). Thresholds: ACC/AHA (2017), NICE NG136 (2019), NHS BMI bands, "
           "NICE waist and fasting-glucose levels. For education and population-level decision support only.")
