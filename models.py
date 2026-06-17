from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class FileChunks(Base):
    __tablename__ = "file_chunks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    file_id = Column(Integer)
    chunk_index = Column(Integer)
    chunk_size_bytes = Column(Integer)
    storage_path = Column(String)
    is_uploaded = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class FileSharePermissions(Base):
    __tablename__ = "file_share_permissions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    share_link_id = Column(Integer)
    user_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Files(Base):
    __tablename__ = "files"

    id = Column(Integer, primary_key=True, autoincrement=True)
    owner_id = Column(Integer)
    file_name = Column(String)
    file_size_bytes = Column(Integer)
    mime_type = Column(String)
    storage_path = Column(String)
    upload_status = Column(String)
    download_count = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    notification_type = Column(String)
    message = Column(String)
    is_read = Column(Integer)
    related_file_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ShareLinks(Base):
    __tablename__ = "share_links"

    id = Column(Integer, primary_key=True, autoincrement=True)
    file_id = Column(Integer)
    token = Column(String)
    access_type = Column(String)
    password_hash = Column(String, nullable=True)
    expires_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StorageQuotaEvents(Base):
    __tablename__ = "storage_quota_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    event_type = Column(String)
    old_quota_bytes = Column(Integer)
    new_quota_bytes = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TransferLogs(Base):
    __tablename__ = "transfer_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    file_id = Column(Integer)
    user_id = Column(Integer, nullable=True)
    transfer_type = Column(String)
    avg_speed_bps = Column(Integer, nullable=True)
    duration_ms = Column(Integer, nullable=True)
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


