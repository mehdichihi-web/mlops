
# ===== 1. Importer les bibliothèques =====
import mlflow
import mlflow.sklearn
import pandas as pd

from mlflow import MlflowClient
from sklearn.ensemble import RandomForestClassifier

# ===== 2. Se connecter au serveur MLflow =====
# Serveur MLflow lancé avec Docker Compose
mlflow.set_tracking_uri("http://localhost:5000")

# Définir l'expérience
mlflow.set_experiment("churn-docker")

# ===== 3. Lire et préparer les données =====
df = pd.read_csv("churn_data.csv")

# Séparer les variables explicatives et la cible
X = pd.get_dummies(
    df.drop(columns=["churn"]),
    columns=["abonnement"]
)

y = df["churn"]

# ===== 4. Entraîner le modèle =====
modele = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

# ===== 5. Enregistrer le modèle dans MLflow Registry =====
with mlflow.start_run() as run:

    # Entraîner le modèle
    modele.fit(X, y)

    # Enregistrer le modèle
    mlflow.sklearn.log_model(
        sk_model=modele,
        name="model",
        registered_model_name="churn-model",
        serialization_format="cloudpickle"
    )

    print(f"Run ID : {run.info.run_id}")

# ===== 6. Attribuer l'alias champion =====
client = MlflowClient()

# Récupérer les versions du modèle
versions = client.search_model_versions(
    "name='churn-model'"
)

# Récupérer la version créée par ce run
version = next(
    v.version for v in versions
    if v.run_id == run.info.run_id
)

# Attribuer l'alias champion
client.set_registered_model_alias(
    name="churn-model",
    alias="champion",
    version=version
)

print(
    f"Version {version} de churn-model "
    "enregistrée avec l'alias champion"
)
