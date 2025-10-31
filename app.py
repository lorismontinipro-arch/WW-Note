import streamlit as st
import pandas as pd
import numpy as np
import os
import time
from PIL import Image
from utils.data_processing import *
from utils.visualizations import *
from utils.export import create_html_export
from utils.chatbot import get_chatbot_response
from utils.clustering import perform_clustering
from utils.forecasting import generate_forecast

# Fonction pour charger le CSS
def local_css(file_name):
    try:
        with open(file_name) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        st.warning(f"Le fichier CSS '{file_name}' n'a pas été trouvé.")

# Configuration de la page
st.set_page_config(
    page_title="L'Oréal Opérations - Analyse Financière Supply chain",
    page_icon="📊",
    layout="wide"
)

local_css("styles/style.css")

# Session state
if 'data_loaded' not in st.session_state:
    st.session_state.data_loaded = False
    st.session_state.df_prepared = None
    st.session_state.selected_month = 'Tous les mois'

# Fonctions de chargement de données
def clean_loaded_dataframe(df):
    df = df.dropna(axis=1, how='all').dropna(axis=0, how='all')
    cols = df.columns.tolist()
    seen = {}
    new_cols = []
    for col in cols:
        if col in seen:
            seen[col] += 1
            new_cols.append(f"{col}_{seen[col]}")
        else:
            seen[col] = 0
            new_cols.append(col)
    df.columns = new_cols
    df.columns = df.columns.str.replace('MontantconsolidŽsurunmois', 'Montant consolidé sur un mois', regex=False)
    amount_col = 'Montant consolidé sur un mois'
    if amount_col in df.columns:
        df[amount_col] = df[amount_col].astype(str).str.replace(',', '.').astype(float)
    if 'Zone' in df.columns:
        df['Zone'] = df['Zone'].str.replace(r'^\d+\s*', '', regex=True)
    return df

def load_from_file(uploaded_file):
    encodings = ['utf-8', 'windows-1252', 'latin-1', 'cp1252']
    try:
        ext = os.path.splitext(uploaded_file.name)[1].lower()
        if ext == '.csv':
            for encoding in encodings:
                for sep in [';', ',', '\t']:
                    try:
                        uploaded_file.seek(0)
                        df = pd.read_csv(uploaded_file, encoding=encoding, sep=sep, on_bad_lines='skip')
                        if not df.empty and len(df.columns) > 1:
                            df = clean_loaded_dataframe(df)
                            st.success(f"✅ Fichier chargé ! (Encodage: {encoding}, Séparateur: '{sep}')")
                            return df
                    except: continue
            st.error("Impossible de lire le fichier CSV")
            return None
        if ext in ['.xlsx', '.xls']: return pd.read_excel(uploaded_file)
    except Exception as e:
        st.error(f"Erreur : {e}")
        return None

# --- Fonctions d'affichage réutilisables ---
def display_indicator_analysis(indicator, data, color, period1, period2, period3, analysis_type='global'):
    cost_indicators = ["Inbound", "E&O", "OLC", "Total SC Costs", "PD", "PE", "Outbound", "Total SC costs"]
    is_cost = any(cost_ind in indicator for cost_ind in cost_indicators)

    if "B2B" in indicator or "D2C" in indicator:
        st.markdown(f"<h6><i>{indicator}</i></h6>", unsafe_allow_html=True)
    elif indicator not in ["Inbound", "E&O", "OLC", "Total SC Costs"]:
        st.subheader(f"Analyse de l'indicateur : {indicator}")

    # Affichage des valeurs P1, P2, P3
    p1_val = format_number(data['p1']['total'])
    p2_val = format_number(data['p2']['total'])
    p3_val = format_number(data['p3']['total'])
    st.markdown(f"**{period1}**: {p1_val} | **{period2}**: {p2_val} | **{period3}**: {p3_val}")

    # Texte de synthèse fluide
    # Pour les coûts, une variance positive (ex: 100 -> 120) est une hausse.
    # Pour les revenus, une variance positive est aussi une hausse.
    # La logique est donc la même, mais elle était inversée pour les coûts.
    variance_sign_p2 = "hausse" if data['p2']['variance'] > 0 else "baisse"
    variance_sign_p3 = "hausse" if data['p3']['variance'] > 0 else "baisse"
    
    variance_pct_p2 = f" ({abs(data['p2']['variance_pct']):.1%})" if data['p2']['variance_pct'] != float('inf') else ""
    variance_pct_p3 = f" ({abs(data['p3']['variance_pct']):.1%})" if data['p3']['variance_pct'] != float('inf') else ""
    
    prefix = "L'" if indicator == "Inbound" else "Le "
    st.markdown(f"{prefix}**{indicator}** a enregistré une **{variance_sign_p2}** de **{format_number(abs(data['p2']['variance']))}**{variance_pct_p2} par rapport à {period2} et une **{variance_sign_p3}** de **{format_number(abs(data['p3']['variance']))}**{variance_pct_p3} par rapport à {period3}.")

    if "Units" not in indicator and "CNS" not in indicator:
        st.markdown(f"> CPU vs {period2}: **{data['p2']['cpu']:.3f}** (Écart: **{data['p2']['cpu'] - data['p1']['cpu']:+.3f}**)")
        st.markdown(f"> CPU vs {period3}: **{data['p3']['cpu']:.3f}** (Écart: **{data['p3']['cpu'] - data['p1']['cpu']:+.3f}**)")

    # Graphiques
    if analysis_type == 'global':
        col1, col2 = st.columns([3, 2])
        with col1:
            fig_zones = create_variance_bar_chart(data['zones_df'].reset_index(), x='Zone', y='Variance_P2_vs_P1', title=f"Impact par Zone (vs {period2})", color_positive=color)
            st.plotly_chart(fig_zones, use_container_width=True, key=f"zone_{indicator}")
        with col2:
            fig_div = create_variance_bar_chart(data['division_df'].reset_index(), x='Division', y='Variance_P2_vs_P1', title=f"Impact par Division (vs {period2})", color_positive=color)
            st.plotly_chart(fig_div, use_container_width=True, key=f"div_{indicator}")
    else: # 'country'
        fig_div = create_variance_bar_chart(data['division_df'].reset_index(), x='Division', y='Variance_P2_vs_P1', title=f"Impact par Division (vs {period2})", color_positive=color)
        st.plotly_chart(fig_div, use_container_width=True, key=f"div_country_{indicator}")

    # Détail par pays (uniquement pour l'analyse globale)
    if analysis_type == 'global' and data['drill_down']:
        st.markdown("##### Evolutions les plus importantes")
        st.markdown(f"<small>vs {period2}</small>", unsafe_allow_html=True)
        for zone_data in data['drill_down']:
            zone_name = zone_data['zone_name']
            zone_variance = zone_data['zone_variance']
            top_countries_df = zone_data['top_countries']
            
            signe_zone = "hausse" if zone_variance > 0 else "baisse"
            st.markdown(f"**{zone_name}** : {signe_zone} de **{format_number(abs(zone_variance))}**")
            
            if not top_countries_df.empty:
                for country_name, country_row in top_countries_df.iterrows():
                    country_variance = country_row['Variance']
                    signe_country = "hausse" if country_variance > 0 else "baisse"
                    st.markdown(f"&nbsp;&nbsp;&nbsp;- **{country_name}**: {signe_country} de **{format_number(abs(country_variance))}**.", unsafe_allow_html=True)
            else:
                st.markdown("&nbsp;&nbsp;&nbsp;- *Aucun détail par pays disponible.*", unsafe_allow_html=True)
    
    st.divider()

# UI
st.title("L'Oréal Opérations - Analyse Financière Supply chain")
st.markdown("**Analysez vos données financières avec des visualisations interactives**")
st.divider()

# Sidebar
with st.sidebar:
    st.header("📂 Chargement des données")
    if not st.session_state.data_loaded:
        uploaded_file = st.file_uploader("Choisissez un fichier", type=["csv", "xlsx"])
        if uploaded_file:
            if st.button("Charger les données", use_container_width=True, type="primary"):
                progress_text = "Chargement en cours..."
                my_bar = st.progress(0, text=progress_text)
                
                # Simulate progress for visual feedback
                for percent_complete in range(100):
                    time.sleep(0.01)
                    my_bar.progress(percent_complete + 1, text=progress_text)

                df_loaded = load_from_file(uploaded_file)
                
                if df_loaded is not None:
                    st.session_state.df_prepared = df_loaded.copy()
                    st.session_state.data_loaded = True
                    my_bar.empty() # Clear the progress bar
                    st.rerun()
                else:
                    my_bar.empty() # Clear the progress bar on failure
    
    if st.session_state.data_loaded:
        st.success(f"✅ {st.session_state.df_prepared.shape[0]} lignes chargées.")
        
        # Filtre global par mois
        if 'Month' in st.session_state.df_prepared.columns:
            df_prepared = st.session_state.df_prepared
            df_prepared['Month'] = pd.to_datetime(df_prepared['Month'])
            
            # Create a mapping from formatted month string to original datetime objects
            unique_months_dt = sorted(df_prepared['Month'].unique())
            month_map = {dt.strftime('%Y-%m'): dt for dt in unique_months_dt}
            formatted_months = ['Tous les mois'] + list(month_map.keys())

            # Determine the current selection's display format
            current_selection_str = 'Tous les mois'
            if st.session_state.selected_month != 'Tous les mois':
                # Ensure it's a datetime object before formatting
                if isinstance(st.session_state.selected_month, pd.Timestamp):
                    current_selection_str = st.session_state.selected_month.strftime('%Y-%m')
                # Handle cases where it might already be a string (e.g., after a rerun)
                elif isinstance(st.session_state.selected_month, str) and st.session_state.selected_month != 'Tous les mois':
                    # Attempt to parse it back to find the formatted equivalent, or default
                    try:
                        current_selection_str = pd.to_datetime(st.session_state.selected_month).strftime('%Y-%m')
                    except:
                        pass # Keep as 'Tous les mois' if parsing fails

            # Get the index, defaulting to 0 if not found
            try:
                current_index = formatted_months.index(current_selection_str)
            except ValueError:
                current_index = 0

            selected_month_str = st.selectbox(
                "Filtrer par mois", 
                formatted_months, 
                index=current_index
            )

            # Update session state with the original datetime object or the string 'Tous les mois'
            if selected_month_str == 'Tous les mois':
                st.session_state.selected_month = 'Tous les mois'
            else:
                st.session_state.selected_month = month_map[selected_month_str]

if not st.session_state.data_loaded:
    st.info("👈 Veuillez charger un fichier CSV ou Excel pour commencer l'analyse.")
    st.stop()

# Use the dataframe from session state directly to save memory
df_full = st.session_state.df_prepared
if st.session_state.selected_month != 'Tous les mois':
    # Create a smaller, filtered copy only when a specific month is selected
    df = df_full[df_full['Month'] == st.session_state.selected_month].copy()
else:
    # If all months are selected, just use a reference to the full dataframe
    df = df_full

AMOUNT_COL = 'Montant consolidé sur un mois'

# --- Navigation Principale par Onglets ---
main_tab_titles = ["Analyse Automatique", "Analyse par Pays", "WW Dynamique", "|", "Chatbot", "Clustering", "Forecast"]
analysis_tab, country_tab, ww_tab, sep_tab, chatbot_tab, clustering_tab, forecast_tab = st.tabs(main_tab_titles)

# Style pour la séparation
st.markdown("""
    <style>
        button[data-baseweb="tab"][aria-selected="false"][data-testid*="stTabs-tab-3"] {
            pointer-events: none;
            color: #ccc;
        }
    </style>
""", unsafe_allow_html=True)

# --- Onglet ANALYSE AUTOMATIQUE ---
with analysis_tab:
    st.header("Analyse automatique")
    st.markdown("Sélectionnez deux périodes pour générer une note d'analyse détaillée.")

    # --- Filtres de Période ---
    all_periods = get_unique_periods(df)
    if len(all_periods) < 2:
        st.warning("⚠️ Il faut au moins deux périodes dans les données pour effectuer une comparaison.")
        st.stop()

    col1, col2, col3 = st.columns(3)
    with col1:
        selected_period_1 = st.selectbox("Période de Référence (P1)", all_periods, index=0, key="p1_global")
    with col2:
        selected_period_2 = st.selectbox("Période de Comparaison 1 (P2)", all_periods, index=1, key="p2_global")
    with col3:
        selected_period_3 = st.selectbox("Période de Comparaison 2 (P3)", all_periods, index=2 if len(all_periods) > 2 else 1, key="p3_global")

    if len(set([selected_period_1, selected_period_2, selected_period_3])) < 2:
        st.error("Veuillez sélectionner au moins deux périodes différentes.")
        st.stop()

    st.divider()

    show_b2b_d2c = st.checkbox("Afficher le détail B2B/D2C", value=False)

    # --- Zone d'Analyse ---
    col_run, col_export = st.columns(2)
    if col_run.button("Lancer l'analyse", use_container_width=True, type="primary"):
        with st.spinner("Génération de l'analyse en cours..."):
            st.session_state.analysis_results = generate_comparative_analysis(df, selected_period_1, selected_period_2, selected_period_3, AMOUNT_COL)
    
    if 'analysis_results' in st.session_state:
        analysis_results = st.session_state.analysis_results
        
        indicator_groups = {
            "CNS & Units": {"indicators": ["CNS", "CNS D2C", "CNS B2B", "Units", "Units D2C", "Units B2B"], "color": "#1f77b4"},
            "Inbound": {"indicators": ["Inbound"], "color": "#ff7f0e"},
            "E&O": {"indicators": ["E&O"], "color": "#2ca02c"},
            "Physical Distribution": {"indicators": ["PD", "PD D2C", "PD B2B", "PE", "PE D2C", "PE B2B", "Outbound", "Outbound D2C", "Outbound B2B"], "color": "#9467bd"}, # Changed color from red
            "OLC": {"indicators": ["OLC"], "color": "#8c564b"},
            "Total SC Costs": {"indicators": ["Total SC costs"], "color": "#e377c2"}
        }

        html_buffer = create_html_export(analysis_results, selected_period_1, selected_period_2, selected_period_3, indicator_groups, show_b2b_d2c)
        col_export.download_button(
            label="Exporter en HTML",
            data=html_buffer,
            file_name=f"Analyse_{selected_period_1}_vs_{selected_period_2}_{selected_period_3}.html",
            mime="text/html",
            use_container_width=True
        )

        st.header("Synthèse de la Performance")

        for group_title, group_info in indicator_groups.items():
            indicators = group_info['indicators']
            color = group_info['color']
            indicators_to_display = indicators
            if not show_b2b_d2c:
                indicators_to_display = [ind for ind in indicators if "B2B" not in ind and "D2C" not in ind]

            if any(ind in analysis_results for ind in indicators_to_display):
                with st.expander(f"**{group_title}**", expanded=False):
                    for indicator in indicators_to_display:
                        if indicator in analysis_results:
                            display_indicator_analysis(indicator, analysis_results[indicator], color, selected_period_1, selected_period_2, selected_period_3)

# --- Onglet ANALYSE PAR PAYS ---
with country_tab:
    st.header("Analyse par pays")
    st.markdown("Sélectionnez un pays et deux périodes pour une analyse ciblée.")

    # --- Filtre Pays ---
    all_countries = sorted(df['Country'].unique())
    selected_country_for_analysis = st.selectbox("Choisissez un Pays", all_countries, index=0)

    # Filtrer le dataframe pour le pays sélectionné
    country_df = df[df['Country'] == selected_country_for_analysis].copy()

    # --- Filtres de Période pour l'analyse par pays ---
    all_periods_country = get_unique_periods(country_df)
    if len(all_periods_country) < 2:
        st.warning("⚠️ Il faut au moins deux périodes dans les données pour ce pays pour effectuer une comparaison.")
    else:
        col1_country, col2_country, col3_country = st.columns(3)
        with col1_country:
            p1_country = st.selectbox("Période de Référence (P1)", all_periods_country, index=0, key="p1_country")
        with col2_country:
            p2_country = st.selectbox("Période de Comparaison 1 (P2)", all_periods_country, index=1, key="p2_country")
        with col3_country:
            p3_country = st.selectbox("Période de Comparaison 2 (P3)", all_periods_country, index=2 if len(all_periods_country) > 2 else 1, key="p3_country")

        if len(set([p1_country, p2_country, p3_country])) < 2:
            st.error("Veuillez sélectionner au moins deux périodes différentes pour le pays.")
        else:
            st.divider()
            
            show_b2b_d2c_country = st.checkbox("Afficher le détail B2B/D2C", value=False, key="b2b_d2c_country")

            if st.button("Lancer l'analyse par pays", use_container_width=True, type="primary", key="run_country_analysis"):
                with st.spinner("Génération de l'analyse pour le pays..."):
                    st.session_state.country_analysis_results = generate_comparative_analysis(country_df, p1_country, p2_country, p3_country, AMOUNT_COL)

            if 'country_analysis_results' in st.session_state:
                country_analysis_results = st.session_state.country_analysis_results
                
                indicator_groups_country = {
                    "CNS & Units": {"indicators": ["CNS", "CNS D2C", "CNS B2B", "Units", "Units D2C", "Units B2B"], "color": "#1f77b4"},
                    "Inbound": {"indicators": ["Inbound"], "color": "#ff7f0e"},
                    "E&O": {"indicators": ["E&O"], "color": "#2ca02c"},
                    "Physical Distribution": {"indicators": ["PD", "PD D2C", "PD B2B", "PE", "PE D2C", "PE B2B", "Outbound", "Outbound D2C", "Outbound B2B"], "color": "#9467bd"},
                    "OLC": {"indicators": ["OLC"], "color": "#8c564b"},
                    "Total SC Costs": {"indicators": ["Total SC costs"], "color": "#e377c2"}
                }

                st.header(f"Synthèse de la Performance pour {selected_country_for_analysis}")

                for group_title, group_info in indicator_groups_country.items():
                    indicators = group_info['indicators']
                    color = group_info['color']
                    
                    indicators_to_display_country = indicators
                    if not show_b2b_d2c_country:
                        indicators_to_display_country = [ind for ind in indicators if "B2B" not in ind and "D2C" not in ind]

                    if any(ind in country_analysis_results for ind in indicators_to_display_country):
                        with st.expander(f"**{group_title}**", expanded=False):
                            for indicator in indicators_to_display_country:
                                if indicator in country_analysis_results:
                                    display_indicator_analysis(indicator, country_analysis_results[indicator], color, p1_country, p2_country, p3_country, analysis_type='country')

# --- Onglet WW DYNAMIQUE ---
with ww_tab:
    st.header("WW Dynamique")
    
    st.subheader("Filtres")
    col1, col2, col3 = st.columns(3)
    with col1:
        selected_zone = st.multiselect("Zone", sorted(df['Zone'].unique()), key="ww_zone")
    with col2:
        selected_country = st.multiselect("Pays", sorted(df['Country'].unique()), key="ww_country")
    with col3:
        selected_division = st.multiselect("Division", sorted(df['Division'].unique()), key="ww_division")

    filtered_df = df.copy()
    if selected_zone: filtered_df = filtered_df[filtered_df['Zone'].isin(selected_zone)]
    if selected_country: filtered_df = filtered_df[filtered_df['Country'].isin(selected_country)]
    if selected_division: filtered_df = filtered_df[filtered_df['Division'].isin(selected_division)]

    st.subheader("Sélection des Périodes")
    all_periods_ww = get_unique_periods(filtered_df)
    selected_periods_ww = st.multiselect("Choisissez 3 périodes", all_periods_ww, max_selections=3, key="ww_periods")

    if len(selected_periods_ww) == 3:
        try:
            selected_periods_ww.sort()
            result_df = calculate_ww_dynamique_table(filtered_df, selected_periods_ww, AMOUNT_COL)
            
            st.subheader("Options d'affichage")
            show_details = st.checkbox("Afficher les détails B2B / D2C", value=True)
            if not show_details:
                rows_to_hide = [idx for idx in result_df.index if "B2B" in idx or "D2C" in idx]
                result_df = result_df.drop(rows_to_hide)

            st.subheader("Résultats")
            def style_table(df_to_style):
                bold_categories = ["Units", "CNS", "Inbound", "E&O", "PD", "OLC"]
                def apply_row_styles(row):
                    styles = [''] * len(row)
                    if row.name == "Total SC costs": styles = ['font-weight: bold; color: red;'] * len(row)
                    elif row.name in bold_categories: styles = ['font-weight: bold;'] * len(row)
                    elif "B2B" in str(row.name) or "D2C" in str(row.name): styles = ['color: #777;'] * len(row)
                    return styles
                styler = df_to_style.style.apply(apply_row_styles, axis=1)
                styler.format("{:,.0f}", na_rep="")
                return styler
            st.dataframe(style_table(result_df), use_container_width=True)
        except Exception as e:
            st.error(f"Une erreur est survenue lors du calcul : {e}")
    elif len(selected_periods_ww) > 0:
        st.warning("Veuillez sélectionner exactement 3 périodes.")
    else:
        st.info("Appliquez des filtres et sélectionnez 3 périodes pour générer le tableau.")

# --- Onglet CHATBOT ---
with chatbot_tab:
    st.header("Chatbot")
    st.markdown("En cours de developpement par les équipes l'Oréal GPT")
    
    api_key = st.text_input("Entrez votre clé API", type="password", key="api_key_chatbot", help="Votre clé API n'est pas stockée.")

    user_question = st.text_area("Votre question :", key="user_question_chatbot", placeholder="Ex: Quel est le coût total pour la France ?")

    if st.button("Poser la question", use_container_width=True, type="primary", key="ask_chatbot"):
        if not api_key:
            st.warning("Veuillez entrer votre clé API pour continuer.")
        elif not user_question:
            st.warning("Veuillez poser une question.")
        else:
            with st.spinner("Réflexion en cours..."):
                response = get_chatbot_response(df, user_question, api_key=api_key)
                st.markdown(response)

# --- Onglet CLUSTERING ---
with clustering_tab:
    st.header("Clustering")
    st.markdown("Groupez les pays avec des profils financiers similaires.")

    # Filtres pour le clustering
    all_periods_clustering = get_unique_periods(df)
    col1_clust, col2_clust, col3_clust = st.columns(3)
    with col1_clust:
        selected_period_clustering = st.selectbox("Période d'analyse", all_periods_clustering, key="period_clustering")
    with col2_clust:
        # Nous devons identifier les indicateurs disponibles. Pour le moment, utilisons une liste fixe.
        # Idéalement, cette liste devrait être dynamique.
        all_indicators = ["CNS", "Inbound", "E&O", "PD", "OLC", "Total SC costs"]
        selected_features_clustering = st.multiselect("Indicateurs pour le clustering", all_indicators, key="features_clustering")
    with col3_clust:
        n_clusters = st.number_input("Nombre de groupes (clusters)", min_value=2, max_value=10, value=3, key="n_clusters")

    if st.button("Lancer le clustering", use_container_width=True, type="primary", key="run_clustering"):
        if not selected_features_clustering:
            st.warning("Veuillez sélectionner au moins un indicateur.")
        elif not selected_period_clustering:
            st.warning("Veuillez sélectionner une période.")
        else:
            with st.spinner("Calcul des clusters en cours..."):
                result_df, fig_or_error_msg = perform_clustering(
                    df, 
                    selected_features_clustering, 
                    n_clusters, 
                    selected_period_clustering,
                    AMOUNT_COL
                )
                
                if result_df is not None:
                    st.subheader("Résultats du Clustering")
                    col_res1, col_res2 = st.columns([2, 3])
                    with col_res1:
                        st.dataframe(result_df, use_container_width=True)
                    with col_res2:
                        st.plotly_chart(fig_or_error_msg, use_container_width=True)
                else:
                    st.error(fig_or_error_msg)


# --- Onglet FORECAST ---
with forecast_tab:
    st.header("Forecast")
    st.markdown("Estimez les coûts futurs basés sur les tendances historiques.")

    # --- Filtres ---
    st.subheader("Filtres")
    col1_filter, col2_filter, col3_filter, col4_filter = st.columns(4)
    with col1_filter:
        selected_countries_forecast = st.multiselect("Pays", sorted(df_full['Country'].unique()), key="forecast_country")
    with col2_filter:
        selected_zones_forecast = st.multiselect("Zone", sorted(df_full['Zone'].unique()), key="forecast_zone")
    with col3_filter:
        selected_divisions_forecast = st.multiselect("Division", sorted(df_full['Division'].unique()), key="forecast_division")
    with col4_filter:
        period_types = ['MOIS REEL', 'CUMUL REEL', 'ANNUEL TEND.']
        selected_period_type_forecast = st.selectbox("Type de période", period_types, key="forecast_period_type")

    # --- Paramètres de la prévision ---
    st.subheader("Paramètres")
    col1_param, col2_param = st.columns(2)
    with col1_param:
        all_indicators_forecast = ["CNS", "Inbound", "E&O", "PD", "OLC", "Total SC costs"]
        selected_indicator_forecast = st.selectbox("Indicateur à prévoir", all_indicators_forecast, key="indicator_forecast")
    with col2_param:
        forecast_periods = st.number_input("Nombre de mois à prévoir", min_value=1, max_value=36, value=12, key="periods_forecast")

    if st.button("Générer la prévision", use_container_width=True, type="primary", key="run_forecast"):
        with st.spinner("Génération de la prévision en cours..."):
            # Filtrage initial des données pour optimiser la mémoire
            df_to_filter = df_full
            if selected_countries_forecast:
                df_to_filter = df_to_filter[df_to_filter['Country'].isin(selected_countries_forecast)]
            if selected_zones_forecast:
                df_to_filter = df_to_filter[df_to_filter['Zone'].isin(selected_zones_forecast)]
            if selected_divisions_forecast:
                df_to_filter = df_to_filter[df_to_filter['Division'].isin(selected_divisions_forecast)]

            # Séparation des données réelles et budget à partir du dataframe pré-filtré
            df_real = df_to_filter[df_to_filter['PERIOD/HBRT'].str.contains(selected_period_type_forecast, case=False, na=False)].copy()
            df_budget = df_to_filter[df_to_filter['PERIOD/HBRT'].str.contains("BUDGET", case=False, na=False)].copy()

            fig, forecast_df_or_error = generate_forecast(
                df_real,
                df_budget,
                selected_indicator_forecast,
                forecast_periods,
                AMOUNT_COL
            )

            if fig is not None:
                st.subheader("Résultats de la prévision")
                st.plotly_chart(fig, use_container_width=True)
                # Appliquer le formatage uniquement aux colonnes numériques
                numeric_cols = forecast_df_or_error.select_dtypes(include=np.number).columns.tolist()
                st.dataframe(forecast_df_or_error.style.format("{:,.1f}", subset=numeric_cols), use_container_width=True)
            else:
                st.error(forecast_df_or_error)

# --- Bouton de réinitialisation en bas de la sidebar ---
if st.session_state.data_loaded:
    with st.sidebar:
        # Use a container with custom CSS to push the button to the bottom
        st.markdown("""
            <style>
                .sidebar-footer {
                    position: absolute;
                    bottom: 20px;
                    width: 90%;
                }
            </style>
        """, unsafe_allow_html=True)
        
        with st.container():
            st.markdown('<div class="sidebar-footer">', unsafe_allow_html=True)
            if st.button("🔄 Réinitialiser les données", key="reset_bottom", use_container_width=True):
                # Reset session state variables
                st.session_state.data_loaded = False
                st.session_state.selected_month = 'Tous les mois'
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
