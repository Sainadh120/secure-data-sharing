from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from .file_record import FileRecord

class DataAccessPermission(Base):
    """
    Represents a sharing permission in the database.
    Links a specific file to a user who has been granted access.
    """
    __tablename__ = "data_access_permissions"

    id = Column(Integer, primary_key=True, index=True)
    file_id = Column(Integer, ForeignKey("file_records.id"), nullable=False)
    shared_with_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    file = relationship("FileRecord", back_populates="shared_with")
    shared_with_user = relationship("User")

