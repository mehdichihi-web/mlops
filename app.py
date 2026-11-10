
# ===== 1. Importer les bibliothèques =====
import os
from typing import Literal

import mlflow
import mlflow.sklearn
import pandas as pd

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


# ===== 2. Créer l'application =====
app = FastAPI(title="API Churn")


# ===== 3. Lire la configuration =====
TRACKING_URI = os.getenv(
    "MLFLOW_TRACKING_URI",
    "sqlite:///mlflow.db"
)

MODEL_URI = os.getenv(
    "MODEL_URI",
    "models:/churn-model@champion"
)


# ===== 4. Charger le modèle au démarrage =====
mlflow.set_tracking_uri(TRACKING_URI)

try:
    model = mlflow.sklearn.load_model(MODEL_URI)
    print(f"Modèle chargé depuis : {MODEL_URI}")

except Exception as e:
    raise RuntimeError(
        f"Erreur lors du chargement du modèle : {e}"
    )


# ===== 5. Décrire les données attendues =====
class Client(BaseModel):
    age: int = Field(gt=0)
    salaire: float = Field(ge=0)
    abonnement: Literal["Basique", "Standard", "Premium"]
    anciennete: float = Field(ge=0)
    consommation: float = Field(ge=0)


# ===== 6. Route /health =====
@app.get("/health")
def health():
    return {
        "status": "ok",
        "message": "API Churn opérationnelle"
    }


# ===== 7. Route /predict =====
@app.post("/predict")
def predict(client: Client):

    try:
        # a) Transformer les données en DataFrame
        ligne = pd.DataFrame([client.model_dump()])

        # b) Encoder la variable abonnement
        ligne = pd.get_dummies(ligne)

        # c) Réorganiser les colonnes comme lors de l'entraînement
        ligne = ligne.reindex(
            columns=model.feature_names_in_,
            fill_value=0
        )

        # d) Effectuer la prédiction
        resultat = int(model.predict(ligne)[0])

        # e) Retourner le résultat
        return {
            "churn": resultat,
            "message": (
                "Le client va partir"
                if resultat == 1
                else "Le client reste"
            )
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la prédiction : {str(e)}"
        )
