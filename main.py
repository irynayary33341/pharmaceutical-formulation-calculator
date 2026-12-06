import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import re

from io import BytesIO
excel_buffer = BytesIO()
png_buffer = BytesIO()

from scipy.stats import pearsonr, spearmanr

st.title("Pharma R&D Toolkit")



st.warning(
    "**Data Confidentiality Notice:** "
    "The public version of this application is hosted on "
    "Streamlit Community Cloud. Do not enter or upload "
    "confidential, proprietary, or sensitive pharmaceutical "
    "R&D data when using the public version. "
    "For confidential data, use a locally deployed version "
    "in accordance with your organization's information "
    "security policies."
)


with st.expander("How to run the application locally"):
    st.markdown("""
    To process confidential data, use a local installation
    of the application, subject to your organization's
    information security requirements.

    1. Download the application source code.
    2. Install the required dependencies:
       ```bash
       pip install -r requirements.txt
       ```
    3. Start the application:
       ```bash
       streamlit run app.py
       ```
    4. Open http://localhost:8501 in your browser.

    Replace `app.py` with the actual application filename.
    """)




mode_anal = st.radio(
    "Select section",['Formulation Calculations', 'Data Analysis'])

if mode_anal == 'Formulation Calculations':
    mode = st.radio("Select option",
    ["Liquid Dosage Forms", "Solid Dosage Forms", "Batch Size Calculator", "API & Filler Correction"])
    if mode == "Liquid Dosage Forms":
        ml_per_unit = st.number_input("Enter the fill volume per unit (ml):", min_value=0.1, value=1.0, step=0.01, key="ml_per_unit")
    
        number_of_units = st.number_input("Enter the number of units:", min_value= 1.0, value=100.0, step= 1.0, key="number_of_units")
    
        total_volume_weight = (ml_per_unit * number_of_units)
        st.write("Total solution volume:", total_volume_weight, "ml")

        total_ml_sol = st.number_input("Enter the API concentration (mg/mL):", min_value=0.1, value=0.5, step=0.1, key="total_weight_sol")

        weight_api_un = total_ml_sol * ml_per_unit
        st.write("Total API mass per unit (mg):", weight_api_un, "mg")
    
        batch_weight_API = (total_ml_sol * ml_per_unit * number_of_units)/1000
        st.write("Total API mass per batch:", batch_weight_API, "g")


    elif mode == "Solid Dosage Forms":
        total_weight = st.number_input("Enter the unit weight (mg):", min_value=1, value=500, step=1, key="total_weight")
        total_batch_kg = st.number_input("Enter the number of units:", min_value=1, value=1000, step=1, key="batch_size")
        batch_weight = (total_weight * total_batch_kg)/1000000
        st.write("Batch weight:", batch_weight, "kg")
    elif mode == "Batch Size Calculator":
        mode_calc = st.radio(
        "Calculation",
        ["mg", "% w/w", "mg/ml", "Binder Solution Preparation (% w/w)"])
        if mode_calc == "% w/w":
            total_weight = st.number_input("Enter the unit weight (mg):", min_value=1, value=100, step=1, key="total_weight_percent")
            total_batch_kg = st.number_input("Enter the desired batch weight (kg):", min_value=0.01, value=1.0, step=0.1, key="total_batch_kg")

            def update_formulation():
                changes = st.session_state["formulation_editor"]

                df = st.session_state["formulation"].copy()

                for row_index in sorted(changes["deleted_rows"], reverse=True):
                    df = df.drop(df.index[row_index])

                df = df.reset_index(drop=True)

                for row_index, values in changes["edited_rows"].items():
                    for column, value in values.items():
                        if column in ["Type", "%"] and row_index < len(df):
                            df.loc[row_index, column] = value

                for new_row in changes["added_rows"]:
                    df.loc[len(df)] = {
                        "Type": new_row.get("Type"),
                        "mg": None,
                        "%": new_row.get("%"),
                        "Batch weight": None}

                df["%"] = pd.to_numeric(df  ["%"], errors="coerce")
                df["Batch weight"] = (
                df["%"] * st.session_state["total_batch_kg"] / 100)
                df["mg"] = (df["%"] * st.session_state  ["total_weight_percent"]/100
                )
                st.session_state["formulation"] = df

            if "formulation" not in st.session_state:
                st.session_state["formulation"] = pd.DataFrame(
                    columns=["Type","mg","%","Batch weight"])
                
            edited_formulation = st.data_editor(st.session_state["formulation"],
                on_change=update_formulation,
                key="formulation_editor",
                num_rows="dynamic",
                disabled=["mg", "Batch weight"],
                column_config={ "mg": st.column_config.NumberColumn(
                "mg",
                min_value=0.0,
                step=0.01,
                format="%.2f"),
                "%": st.column_config.  NumberColumn(
                "%",
                min_value=0.0,
                max_value=100.0,
                step=0.01,
                format="%.2f"),
                "Batch weight": st.column_config.NumberColumn(
                "Batch weight",
                min_value=0.0000,
                step=0.0001,
                format="%.4f"),
                "Type": st.column_config.SelectboxColumn(
                "Type",
                options=["API", "Excipient"])})
    
            calc_percent = edited_formulation  ["%"].sum()
            if calc_percent == 0:
                st.info("Enter the formulation components.")
            elif abs(calc_percent - 100) > 0.01:
                st.error("incorect value")
            else:
                st.write("Total %:", calc_percent)
            edited_formulation["Batch weight"] = (edited_formulation["%"] * (total_batch_kg))/100


        elif mode_calc == "mg":
            total_weight = st.number_input("Enter the unit weight (mg):", min_value=1, value=100, step=1, key="total_weight_percent")
            total_batch_kg = st.number_input("Enter the desired batch weight (kg):", min_value=0.01, value=1.0, step=0.1, key="total_batch_kg")

            def update_formulation():
                changes = st.session_state["formulation_editor"]

                df = st.session_state["formulation"].copy()

                for row_index in sorted(changes["deleted_rows"], reverse=True):
                    df = df.drop(df.index[row_index])

                df = df.reset_index(drop=True)

                for row_index, values in changes["edited_rows"].items():
                    for column, value in values.items():
                        if column in ["Type", "mg"] and row_index < len(df):
                            df.loc[row_index, column] = value

                for new_row in changes["added_rows"]:
                    df.loc[len(df)] = {
                        "Type": new_row.get("Type"),
                        "%": None,
                        "mg": new_row.get("mg"),
                        "Batch weight": None}

                df["mg"] = pd.to_numeric(df ["mg"], errors="coerce")

                df["%"] = (
                    (df["mg"] * 100)/st.session_state["total_weight_percent"])
            
                df["Batch weight"] = (
                df["%"] * st.session_state["total_batch_kg"] / 100)
            
                st.session_state["formulation"] = df

            if "formulation" not in st.session_state:
                st.session_state["formulation"] = pd.DataFrame(
                columns=["Type","mg","%","Batch weight"])
            edited_formulation = st.data_editor(st.session_state["formulation"],
            on_change=update_formulation,
            key="formulation_editor",
            num_rows="dynamic",
            disabled=["%", "Batch weight"],
            column_config={ "mg": st.column_config.NumberColumn(
                "mg",
                min_value=0.0,
                step=0.01,
                format="%.2f"),
                "%": st.column_config.NumberColumn(
                "%",
                min_value=0.0,
                max_value=100.0,
                step=0.01,
                format="%.2f"),
                "Batch weight": st.column_config.NumberColumn(
                "Batch weight",
                min_value=0.0000,
                step=0.0001,
                format="%.4f"),
                "Type": st.column_config.SelectboxColumn(
                "Type",
                options=["API", "Excipient"])})
    
            calc_percent = edited_formulation["%"].sum()
            if calc_percent == 0:
                st.info("Enter the formulation components.")
            elif abs(calc_percent - 100) > 0.01:
                st.error("incorect value")
            else:
                st.write("Total %:", calc_percent)

            edited_formulation["Batch weight"] = (edited_formulation["%"] * (total_batch_kg))/100

            calc_mg = edited_formulation["mg"].sum()
            if calc_mg > total_weight:
                st.error("incorect value")
            else:
                st.write("Total mg:", calc_mg)
    
        elif mode_calc == "mg/ml":
            total_volume = st.number_input("Enter the unit volume (ml):", min_value= 0.1, value=1.0, step=0.1, key="total_volume")
            total_batch_l = st.number_input("Enter the desired batch volume (L):", min_value=0.01, value=1.0, step=0.1, key="total_batch_l")

            def update_formulation():
                changes = st.session_state["formulation_editor_ml"]

                df = st.session_state["formulation_ml"].copy()

                for row_index in sorted(changes["deleted_rows"], reverse=True):
                    df = df.drop(df.index[row_index])

                df = df.reset_index(drop=True)

                for row_index, values in changes["edited_rows"].items():
                    for column, value in values.items():
                        if column in ["Type", "mg/ml"] and row_index < len(df):
                            df.loc[row_index, column] = value

                for new_row in changes["added_rows"]:
                    df.loc[len(df)] = {
                        "Type": new_row.get("Type"),
                        "mg/unit": None,
                        "% w/v": None,
                        "mg/ml": "mg/ml",
                        "Batch weight (g)": None}

                df["mg/ml"] = pd.to_numeric(df["mg/ml"], errors="coerce")

                df["mg/unit"] = (df["mg/ml"] * st.session_state["total_volume"])

                df["% w/v"] = (
                (df["mg/ml"] / 10)
            )
                df["Batch weight (g)"] = ( df["mg/ml"] * st.session_state["total_batch_l"])
                st.session_state["formulation_ml"] = df

            if "formulation_ml" not in st.session_state:
                st.session_state["formulation_ml"] = pd.DataFrame(
                columns=["Type","mg/unit", "mg/ml","% w/v","Batch weight (g)"])
            if "mg/unit" not in st.session_state["formulation_ml"].columns:
                st.session_state["formulation_ml"]["mg/unit"] = None

            edited_formulation = st.data_editor(st.session_state["formulation_ml"],
            on_change=update_formulation,
            key="formulation_editor_ml",
            num_rows="dynamic",
            disabled=["mg/unit", "% w/v", "Batch weight (g)"],
            column_config={ "mg/ml": st.    column_config.NumberColumn(
                "mg/ml",
                min_value=0.0,
                step=0.01,
                format="%.2f"
                ),
                "mg/unit": st.column_config.NumberColumn( "mg/unit",
                min_value=0.0,
                step=0.01,
                format="%.2f"),

                "% w/v": st.column_config.NumberColumn(
                "% w/v",
                min_value=0.0,
                max_value=100.0,
                step=0.01,
                format="%.2f"
                ),
                "Batch weight (g)": st.column_config.NumberColumn(
                "Batch weight (g)",
                min_value=0.0000,
                step=0.0001,
                format="%.4f"
                ),
                "Type": st.column_config.SelectboxColumn(
                "Type",
                options=["API", "Excipient"])
                }
            )
    
            calc_percent = edited_formulation["% w/v"].sum()
            if calc_percent == 0:
                st.info("Enter the formulation components.")

            edited_formulation["Batch weight (g)"] = (edited_formulation["mg/ml"] * (total_batch_l))

            edited_formulation["mg/unit"] = (edited_formulation["mg/ml"] * total_volume)

        if mode_calc in ["mg", "% w/w", "mg/ml"]:
            export_formulation = edited_formulation.copy()

            if mode_calc == "mg/ml":
                export_formulation = export_formulation.dropna(subset=["mg/ml"], how="all")
                valid_total = not export_formulation.empty
            else:
                export_formulation = export_formulation.dropna(subset=["mg", "%", "Batch weight"], how="all")
                valid_total = (
                    not export_formulation.empty
                    and abs(export_formulation["%"].sum() - 100) <= 0.01)

            
            csv_data = export_formulation.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                label="Download Formulation (CSV)",
                data=csv_data,
                file_name="formulation.csv",
                mime="text/csv",
                disabled=not valid_total)

            excel_buffer = BytesIO()
            with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
                export_formulation.to_excel(writer, sheet_name="Formulation", index=False)

            st.download_button(
                label="Download Formulation (Excel)",
                data=excel_buffer.getvalue(),
                file_name="formulation.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                disabled=not valid_total)

        if mode_calc == "Binder Solution Preparation (% w/w)":
            concentration = st.number_input("Enter the desired concantration (%) of solution:", min_value=0.001, max_value=100.000, value=None, key="concentration_input", disabled = st.session_state.get("solute_mass_input") is not None)
        
            mass_of_sol= st.number_input("Enter the desired solution mass (g):", min_value=1.0)
        
            solute_mass=st.number_input("Enter the substance mass (g):",min_value=0.01,  value=None, disabled=(concentration is not None), key="solute_mass_input")

            if solute_mass is None and concentration is not None:
                solute_mass= (concentration * mass_of_sol)/100
                st.write(f"Required amount of substance (g): {solute_mass:.3f}")
            elif concentration is None and solute_mass is not None:
                if solute_mass > mass_of_sol:
                    st.error("incorect value")
                else:
                    concentration = (solute_mass * 100)/mass_of_sol
                    st.write(f"Concentraion of solution (%): {concentration:.3f}")
        
            if solute_mass is not None and solute_mass < mass_of_sol:
                solvent_mass = mass_of_sol - solute_mass
                st.write(f"Required amount of solvent (g): {solvent_mass:.3f}")
    
        
    elif mode == "API & Filler Correction":
        def salt_factor_input(key):
            """Salt-to-base conversion factor. Returns 1.0 if not used."""
            use_salt = st.checkbox(
                "API is used as a salt (dose declared as base)",
                key=f"{key}_use_salt",
            )
            if not use_salt:
                return 1.0

            col_salt, col_base = st.columns(2)
            mw_salt = col_salt.number_input(
                "MW of salt (g/mol):", min_value=0.01, value=None,
                step=0.01, format="%.2f", key=f"{key}_mw_salt",
            )
            mw_base = col_base.number_input(
                "MW of base (g/mol):", min_value=0.01, value=None,
                step=0.01, format="%.2f", key=f"{key}_mw_base",
            )
            if mw_salt is None or mw_base is None:
                st.info("Enter both molecular weights to apply the salt/base factor.")
                return 1.0
            if mw_salt < mw_base:
                st.warning("MW of salt is usually greater than MW of base. Check the values.")

            factor = mw_salt / mw_base
            st.write(f"Salt/base conversion factor: {factor:.4f}")
            return factor
        
        mode_of_prep = st.radio("Select form", ["Liquid Dosage Forms", "Solid Dosage Forms", "Active Constituent Content Adjustment"])
        if mode_of_prep == "Solid Dosage Forms": 
            total_API_kg = st.number_input("Enter the initial API weight (kg):", min_value=0.01, value=1.0, step=0.1, key="total_API_kg")

            salt_factor = salt_factor_input("solid")

            assay = st.number_input("Assay (%):", min_value=0.01, max_value=115.0, value=90.0)
            moisture = st.number_input(
                "Moisture (%):",
                min_value=0.0,
                max_value=99.99,
                value=1.5)
            assay_corrected = min(assay, 100)
            if assay > 100:
                st.warning("Assay exceeds 100%. The calculation uses 100%.")
            dry_basis = (total_API_kg * salt_factor * 100 * 100) / (assay_corrected * (100 - moisture))
            st.write(f"API mass to weigh (kg): {dry_basis:.4f}")
            filler_initial = st.number_input("Enter the initial filler weight (kg):", min_value=0.01, value=1.0, step=0.1, key="filler_initial")
            difference_API = dry_basis - total_API_kg
            filler_mass_adjustment = filler_initial - difference_API
            
            st.latex(r"""
                m_{\mathrm{API}} =
                \frac{m_{\mathrm{theoretical}} \times 100 \times 100}
                {A \times (100-W)}
            """)

            if filler_mass_adjustment < 0:
                st.error("Adjusted filler mass is negative: the API correction exceeds the filler amount.")
            st.write(f"Adjusted Filler Mass (kg): {filler_mass_adjustment:.4f}")

        elif mode_of_prep == "Liquid Dosage Forms":
            concentration = st.number_input("API concentration, as base (mg/mL):", min_value=0.0001, value=1.0, step=0.0001, key="total_API")
            salt_factor = salt_factor_input("liquid")

            assay = st.number_input("Assay (%):", min_value=0.01, max_value=115.0, value=90.0)

            assay_corrected = min(assay, 100)

            volume = st.number_input("Enter the initial volume (ml):", min_value=0.0001, value=1.0, step=0.0001, key="total_ml")

            assay_basis = st.selectbox(
                "Assay calculation basis:",
                ["Anhydrous basis", "As-is basis"]
            )

            if assay_basis == "Anhydrous basis":
                correction_percent = st.number_input(
                    "Water content (%):",
                    min_value=0.0,
                    max_value=99.99,
                    value=1.5,
                    key="api_water"
                )
                st.latex(r"""
                m_{\mathrm{API}} =
                \frac{m_{\mathrm{theoretical}} \times 100 \times 100}
                {A \times (100-W)}
                """)
            else:
                correction_percent = 0.0
                st.latex(r"""
                m_{\mathrm{API}} =
                \frac{m_{\mathrm{theoretical}} \times 100}{A}
                """)

            # Theoretical API mass as base (g)
            total_API_conc = concentration * volume / 1000

            # Salt form mass (g)
            salt_mass = total_API_conc * salt_factor

            # Assay correction
            corrected_API_mass = salt_mass * 100 / assay

            # Water content / LOD correction
            if assay_basis != "As-is basis":
                corrected_API_mass *= 100 / (100 - correction_percent)

            st.write(f"Theoretical API mass (as base): {total_API_conc:.4f} g")
            if salt_factor != 1.0:
                st.write(f"Theoretical mass of salt: {salt_mass:.4f} g")
            st.write(f"Corrected API mass to weigh: {corrected_API_mass:.4f} g")

        elif mode_of_prep == "Active Constituent Content Adjustment":
            API_kg = st.number_input("Nominal raw material mass (kg):", min_value=0.01, value=1.0, step=0.1, key="total_API_kg")

            desired_per_API = st.number_input("Target constituent content (%):", min_value=0.01, value=1.0, step=0.1, key="desired_per_API")

            assay = st.number_input("Assay (%):", min_value=0.01, max_value=115.0, value=90.0)

            assay_basis = st.selectbox(
                "Assay calculation basis:",
                ["As-is basis", "Dry basis"]
            )

            if assay_basis == "As-is basis":
                corrected_weight = (
                    API_kg * desired_per_API
                ) / assay

                st.latex(r"""
                    m_{\text{actual}} =
                    \frac{m_{\text{nominal}} \times A_{\text{target}}}
                    {A_{\text{CoA}}}
                    """)

            elif assay_basis == "Dry basis":
                moisture = st.number_input(
                    "Loss on drying (%):",
                    min_value=0.0,
                    max_value=99.99,
                    value=1.5
                )

                st.latex(r"""
                    m_{\text{actual}} =
                    \frac{m_{\text{nominal}} \times A_{\text{target}} \times 100}
                    {A_{\text{CoA}} \times (100-W)}
                    """)

                corrected_weight = (
                    API_kg * desired_per_API * 100
                ) / (assay * (100 - moisture))

            st.write(f"API mass to weigh (kg): {corrected_weight:.4f}")


if mode_anal == 'Data Analysis':
    mode_data = st.radio("Select option",
    ['Descriptive Statistics', 'Specification Compliance Analysis'])
    if mode_data == "Descriptive Statistics":
        st.info("CSV must contain two header rows")

        st.caption(
            "Data privacy: When using the public cloud version, "
            "upload only datasets approved for processing on "
            "third-party services (e.g., synthetic or public data). "
            "For confidential pharmaceutical R&D data, use an "
            "approved local or private deployment."
        )


        uploaded_file = st.file_uploader("Upload experimental data", type = ["csv"])


        analysis_mode = st.radio("Analysis mode", ["Single series", "Maltiple Series", "Relationship Analysis", "Correlation Matrix"])
        if uploaded_file is not None:
            try:
                df = pd.read_csv(
                    uploaded_file,
                    sep=';',
                    decimal=',',
                    header=[0, 1]
                )

            except UnicodeDecodeError:
                st.warning(
                    "Unable to read CSV file. "
                    "Please check the file encoding (UTF-8 required)."
                )
                st.stop()

            except pd.errors.ParserError:
                st.warning(
                    "Invalid CSV structure. "
                    "Please check the file format and header rows."
                )
                st.stop()
            st.dataframe(df)


            if analysis_mode == "Single series":
                numeric_columns = df.select_dtypes(include="number").columns

                selected_colomn = st.selectbox("Select parameter for analysis", numeric_columns)

                value = df[selected_colomn].to_numpy()
                is_nan = np.isnan(value)  
                valid_val = np.isfinite(value)
                clean_values = value[valid_val]
                total_count = np.size(value)
                valid_count = np.count_nonzero(valid_val)
                invalid_count = total_count - valid_count
                st.write(f"Total count of number: {total_count}")
                st.write(f"Count of invalid number: {invalid_count}")
                if invalid_count > 0:
                    st.warning(f"{invalid_count} observation contains a missing or non-finite value and was excluded from the descriptive calculations.")

                if valid_count == 0:
                    st.error("Statistical calculations are not performed")
                elif valid_count == 1:
                    st.warning("At least two value are required for a sample SD.")
                elif valid_count >= 2:
                    mean_value = np.mean(clean_values)
                    st.write(f"Arithmetic mean value: {mean_value:.3f}")

                    sd_val = np.std(clean_values, ddof=1)
                    st.write(f"Standard Deviation (SD): {sd_val:.3f}")

                    if mean_value != 0:
                        rsd_val = (sd_val / mean_value) * 100
                        st.write(f"RSD: {rsd_val:.2f}%")
                    else:
                        st.warning("RSD cannot be calculated when Mean = 0.")

                    median = np.median(clean_values)
                    min_val = np.min(clean_values)
                    max_val = np.max(clean_values)

                    st.write(f"Median : {median:.2f}")
                    st.write(f"Minimum Value (Min) : {min_val:.2f}")
                    st.write(f"Maximum Value (Max) : {max_val:.2f}")


                    percentile_val = np.percentile(clean_values, [10, 25, 50, 75, 90])
                    percentile_labels = [
                        "P10",
                        "P25 (Q1)",
                        "P50 (Median)",
                        "P75 (Q3)",
                        "P90"
                        ]
                    for label, result in zip(percentile_labels, percentile_val):
                        st.write(f"{label}: {result:.2f}")

                    iqr_val = percentile_val[3] - percentile_val[1]
                    st.write(f"Interquartile Range (IQR): {iqr_val:.2f}")
                    chart_type = st.selectbox("Select chart type", ["Histogram", "Boxplot", "Line plot", "Scatter plot", "Violin Plot"])
                    def create_chart(data, chart_type, axis_label):
                        st.write("Number of measurements:", len(data), "Selected chart:", chart_type )
    
                        if chart_type == "Histogram":
                            fig, ax = plt.subplots()
        
                            ax.hist(data, bins=5, edgecolor="black")
                            mean_value = np.mean(data)
                            median = np.median(data)
                            ax.set_xlabel(axis_label)
                            ax.set_ylabel("Frequency")
                            ax.set_title("Distribution of Experimental Results")

                            ax.axvline(x = mean_value, label = f"Mean: {mean_value:.2f}" , color = "red")
                            ax.axvline(x = median, linestyle = "--", label = f"Median: {median:.2f}", color = "green")
        
                            ax.legend()

                            st.pyplot(fig)

                        elif chart_type == "Boxplot":
                            fig, ax = plt.subplots()
                            ax.boxplot(data)
                            ax.set_title("Distribution of Experimental Results")
                            ax.set_ylabel(axis_label)

                            ax.set_xticks([])

                            show_points = st.checkbox("Show individual data points")

                            if show_points: 
                                apply_jitter = st.checkbox("Apply jitter")
                                x_positions = np.ones(len(data))
                                if apply_jitter:
                                    rng = np.random.default_rng(42)
                                    jitter = rng.uniform(-0.1, 0.1,len(data))
                                    x_positions = x_positions + jitter
                                ax.scatter(x_positions, data)    

                            st.pyplot(fig)

                        elif chart_type == "Line plot":
                            fig, ax = plt.subplots()
                            apply_grid = st.checkbox("Apply grid")
                            if apply_grid:
                                ax.grid(True,  alpha=0.3)
                            st.write("Grid enabled:", apply_grid)

                            x = np.arange(1, len(data) + 1)
                            ax.plot(x, data)
                            
                            ax.set_xlabel("Measurement number")
                            ax.set_ylabel(axis_label)
                            ax.set_title("Experimental Results by Measurement")
                            ax.scatter(x, data)
                            ax.set_xticks(x)

                            st.pyplot(fig)

                        elif chart_type == "Scatter plot":
                            fig, ax = plt.subplots()
                            apply_grid = st.checkbox("Apply grid")
                            if apply_grid:
                                ax.grid(True,  alpha=0.3)
                            st.write("Grid enabled:", apply_grid)

                            x = np.arange(1, len(data) + 1)
                            ax.scatter(x, data)
                            ax.set_xlabel("Measurement number")
                            ax.set_ylabel(axis_label)
                            ax.set_title("Experimental Results by Measurement")
                            ax.set_xticks(x)
                            st.pyplot(fig)

                        elif chart_type == "Violin Plot":
                            fig, ax = plt.subplots()
                            if len(data) < 2 or len(np.unique(data)) < 2:
                                st.warning("Violin Plot requires at least two distinct values.")
                            else:
                                ax.violinplot(data, showmedians=True)
                                ax.set_xticks([])
                                ax.set_ylabel(axis_label)
                                ax.set_title("Distribution of Experimental Results")
                                st.pyplot(fig)

                        png_buffer = BytesIO()
                        fig.savefig(png_buffer, format="png", dpi=300, bbox_inches="tight")
                        png_buffer.seek(0)

                        st.download_button( label="Download Chart (PNG(300 DPI))", data=png_buffer,file_name=f"{axis_label}_{chart_type.replace(' ', '_')}.png",mime="image/png")

                    create_chart(clean_values, chart_type, selected_colomn)


            if analysis_mode == "Maltiple Series":
                parameter = st.selectbox( "Select parameter",
                df.columns.get_level_values(1).unique())

                series_df = df.xs(parameter, axis=1, level=1)

                selected_series = []

                for series_name in series_df.columns:
                    if st.checkbox(series_name, value=True):
                        selected_series.append(series_name)

                if selected_series:
                    series_df = series_df[selected_series]
                else:
                    st.warning("Select at least one series for analysis.")
                    st.stop()

                valid_mask = np.isfinite(series_df)
                clean_df = series_df.where(valid_mask)
                total_count = len(series_df)
                valid_count = clean_df.count()
                invalid_count = total_count - valid_count

                mean_value = clean_df.mean()
                sd_value = clean_df.std()
                rsd_value = (sd_value /mean_value.abs().where(mean_value != 0)) * 100
                median = clean_df.median()
                min_value = clean_df.min()
                max_value = clean_df.max()
                percentile_val = clean_df.quantile([0.10, 0.25, 0.50, 0.75, 0.90])
                iqr_val = percentile_val.loc[0.75] - percentile_val.loc[0.25]

                statistics_df = pd.DataFrame({
                    "Valid observations": valid_count,
                    "Invalid observations": invalid_count,
                    "Mean": mean_value,
                    "Standard Deviation": sd_value,
                    "RSD (%)": rsd_value,
                    "Median": median,
                    "Minimum value": min_value,
                    "Maximum value": max_value,
                    "P10": percentile_val.loc[0.10],
                    "P25": percentile_val.loc[0.25],
                    "P50": percentile_val.loc[0.50],
                    "P75": percentile_val.loc[0.75],
                    "P90": percentile_val.loc[0.90],
                    "IQR": iqr_val
                    })

                statistics_df = statistics_df.T
                st.dataframe(statistics_df)

                excel_buffer = BytesIO()

                with pd.ExcelWriter(excel_buffer, engine = "openpyxl") as writer:
                    statistics_df.to_excel(writer, sheet_name= "Statistical Results", index=True)

                excel_buffer.seek(0)

                st.download_button(label = "Download Statistics (Excel)", data = excel_buffer, file_name = "Statistical_Results.xlsx", mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

                chart_type = st.selectbox("Select chart type", ["Boxplot", "Line plot","Violin Plot", "Mean ± SD (Error Bar Plot)"])

                def create_multiple_chart(data, chart_type, parameter):
                    series_values = [ data[col].dropna().to_numpy()for col in data.columns]

                    if chart_type == "Boxplot":
                        fig, ax = plt.subplots()
                        ax.boxplot(series_values)

                        ax.set_xticks(np.arange(1, len(series_values) + 1))

                        ax.set_xticklabels(data.columns)
                        ax.set_ylabel(parameter)

                        show_points = st.checkbox("Show individual data points")

                        if show_points:
                            apply_jitter = st.checkbox("Apply jitter")
                            rng = np.random.default_rng(42)
                            
                            for position, values in enumerate(series_values, start=1):
                                x_positions = np.full(len(values), position)

                                if apply_jitter:
                                    jitter = rng.uniform(-0.1, 0.1, len(values))
                                    
                                    x_positions = x_positions + jitter
                                    
                                ax.scatter(x_positions, values)   
                        st.pyplot(fig)

                    elif chart_type == "Line plot":
                        fig, ax = plt.subplots()
                        apply_grid = st.checkbox("Apply grid")
                        if apply_grid:
                            ax.grid(True,  alpha=0.3)
                        st.write("Grid enabled:", apply_grid)


                        for series_name in series_df.columns:
                            ax.plot(np.arange(1, len(data) + 1),data[series_name], label=series_name )
                            ax.legend()
                            ax.set_xticks(np.arange(1, len(data) + 1))

                        st.pyplot(fig)
                        
                    elif chart_type == "Violin Plot":
                        fig, ax = plt.subplots()
                        ax.violinplot(series_values, showmedians=True)

                        for values in series_values:
                            if len(values) < 2 or len(np.unique(values)) < 2:
                                st.warning("Violin Plot requires at least two distinct values.")
                        ax.set_xticks(np.arange(1, len(series_values) + 1))
                        ax.set_xticklabels(data.columns)
                        ax.set_ylabel(parameter)

                        st.pyplot(fig)

                    elif chart_type == "Mean ± SD (Error Bar Plot)":
                        fig, ax = plt.subplots()

                        ax.errorbar(np.arange(1, len(series_values) + 1), mean_value, sd_value, fmt="o", capsize=5)

                        ax.set_xticks(np.arange(1, len(series_values) + 1))
                        ax.set_xticklabels(data.columns)
                        
                        show_points = st.checkbox("Show individual data points")

                        if show_points:
                            apply_jitter = st.checkbox("Apply jitter")
                            rng = np.random.default_rng(42)
                            
                            for position, values in enumerate(series_values, start=1):
                                x_positions = np.full(len(values), position)

                                if apply_jitter:
                                    jitter = rng.uniform(-0.1, 0.1, len(values))
                                    
                                    x_positions = x_positions + jitter
                                    
                                ax.scatter(x_positions, values) 



                        st.pyplot(fig)
               
                    png_buffer = BytesIO()
                    fig.savefig(png_buffer, format="png", dpi=300, bbox_inches="tight")
                    png_buffer.seek(0)
                    
                    st.download_button( label="Download Chart (PNG (300 DPI))", data=png_buffer,file_name=f"{parameter}_{chart_type.replace(' ', '_')}.png", mime="image/png")

            
                create_multiple_chart(clean_df, chart_type, parameter)

            elif analysis_mode == "Relationship Analysis":
                numeric_columns = df.select_dtypes(include="number").columns

                selected_colomn_x = st.selectbox("Select X-axis parameter", numeric_columns)

                selected_colomn_y = st.selectbox("Select Y-axis parameter", numeric_columns)

                clean_df = df.dropna(subset=[selected_colomn_x, selected_colomn_y ])

                valid_mask = np.isfinite(clean_df[[selected_colomn_x, selected_colomn_y]]).all(axis=1)

                clean_values = clean_df[valid_mask]

                if selected_colomn_x == selected_colomn_y:
                    st.warning("Please select two different parameters.")
                elif clean_values.empty:
                    st.warning("No valid data available for analysis.")
                else:
                    relationship_analysis_mode = st.radio("Select analysis method", ["Scatter Plot", "Line Plot"])

                    fig, ax = plt.subplots()

                    y = clean_values[selected_colomn_y]

                    x = clean_values[selected_colomn_x]

                    if len(x) < 2 or x.nunique() < 2 or y.nunique() < 2:
                        st.warning("Insufficient variability for correlation analysis.")

                    else:
                        pearson_result = pearsonr(x, y)
                        pearson_p = pearson_result.pvalue

                        spearman_result = spearmanr(x ,y)

                        spearman_p = spearman_result.pvalue

                        pearson_r = pearson_result.statistic

                        pearson_p = pearson_result.pvalue

                        spearman_r = spearman_result.statistic
                        spearman_p = spearman_result.pvalue

                        n_observations = len(clean_values)

                        st.write("Number of paired observations:", n_observations)

                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric(label="Pearson correlation (r)", value=f"{pearson_r:.3f}")
                            st.metric(label="p-value", value=f"{pearson_p:.2e}")


                        with col2:
                            st.metric(label="Spearman correlation (ρ)", value=f"{spearman_r:.3f}")
                            st.metric(label="p-value", value=f"{spearman_p:.2e}")

                        with st.expander("How to interpret correlation results?"):
                            st.markdown("""
                            **Pearson correlation (r):** Measures the strength and direction of a linear relationship.

                            **Spearman correlation (ρ):** Measures the strength and direction of a monotonic relationship.

                            **p-value:** Indicates statistical significance
                            under the null hypothesis of no correlation.

                            **N:** Number of paired observations.""")

                        def create_correlation_scale(pearson_r, spearman_r):
                            fig, ax = plt.subplots(figsize=(10, 2.5))

                            ax.set_xlim(-1.1, 1.1)
                            ax.set_ylim(-1, 1)

                            ax.axvspan(-1.1, -0.7, color="lightcoral", alpha=0.3)
                            ax.axvspan(-0.7, -0.3,color = "peachpuff", alpha=0.3)
                            ax.axvspan(-0.3, 0.3, color = "lightyellow", alpha=0.3)
                            ax.axvspan(0.3, 0.7, color = "lightgreen", alpha=0.3)
                            ax.axvspan(0.7, 1.1, color="lightblue", alpha=0.3)

                            ax.hlines(y=0, xmin=-1, xmax=1)

                            ax.axvline(0, linestyle="--")

                            ax.scatter(pearson_r, 0.3, s=120, label=f"Pearson r = {pearson_r:.3f}")
                            ax.scatter(spearman_r, -0.3, s=120, label=f"Spearman ρ = {spearman_r:.3f}")

                            ax.text(-0.85, 0.7, "Strong\nnegative", ha="center", fontsize=8)
                            ax.text(-0.5, 0.7, "Moderate\nnegative", ha="center", fontsize=8)
                            ax.text(0, 0.7, "Weak / near zero", ha="center", fontsize=8)
                            ax.text(0.5, 0.7, "Moderate\npositive", ha="center", fontsize=8)
                            ax.text(0.85, 0.7, "Strong\npositive", ha="center", fontsize=8)

                            ax.set_xticks([-1, -0.5, 0, 0.5, 1])
                            ax.set_yticks([])

                            ax.spines["left"].set_visible(False)
                            ax.spines["right"].set_visible(False)
                            ax.spines["top"].set_visible(False)
                            ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=2)
                            ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=2)

                            return fig


                        fig_scale = create_correlation_scale(pearson_r, spearman_r)
                        st.pyplot(fig_scale)  


                    if relationship_analysis_mode == "Scatter Plot":
                        ax.scatter(x, y)

                        ax.set_xticks(x)
                        
                    elif relationship_analysis_mode == "Line Plot":

                        sorted_df = clean_values.sort_values(by= selected_colomn_x)

                        x_sorted = sorted_df[selected_colomn_x]

                        y_sorted = sorted_df[selected_colomn_y]

                        ax.plot(x_sorted, y_sorted, marker="o")

                        ax.set_xticks(x_sorted)

                    
                    ax.set_xlabel(f"{selected_colomn_x}")

                    ax.set_ylabel(f"{selected_colomn_y}")

                    apply_grid = st.checkbox("Apply grid")

                    if apply_grid:
                        ax.grid(True,  alpha=0.3)

                    st.pyplot(fig)

            if analysis_mode == "Correlation Matrix":
                select_param = df.select_dtypes(include="number")
                selected_params = st.multiselect( "Select parameters for correlation", options=select_param.columns)
                if len(selected_params) < 2:
                    st.warning("Select at least two parameters")
                else:
                    correlation_data = df[selected_params]
                    data_after_cor = correlation_data.corr(method="pearson")
                    st.dataframe(data_after_cor)
                    fig, ax = plt.subplots(figsize=(8, 6))
                    
                    sns.heatmap( data_after_cor, annot=True, fmt=".3f", cmap="coolwarm",vmin=-1, vmax=1, center=0, ax=ax)
                    ax.set_xlabel("")
                    ax.set_ylabel("")
                    labels = data_after_cor.columns.get_level_values(1)
                    ax.set_xticklabels(labels, rotation=45, ha="right")
                    ax.set_yticklabels(labels, rotation=0)

                    st.pyplot(fig)

    if mode_data == "Specification Compliance Analysis":
        import re
        from hashlib import sha256
        from io import BytesIO

        language = st.radio(
            "Language / Мова",
            ["English", "Українська"],
            horizontal=True,
            key="spec_language",
        )

        ukrainian = {
            "Specification Compliance Analysis": "Аналіз відповідності специфікації",
            "Upload experimental data": "Завантажте експериментальні дані",
            "Unable to read the CSV file. Check its encoding and structure.": "Не вдалося прочитати CSV-файл. Перевірте кодування та структуру.",
            "Select parameter column": "Оберіть стовпець показників",
            "Select acceptance criteria column": "Оберіть стовпець критеріїв прийнятності",
            "Select result column": "Оберіть стовпець результатів",
            "Select a parameter": "Оберіть показник",
            "Select a column": "Оберіть стовпець",
            "Select a result": "Оберіть результат",
            "Parameter": "Показник",
            "Specification": "Специфікація",
            "Result": "Результат",
            "Status": "Статус",
            "Pass": "Відповідає",
            "Fail": "Не відповідає",
            "Not evaluated": "Не оцінено",
            "Specification Compliance Assessment": "Оцінка відповідності специфікації",
            "Risk Assessment": "Оцінка ризиків",
            "No parameters found in the specification assessment.": "У таблиці відповідності немає показників.",
            "Add a Risk Scenario": "Додати сценарій ризику",
            "Scenario Condition": "Умова сценарію",
            "Add a Potential Consequence": "Додати можливий наслідок",
            "Potential Consequence": "Можливий наслідок",
            "Scenario": "Сценарій",
            "Operator": "Оператор",
            "Category": "Категорія",
            "Threshold": "Поріг",
            "Unit": "Одиниця вимірювання",
            "Severity (S)": "Тяжкість (S)",
            "Probability (P)": "Ймовірність (P)",
            "Risk Level": "Рівень ризику",
            "Rationale": "Обґрунтування",
            "Select a rating": "Оберіть оцінку",
            "Rationale for the threshold, consequence, and ratings": "Обґрунтування порога, наслідку та оцінок",
            "Add Scenario": "Додати сценарій",
            "Enter a threshold or category for each condition.": "Введіть поріг або категорію для кожної умови.",
            "Select Severity (S) before adding a scenario.": "Оберіть тяжкість (S) перед додаванням сценарію.",
            "Select Probability (P) for a nonzero severity.": "Для ненульової тяжкості оберіть ймовірність (P).",
            "Select a second parameter for a zero rating.": "Для оцінки 0 оберіть інший показник у полі можливого наслідку.",
            "0 — No dependency": "0 — Не залежить",
            "1 — Low": "1 — Низька",
            "2 — Medium": "2 — Середня",
            "3 — High": "3 — Висока",
            "Low": "Низький",
            "Medium": "Середній",
            "High": "Високий",
            "Not Assessed": "Не оцінено",
            "Use colors": "Кольорова карта",
            "Dependency map": "Карта залежностей",
            "Rows show source scenarios. Columns show potentially affected parameters. A blank cell means the pair has not been assessed; 0 means no dependency was assigned.": "Рядки — вихідні сценарії, стовпці — потенційно залежні показники. Порожня клітинка означає, що пару не оцінено; 0 — залежність не встановлена.",
            "Risk colors: gray — no dependency; green — low; amber — medium; red — high.": "Кольори ризиків: сірий — немає залежності; зелений — низький; помаранчевий — середній; червоний — високий.",
            "Numeric results with inequality signs or 'below LOQ' are not automatically classified as compliant.": "Результати зі знаками нерівності або позначкою «нижче LOQ» автоматично не визнаються відповідними.",
            "Remove scenario": "Видалити сценарій",
            "Select scenario to remove": "Оберіть сценарій для видалення",
            "Remove selected": "Видалити обраний",
        }

        def tr(label):
            return ukrainian.get(label, label) if language == "Українська" else label

        st.header(tr("Specification Compliance Analysis"))
        st.caption(
            "Data privacy: When using the public cloud version, "
            "upload only datasets approved for processing on "
            "third-party services (e.g., synthetic or public data). "
            "For confidential pharmaceutical R&D data, use an "
            "approved local or private deployment."
        )

        uploaded_file = st.file_uploader(
            tr("Upload experimental data"), type=["csv"], key="spec_csv"
        )

        if uploaded_file is not None:
            # Read UTF-8 and legacy Windows-1251 CSV files.
            file_bytes = uploaded_file.getvalue()
            df = None
            for encoding in ("utf-8-sig", "cp1251"):
                try:
                    df = pd.read_csv(
                        BytesIO(file_bytes), sep=";", decimal=",", encoding=encoding
                    )
                    break
                except UnicodeDecodeError:
                    continue
                except (pd.errors.ParserError, pd.errors.EmptyDataError):
                    break

            if df is None:
                st.error(tr("Unable to read the CSV file. Check its encoding and structure."))
                st.stop()

            st.dataframe(df, width="stretch", hide_index=True)

            parameter_col = st.selectbox(
                tr("Select parameter column"),
                df.columns,
                index=None,
                placeholder=tr("Select a parameter"),
                key="spec_parameter_column",
            )
            criteria_col = st.selectbox(
                tr("Select acceptance criteria column"),
                df.columns,
                index=None,
                placeholder=tr("Select a column"),
                key="spec_criteria_column",
            )
            result_col = st.selectbox(
                tr("Select result column"),
                df.columns,
                index=None,
                placeholder=tr("Select a result"),
                key="spec_result_column",
            )

            number_pattern = r"[+-]?(?:\d+(?:[.,]\d+)?|[.,]\d+)"
            unit_pattern = (
                r"(?:mmol/l|ммоль/л|mg/ml|мг/мл|mg/l|мг/л|"
                r"g/l|г/л|ppm|ppb|mg|мг|g|г|%)"
            )
            limit_operators = {
                "upper": ("не більше", "not more than", "nmt", "≤", "<="),
                "lower": ("не менше", "not less than", "nlt", "≥", ">="),
            }

            def canonical_category(value):
                if pd.isna(value):
                    return ""
                category = re.sub(r"\s+", " ", str(value).strip().casefold())
                synonyms = {
                    "не виявлено": "not detected",
                    "not detected": "not detected",
                    "nd": "not detected",
                    "безбарвний": "colorless",
                    "безбарвна": "colorless",
                    "безбарвне": "colorless",
                    "colorless": "colorless",
                    "colourless": "colorless",
                    "забарвлений": "colored",
                    "забарвлена": "colored",
                    "coloured": "colored",
                    "colored": "colored",
                }
                return synonyms.get(category, category)

            def extract_unit(value):
                # Match a unit only after a numeric value, not inside other words.
                found = re.search(
                    rf"{number_pattern}\s*(?P<unit>{unit_pattern})(?!\w)",
                    value,
                    flags=re.IGNORECASE,
                )
                return found.group("unit").lower() if found else None

            def parse_criterion(limit):
                if pd.isna(limit) or not str(limit).strip():
                    return {"type": "Missing criterion"}

                text = str(limit).strip().lower()
                numbers = re.findall(number_pattern, text)
                values = [float(number.replace(",", ".")) for number in numbers]
                unit = extract_unit(text)

                if not values:
                    return {"type": "Categorical", "value": canonical_category(limit)}

                if len(values) == 1 and any(op in text for op in limit_operators["upper"]):
                    return {"type": "Upper limit", "upper": values[0], "unit": unit}

                if len(values) == 1 and any(op in text for op in limit_operators["lower"]):
                    return {"type": "Lower limit", "lower": values[0], "unit": unit}

                # An ordinary hyphen between numbers is a range separator,
                # not a minus sign before the second number.
                range_match = re.fullmatch(
                    rf"(?:ph\s*)?(?P<lower>{number_pattern})\s*"
                    rf"(?:-|–|—|до|to)\s*"
                    rf"(?P<upper>{number_pattern})\s*(?:{unit_pattern})?",
                    text,
                    flags=re.IGNORECASE,
                )
                if range_match:
                    lower = float(range_match.group("lower").replace(",", "."))
                    upper = float(range_match.group("upper").replace(",", "."))
                    if lower > upper:
                        return {"type": "Other criterion"}
                    return {
                        "type": "Numeric range",
                        "lower": lower,
                        "upper": upper,
                        "unit": unit,
                    }

                # A single number without an operator is ambiguous.
                return {"type": "Other criterion"}

            def parse_result(result):
                if pd.isna(result):
                    return None

                text = str(result).strip()
                numeric = re.fullmatch(
                    rf"(?P<number>{number_pattern})\s*(?P<unit>{unit_pattern})?",
                    text,
                    flags=re.IGNORECASE,
                )
                if numeric is None:
                    return None

                return {
                    "value": float(numeric.group("number").replace(",", ".")),
                    "unit": numeric.group("unit").lower() if numeric.group("unit") else None,
                }

            def check_compliance(criterion, result):
                criterion_type = criterion["type"]

                if criterion_type == "Categorical":
                    category = canonical_category(result)
                    if not category:
                        return "Not evaluated"
                    return "Pass" if category == criterion["value"] else "Fail"

                if criterion_type not in ("Upper limit", "Lower limit", "Numeric range"):
                    return "Not evaluated"

                parsed = parse_result(result)
                if parsed is None:
                    return "Not evaluated"

                # Do not compare values stated in explicitly different units.
                if criterion.get("unit") and parsed["unit"] and criterion["unit"] != parsed["unit"]:
                    return "Not evaluated"

                value = parsed["value"]
                if criterion_type == "Upper limit":
                    return "Pass" if value <= criterion["upper"] else "Fail"
                if criterion_type == "Lower limit":
                    return "Pass" if value >= criterion["lower"] else "Fail"
                return "Pass" if criterion["lower"] <= value <= criterion["upper"] else "Fail"

            def read_risk_condition(label, parameters, widget_key):
                st.markdown(f"**{label}**")
                parameter_field, operator_field, value_field = st.columns(3)

                parameter = parameter_field.selectbox(
                    tr("Parameter"), parameters, key=f"{widget_key}_parameter"
                )
                operator = operator_field.selectbox(
                    tr("Operator"), [">", "≥", "<", "≤", "="],
                    key=f"{widget_key}_operator",
                )

                unit = ""
                if operator == "=":
                    value = value_field.text_input(
                        tr("Category"), key=f"{widget_key}_category"
                    ).strip()
                else:
                    value = value_field.number_input(
                        tr("Threshold"), value=None, step=0.1,
                        key=f"{widget_key}_threshold",
                    )
                    unit = value_field.text_input(
                        tr("Unit"), key=f"{widget_key}_unit"
                    ).strip()

                return {
                    "parameter": parameter,
                    "operator": operator,
                    "value": value,
                    "unit": unit,
                }

            def show_risk_rules(assessment_df):
                st.subheader(tr("Risk Assessment"))

                parameters = (
                    assessment_df["Parameter"]
                    .dropna()
                    .astype(str)
                    .str.strip()
                    .unique()
                    .tolist()
                )
                parameters = [p for p in parameters if p]
                if not parameters:
                    st.info(tr("No parameters found in the specification assessment."))
                    return pd.DataFrame()

                # Preserve the original session-state key for existing scenarios.
                dataset_id = sha256(
                    assessment_df.to_csv(index=False).encode("utf-8")
                ).hexdigest()
                key = f"risk_rules_en_{dataset_id}"
                rules = st.session_state.setdefault(key, [])

                def format_condition(condition):
                    value = condition["value"]
                    if value is None or value == "":
                        return condition["parameter"]
                    if isinstance(value, (int, float)):
                        value = f"{value:g}"
                    return (
                        f'{condition["parameter"]} {condition["operator"]} '
                        f'{value} {condition["unit"]}'
                    ).strip()

                risk_matrix = {
                    1: {1: "Low", 2: "Low", 3: "Medium"},
                    2: {1: "Low", 2: "Medium", 3: "High"},
                    3: {1: "High", 2: "High", 3: "High"},
                }
                ratings = {
                    0: tr("0 — No dependency"),
                    1: tr("1 — Low"),
                    2: tr("2 — Medium"),
                    3: tr("3 — High"),
                }
                level_labels = {
                    "No impact": tr("0 — No dependency"),
                    "Low": tr("Low"),
                    "Medium": tr("Medium"),
                    "High": tr("High"),
                    "Not Assessed": tr("Not Assessed"),
                }
                level_colors = {
                    level_labels["No impact"]: "background-color: #E5E7EB; color: #374151",
                    level_labels["Low"]: "background-color: #DCFCE7; color: #166534",
                    level_labels["Medium"]: "background-color: #FFEDD5; color: #9A3412",
                    level_labels["High"]: "background-color: #FECACA; color: #991B1B",
                    level_labels["Not Assessed"]: "background-color: #F3F4F6; color: #6B7280",
                }

                with st.expander(tr("Add a Risk Scenario"), expanded=True):
                    scenario = read_risk_condition(
                        tr("Scenario Condition"), parameters, f"{key}_scenario"
                    )
                    consequence = None
                    if st.checkbox(
                        tr("Add a Potential Consequence"),
                        key=f"{key}_has_consequence",
                    ):
                        consequence = read_risk_condition(
                            tr("Potential Consequence"), parameters,
                            f"{key}_consequence",
                        )

                    severity_field, probability_field = st.columns(2)
                    severity = severity_field.selectbox(
                        tr("Severity (S)"), [0, 1, 2, 3],
                        index=None, format_func=ratings.get,
                        placeholder=tr("Select a rating"),
                        key=f"{key}_severity",
                    )
                    probability = probability_field.selectbox(
                        tr("Probability (P)"), [1, 2, 3],
                        index=None, format_func=ratings.get,
                        placeholder=tr("Select a rating"),
                        disabled=(severity == 0),
                        key=f"{key}_probability",
                    )
                    rationale = st.text_area(
                        tr("Rationale for the threshold, consequence, and ratings"),
                        key=f"{key}_rationale",
                    ).strip()

                    if st.button(tr("Add Scenario"), key=f"{key}_add"):
                        conditions = [scenario] + ([consequence] if consequence else [])
                        if any(c["value"] is None or c["value"] == "" for c in conditions):
                            st.warning(tr("Enter a threshold or category for each condition."))
                        elif severity is None:
                            st.warning(tr("Select Severity (S) before adding a scenario."))
                        elif severity == 0 and (
                            consequence is None or
                            consequence["parameter"] == scenario["parameter"]
                        ):
                            st.warning(tr("Select a second parameter for a zero rating."))
                        elif severity != 0 and probability is None:
                            st.warning(tr("Select Probability (P) for a nonzero severity."))
                        else:
                            risk_level = (
                                "No impact" if severity == 0
                                else risk_matrix[severity][probability]
                            )
                            rules.append({
                                "Scenario": format_condition(scenario),
                                "Potential Consequence": (
                                    format_condition(consequence) if consequence else ""
                                ),
                                "Severity (S)": severity,
                                "Probability (P)": None if severity == 0 else probability,
                                "Risk Level": risk_level,
                                "Rationale": rationale,
                                "scenario_condition": scenario.copy(),
                                "consequence_condition": consequence.copy() if consequence else None,
                            })

                risk_assessment = pd.DataFrame(rules)
                if risk_assessment.empty:
                    return risk_assessment

                use_colors = st.checkbox(
                    tr("Use colors"), value=True, key=f"{key}_colors"
                )

                # Work with a presentation copy: keep numeric original scores intact.
                display_df = risk_assessment.drop(
                    columns=["scenario_condition", "consequence_condition"]
                ).copy()
                for col in ("Severity (S)", "Probability (P)"):
                    display_df[col] = display_df[col].apply(
                        lambda value: "—" if pd.isna(value) else str(int(value))
                    )
                display_df["Risk Level"] = display_df["Risk Level"].map(level_labels)
                display_df["Rationale"] = (
                    display_df["Rationale"].fillna("").replace("", "—")
                )
                display_df = display_df.rename(columns=tr)

                risk_styler = display_df.style
                if use_colors:
                    risk_styler = risk_styler.map(
                        lambda value: level_colors.get(value, ""),
                        subset=[tr("Risk Level")],
                    )

                st.dataframe(
                    risk_styler,
                    width="stretch",
                    hide_index=True,
                    row_height=52,
                    column_config={
                        tr("Scenario"): st.column_config.TextColumn(tr("Scenario"), width="large"),
                        tr("Potential Consequence"): st.column_config.TextColumn(tr("Potential Consequence"), width="large"),
                        tr("Severity (S)"): st.column_config.TextColumn(tr("Severity (S)"), width="small"),
                        tr("Probability (P)"): st.column_config.TextColumn(tr("Probability (P)"), width="small"),
                        tr("Risk Level"): st.column_config.TextColumn(tr("Risk Level"), width="medium"),
                        tr("Rationale"): st.column_config.TextColumn(tr("Rationale"), width="large"),
                    },
                )
                st.caption(tr("Risk colors: gray — no dependency; green — low; amber — medium; red — high."))

                # Optional removal without changing stored assessment logic.
                with st.expander(tr("Remove scenario"), expanded=False):
                    to_remove = st.selectbox(
                        tr("Select scenario to remove"),
                        options=list(range(len(rules))),
                        format_func=lambda index: f"{index + 1}. {rules[index]['Scenario']}",
                        key=f"{key}_remove_index",
                    )
                    if st.button(tr("Remove selected"), key=f"{key}_remove"):
                        rules.pop(to_remove)
                        st.rerun()

                # Each rule occupies its own row. Blank != assigned zero.
                target_parameters = list(dict.fromkeys(
                    rule["consequence_condition"]["parameter"]
                    for rule in rules
                    if rule.get("consequence_condition")
                ))
                if target_parameters:
                    dependency_rows = []
                    for idx, rule in enumerate(rules, start=1):
                        if not rule.get("consequence_condition"):
                            continue
                        row = {tr("Scenario"): f"{idx}. {rule['Scenario']}"}
                        row.update({parameter: "" for parameter in target_parameters})
                        target = rule["consequence_condition"]["parameter"]
                        row[target] = level_labels[rule["Risk Level"]]
                        dependency_rows.append(row)

                    dependency_df = pd.DataFrame(dependency_rows)
                    st.subheader(tr("Dependency map"))
                    st.caption(tr(
                        "Rows show source scenarios. Columns show potentially affected parameters. A blank cell means the pair has not been assessed; 0 means no dependency was assigned."
                    ))

                    dependency_style = dependency_df.style
                    if use_colors:
                        dependency_style = dependency_style.map(
                            lambda value: level_colors.get(value, ""),
                            subset=target_parameters,
                        )
                    dependency_columns = {
                        tr("Scenario"): st.column_config.TextColumn(
                            tr("Scenario"), width="large"
                        )
                    }
                    dependency_columns.update({
                        target: st.column_config.TextColumn(target, width="medium")
                        for target in target_parameters
                    })
                    st.dataframe(
                        dependency_style,
                        width="stretch",
                        hide_index=True,
                        row_height=52,
                        column_config=dependency_columns,
                    )

                return risk_assessment

            if (
                parameter_col is not None
                and criteria_col is not None
                and result_col is not None
            ):
                assessment_results = []
                for parameter, limit, result in zip(
                    df[parameter_col], df[criteria_col], df[result_col]
                ):
                    criterion = parse_criterion(limit)
                    status = check_compliance(criterion, result)
                    assessment_results.append({
                        "Parameter": parameter,
                        "Specification": limit,
                        "Result": result,
                        "Status": status,
                    })

                assessment_df = pd.DataFrame(assessment_results)
                st.subheader(tr("Specification Compliance Assessment"))

                status_colors = {
                    tr("Pass"): "background-color: #DCFCE7; color: #166534",
                    tr("Fail"): "background-color: #FEE2E2; color: #991B1B",
                    tr("Not evaluated"): "background-color: #F3F4F6; color: #374151",
                }
                assessment_display = assessment_df.copy()
                assessment_display["Status"] = assessment_display["Status"].map(tr)
                assessment_display = assessment_display.rename(columns=tr)
                assessment_style = assessment_display.style.map(
                    lambda value: status_colors.get(value, ""),
                    subset=[tr("Status")],
                )
                st.dataframe(
                    assessment_style,
                    width="stretch",
                    hide_index=True,
                    row_height=44,
                    column_config={
                        tr("Parameter"): st.column_config.TextColumn(tr("Parameter"), width="large"),
                        tr("Specification"): st.column_config.TextColumn(tr("Specification"), width="medium"),
                        tr("Result"): st.column_config.TextColumn(tr("Result"), width="medium"),
                        tr("Status"): st.column_config.TextColumn(tr("Status"), width="medium"),
                    },
                )
                st.caption(tr(
                    "Numeric results with inequality signs or 'below LOQ' are not automatically classified as compliant."
                ))

                risk_assessment = show_risk_rules(assessment_df)

