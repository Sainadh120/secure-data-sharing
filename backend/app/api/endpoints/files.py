import os
import io
from datetime import datetime
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.dependencies import get_current_user
from app.core.crypto import encrypt_data, decrypt_data
from app.models.user import User
from app.models.file_record import FileRecord
from app.models.data_sharing import DataAccessPermission
from app.crud import user as user_crud

# Define the directory where uploaded files will be stored
UPLOAD_DIR = "uploaded_files"
os.makedirs(UPLOAD_DIR, exist_ok=True)

router = APIRouter()

@router.post("/upload")
def upload_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Encrypts any uploaded file, stores it, and saves its metadata to the database."""
    contents = file.file.read()
    encrypted_contents = encrypt_data(contents)

    # Store the encrypted file physically with a unique name to avoid conflicts
    stored_filename = f"{current_user.id}_{datetime.utcnow().timestamp()}_{file.filename}.enc"
    file_path = os.path.join(UPLOAD_DIR, stored_filename)
    with open(file_path, "wb") as f:
        f.write(encrypted_contents)

    # Save metadata to the database, now including the stored_filename
    db_file_record = FileRecord(
        filename=file.filename,
        stored_filename=stored_filename,  # <-- IMPROVEMENT: Save the unique name
        file_type=file.content_type,
        size_bytes=file.size,
        owner_id=current_user.id
    )
    db.add(db_file_record)
    db.commit()
    
    return {"message": f"File '{file.filename}' uploaded securely."}

@router.get("/download/{file_id}")
def download_file(
    file_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Allows a user to download a file.
    It decrypts the file content before sending it.
    Access is granted if the user is the owner or the file has been shared with them.
    """
    # 1. Find the file record in the database
    file_record = db.query(FileRecord).filter(FileRecord.id == file_id).first()
    if not file_record:
        raise HTTPException(status_code=404, detail="File not found.")

    # 2. Check for authorization
    is_owner = file_record.owner_id == current_user.id
    is_shared = db.query(DataAccessPermission).filter_by(file_id=file_id, shared_with_user_id=current_user.id).first() is not None

    if not (is_owner or is_shared):
        raise HTTPException(status_code=403, detail="Not authorized to download this file.")

    # 3. Read the encrypted file from disk
    file_path = os.path.join(UPLOAD_DIR, file_record.stored_filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=500, detail="File is missing from storage. Please contact an administrator.")

    with open(file_path, "rb") as f:
        encrypted_data = f.read()

    # 4. Decrypt the file content
    try:
        decrypted_data = decrypt_data(encrypted_data)
    except Exception:
        raise HTTPException(status_code=500, detail="Failed to decrypt the file.")

    # 5. Stream the decrypted content to the user
    return StreamingResponse(
        io.BytesIO(decrypted_data),
        media_type="application/octet-stream",
        headers={"Content-Disposition": f"attachment; filename={file_record.filename}"}
    )


@router.get("/list")
def list_my_files(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Lists all files owned by the current user."""
    files = db.query(FileRecord).filter(FileRecord.owner_id == current_user.id).order_by(FileRecord.upload_date.desc()).all()
    return files

@router.get("/shared-with-me")
def list_shared_files(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Lists all files shared with the current user."""
    permissions = db.query(DataAccessPermission).filter(DataAccessPermission.shared_with_user_id == current_user.id).all()
    shared_files_details = []
    for perm in permissions:
        file_record = db.query(FileRecord).filter(FileRecord.id == perm.file_id).first()
        if file_record:
            owner = db.query(User).filter(User.id == file_record.owner_id).first()
            shared_files_details.append({
                "id": file_record.id,
                "filename": file_record.filename,
                "file_type": file_record.file_type,
                "size_bytes": file_record.size_bytes,
                "upload_date": file_record.upload_date,
                "shared_by": owner.username if owner else "Unknown"
            })
    return shared_files_details

@router.post("/share/{file_id}")
def share_file(
    file_id: int,
    recipient_username: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Shares a file with another registered user."""
    file_record = db.query(FileRecord).filter(FileRecord.id == file_id, FileRecord.owner_id == current_user.id).first()
    if not file_record:
        raise HTTPException(status_code=404, detail="File not found or you are not the owner.")

    recipient = user_crud.get_user_by_username(db, username=recipient_username)
    if not recipient:
        raise HTTPException(status_code=404, detail=f"User '{recipient_username}' not found.")
    
    if recipient.id == current_user.id:
        raise HTTPException(status_code=400, detail="You cannot share a file with yourself.")

    existing_perm = db.query(DataAccessPermission).filter_by(file_id=file_id, shared_with_user_id=recipient.id).first()
    if existing_perm:
        raise HTTPException(status_code=400, detail=f"File already shared with '{recipient_username}'.")

    permission = DataAccessPermission(file_id=file_id, shared_with_user_id=recipient.id)
    db.add(permission)
    db.commit()
    
    return {"message": f"File '{file_record.filename}' successfully shared with '{recipient_username}'."}

@router.delete("/delete/{file_id}")
def delete_file(
    file_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Deletes a file record from the DB and the corresponding encrypted file from storage."""
    file_record = db.query(FileRecord).filter(FileRecord.id == file_id, FileRecord.owner_id == current_user.id).first()
    if not file_record:
        raise HTTPException(status_code=404, detail="File not found or you are not the owner.")
    
    # IMPROVEMENT: Directly use the stored_filename from the DB record
    file_path = os.path.join(UPLOAD_DIR, file_record.stored_filename)
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except OSError as e:
        # In a production system, you would log this error more formally
        print(f"Error removing physical file {file_path}: {e}")
        raise HTTPException(status_code=500, detail="Could not remove file from storage.")

    db.delete(file_record)
    db.commit()
    
    return {"message": f"File '{file_record.filename}' deleted successfully."}
