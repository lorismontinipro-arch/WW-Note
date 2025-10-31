# Script pour corriger le chargement CSV avec colonnes dupliquées
import pandas as pd

def clean_loaded_dataframe(df):
    """
    Nettoie un DataFrame chargé depuis un CSV :
    - Supprime les colonnes vides
    - Gère les colonnes dupliquées
    - Corrige les noms de colonnes avec caractères spéciaux
    - Convertit les montants avec virgule en décimale
    """
    # 1. Supprimer les colonnes totalement vides
    df = df.dropna(axis=1, how='all')
    
    # 2. Supprimer les lignes totalement vides
    df = df.dropna(axis=0, how='all')
    
    # 3. Gérer les colonnes dupliquées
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
    
    # 4. Corriger le nom de la colonne avec caractère spécial
    df.columns = df.columns.str.replace('MontantconsolidŽsurunmois', 'Montant consolidé sur un mois', regex=False)
    df.columns = df.columns.str.replace('Montant consolidŽ sur un mois', 'Montant consolidé sur un mois', regex=False)
    
    # 5. Identifier et convertir les colonnes de montants (avec virgules)
    amount_col = 'Montant consolidé sur un mois'
    if amount_col in df.columns:
        try:
            # Remplacer les virgules par des points et convertir en float
            df[amount_col] = df[amount_col].astype(str).str.replace(',', '.', regex=False)
            df[amount_col] = pd.to_numeric(df[amount_col], errors='coerce')
        except:
            pass
    
    # 6. Nettoyer les colonnes de texte
    text_cols = df.select_dtypes(include=['object']).columns
    for col in text_cols:
        try:
            df[col] = df[col].astype(str).str.strip()
        except:
            pass
    
    return df


def load_csv_with_multi_encoding(file_path_or_buffer):
    """Charge un CSV en essayant plusieurs encodages et séparateurs"""
    encodings = ['utf-8', 'windows-1252', 'latin-1', 'cp1252', 'iso-8859-1']
    
    for encoding in encodings:
        for sep in [';', ',', '\t']:
            try:
                if isinstance(file_path_or_buffer, str):
                    df = pd.read_csv(file_path_or_buffer, encoding=encoding, sep=sep, on_bad_lines='skip')
                else:
                    file_path_or_buffer.seek(0)
                    df = pd.read_csv(file_path_or_buffer, encoding=encoding, sep=sep, on_bad_lines='skip')
                
                # Vérifier si on a des données valides
                if not df.empty and len(df.columns) > 1:
                    # Nettoyer le DataFrame
                    df = clean_loaded_dataframe(df)
                    print(f"✅ Fichier chargé ! (Encodage: {encoding}, Séparateur: '{sep}')")
                    return df
            except (UnicodeDecodeError, pd.errors.ParserError):
                continue
            except Exception:
                continue
    
    print("❌ Impossible de charger le fichier")
    return None


# Test avec votre fichier
if __name__ == "__main__":
    df = load_csv_with_multi_encoding("Data test/WW Test.csv")
    if df is not None:
        print(f"\nColonnes: {list(df.columns)}")
        print(f"Shape: {df.shape}")
        print(f"\nPremières lignes:\n{df.head()}")
