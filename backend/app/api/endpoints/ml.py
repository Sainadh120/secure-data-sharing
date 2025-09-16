import os
import pickle
import io
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Dict, Any

from app.database import get_db
from app.dependencies import get_current_user
from app.schemas.model_registry import ModelRegistryCreate, ModelRegistryResponse
from app.crud import model_registry, data_sharing
from app.models.user import User
from app.core.crypto import decrypt_data

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

# --- Directories ---
UPLOAD_DIR = "uploaded_files"
MODEL_DIR = "saved_models"
os.makedirs(MODEL_DIR, exist_ok=True)

router = APIRouter()

# --- Pydantic Schemas for Requests ---
class PredictionRequest(BaseModel):
    data: Dict[str, Any]

# --- Helper Function to Load Datasets (with sharing permission check) ---
def load_decrypted_csv(username: str, user_id: int, filename: str, db: Session) -> pd.DataFrame:
    """
    Loads a decrypted CSV, checking if the user is the owner or has been granted access.
    """
    # First, check if the current user is the owner of the file.
    owner_path = os.path.join(UPLOAD_DIR, f"{username}_{filename}.enc")
    if os.path.exists(owner_path):
        encrypted_path = owner_path
    else:
        # If not the owner, search for the file among all users and check for sharing permission.
        all_users = db.query(User).all()
        found_owner_username = None
        for u in all_users:
            potential_path = os.path.join(UPLOAD_DIR, f"{u.username}_{filename}.enc")
            if os.path.exists(potential_path):
                # File exists, now check if the current user has permission to access it.
                has_permission = data_sharing.check_access_permission(db, user_id=user_id, owner_username=u.username, filename=filename)
                if has_permission:
                    found_owner_username = u.username
                    break
        
        if not found_owner_username:
             raise HTTPException(status_code=403, detail=f"Dataset '{filename}' not found or you do not have permission to access it.")
        
        encrypted_path = os.path.join(UPLOAD_DIR, f"{found_owner_username}_{filename}.enc")

    # Decrypt and load the data from the determined path.
    with open(encrypted_path, "rb") as f:
        encrypted_data = f.read()
    
    decrypted_data = decrypt_data(encrypted_data)
    
    try:
        df = pd.read_csv(io.BytesIO(decrypted_data))
        return df
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse CSV file: {e}")

# --- API Endpoints ---
@router.post("/train", response_model=ModelRegistryResponse)
def train_and_register_model(
    model_name: str = Query(...),
    dataset_filename: str = Query(...),
    target_column: str = Query(...),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    """
    Loads a dataset, trains a model, saves it, and registers it in the database.
    """
    # ✅ UPDATED to pass user_id and db session for permission checking
    df = load_decrypted_csv(current_user.username, current_user.id, dataset_filename, db)

    if target_column not in df.columns:
        raise HTTPException(status_code=400, detail=f"Target column '{target_column}' not found in dataset.")

    # Simple feature engineering: use only numeric columns for this example
    numeric_features = df.select_dtypes(include=['number']).columns.drop(target_column, errors='ignore')
    if len(numeric_features) == 0:
        raise HTTPException(status_code=400, detail="No numeric features found for training.")

    X = df[numeric_features]
    y = df[target_column]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    model = LogisticRegression(max_iter=200)
    model.fit(X_train, y_train)

    accuracy = accuracy_score(y_test, model.predict(X_test))
    model_filename = f"{current_user.username}_{model_name}.pkl"
    model_path = os.path.join(MODEL_DIR, model_filename)

    with open(model_path, "wb") as f:
        pickle.dump(model, f)

    model_in = ModelRegistryCreate(name=model_name, accuracy=accuracy)
    saved_model = model_registry.create_model(db, model=model_in, owner_id=current_user.id, model_path=model_path)
    
    return saved_model

@router.post("/predict/{model_id}")
def predict_with_model(
    model_id: int,
    request: PredictionRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    """
    Loads a registered model and makes a prediction.
    """
    db_model = model_registry.get_model_by_id(db, model_id=model_id)
    if not db_model or db_model.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Model not found or you don't have access.")

    try:
        with open(db_model.model_path, "rb") as f:
            model = pickle.load(f)
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="Model file is missing from storage.")

    try:
        input_df = pd.DataFrame([request.data])
        input_df = input_df[model.feature_names_in_] 
        prediction = model.predict(input_df)
        
        prediction_result = prediction[0] 

        return {"model_id": model_id, "model_name": db_model.name, "input": request.data, "prediction": prediction_result}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Prediction failed: {e}. Ensure input has features: {model.feature_names_in_.tolist()}")

@router.get("/models", response_model=list[ModelRegistryResponse])
def list_my_models(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    """
    List all models for the current user.
    """
    return model_registry.get_models_by_user(db, owner_id=current_user.id)

@router.delete("/models/{model_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_model(
    model_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    """
    Delete a model by ID, ensuring it belongs to the current user.
    """
    db_model = model_registry.get_model_by_id(db, model_id=model_id)
    if not db_model or db_model.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Model not found")
    
    # Also remove the physical model file
    if os.path.exists(db_model.model_path):
        os.remove(db_model.model_path)
        
    model_registry.delete_model(db, model_id=model_id)
    return {"ok": True}

