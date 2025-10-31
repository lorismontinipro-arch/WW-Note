from google import genai

# Crée le client avec ta clé API Google
client = genai.Client(api_key="AIzaSyBGVIflvNOFxQJOzYqO5SoKHlRSPR2vFxY")

# Lister les modèles disponibles
models = client.models.list()  # Retourne une liste d'objets Model

for model in models:
    print(model.name)          # Nom du modèle à utiliser dans generate_content
    # print(model.display_name) # Optionnel : nom lisible
response = client.generate_content(
    model="gemini-2.5",  # Remplace par un modèle qui apparaît dans client.models.list()
    prompt="Explique-moi le tri à bulles."
)
print(response.text)
