from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class FileChunks(BaseModel):
    file_id: int
    chunk_index: int
    chunk_size_bytes: int
    storage_path: str
    is_uploaded: int
    created_at_dt: Optional[Any]=None


class ReadFileChunks(BaseModel):
    file_id: int
    chunk_index: int
    chunk_size_bytes: int
    storage_path: str
    is_uploaded: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FileSharePermissions(BaseModel):
    share_link_id: int
    user_id: int
    created_at_dt: Optional[Any]=None


class ReadFileSharePermissions(BaseModel):
    share_link_id: int
    user_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Files(BaseModel):
    owner_id: int
    file_name: str
    file_size_bytes: int
    mime_type: str
    storage_path: str
    upload_status: str
    download_count: int
    created_at_dt: Optional[Any]=None


class ReadFiles(BaseModel):
    owner_id: int
    file_name: str
    file_size_bytes: int
    mime_type: str
    storage_path: str
    upload_status: str
    download_count: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    notification_type: str
    message: str
    is_read: int
    related_file_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    notification_type: str
    message: str
    is_read: int
    related_file_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ShareLinks(BaseModel):
    file_id: int
    token: str
    access_type: str
    password_hash: Optional[str]=None
    expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadShareLinks(BaseModel):
    file_id: int
    token: str
    access_type: str
    password_hash: Optional[str]=None
    expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StorageQuotaEvents(BaseModel):
    user_id: int
    event_type: str
    old_quota_bytes: int
    new_quota_bytes: int
    created_at_dt: Optional[Any]=None


class ReadStorageQuotaEvents(BaseModel):
    user_id: int
    event_type: str
    old_quota_bytes: int
    new_quota_bytes: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TransferLogs(BaseModel):
    file_id: int
    user_id: Optional[Union[int, float]]=None
    transfer_type: str
    avg_speed_bps: Optional[Union[int, float]]=None
    duration_ms: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None


class ReadTransferLogs(BaseModel):
    file_id: int
    user_id: Optional[Union[int, float]]=None
    transfer_type: str
    avg_speed_bps: Optional[Union[int, float]]=None
    duration_ms: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostShareLinks(BaseModel):
    file_id: int = Field(...)
    token: str = Field(..., max_length=128)
    access_type: str = Field(..., max_length=20)
    password_hash: Optional[str]=None
    expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutShareLinksId(BaseModel):
    id: str = Field(..., max_length=100)
    file_id: int = Field(...)
    token: str = Field(..., max_length=128)
    access_type: str = Field(..., max_length=20)
    password_hash: Optional[str]=None
    expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFiles(BaseModel):
    owner_id: int = Field(...)
    file_name: str = Field(..., max_length=255)
    file_size_bytes: int = Field(...)
    mime_type: str = Field(..., max_length=100)
    storage_path: str = Field(..., max_length=100)
    upload_status: str = Field(..., max_length=20)
    download_count: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFilesId(BaseModel):
    id: str = Field(..., max_length=100)
    owner_id: int = Field(...)
    file_name: str = Field(..., max_length=255)
    file_size_bytes: int = Field(...)
    mime_type: str = Field(..., max_length=100)
    storage_path: str = Field(..., max_length=100)
    upload_status: str = Field(..., max_length=20)
    download_count: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTransferLogs(BaseModel):
    file_id: int = Field(...)
    user_id: Optional[int]=None
    transfer_type: str = Field(..., max_length=20)
    avg_speed_bps: Optional[int]=None
    duration_ms: Optional[int]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTransferLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    file_id: int = Field(...)
    user_id: Optional[int]=None
    transfer_type: str = Field(..., max_length=20)
    avg_speed_bps: Optional[int]=None
    duration_ms: Optional[int]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    message: str = Field(..., max_length=100)
    is_read: Union[int, float] = Field(...)
    related_file_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStorageQuotaEvents(BaseModel):
    user_id: Union[int, float] = Field(...)
    event_type: str = Field(..., max_length=30)
    old_quota_bytes: Union[int, float] = Field(...)
    new_quota_bytes: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStorageQuotaEventsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    event_type: str = Field(..., max_length=30)
    old_quota_bytes: Union[int, float] = Field(...)
    new_quota_bytes: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFileSharePermissions(BaseModel):
    share_link_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFileSharePermissionsId(BaseModel):
    id: str = Field(..., max_length=100)
    share_link_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    message: str = Field(..., max_length=100)
    is_read: Union[int, float] = Field(...)
    related_file_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFileChunks(BaseModel):
    file_id: Union[int, float] = Field(...)
    chunk_index: Union[int, float] = Field(...)
    chunk_size_bytes: Union[int, float] = Field(...)
    storage_path: str = Field(..., max_length=100)
    is_uploaded: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFileChunksId(BaseModel):
    id: str = Field(..., max_length=100)
    file_id: Union[int, float] = Field(...)
    chunk_index: Union[int, float] = Field(...)
    chunk_size_bytes: Union[int, float] = Field(...)
    storage_path: str = Field(..., max_length=100)
    is_uploaded: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetShareLinksIdQueryParams(BaseModel):
    """Query parameter validation for get_share_links_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteShareLinksIdQueryParams(BaseModel):
    """Query parameter validation for delete_share_links_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStorageQuotaEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_storage_quota_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFilesIdQueryParams(BaseModel):
    """Query parameter validation for get_files_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFileSharePermissionsIdQueryParams(BaseModel):
    """Query parameter validation for get_file_share_permissions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTransferLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_transfer_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStorageQuotaEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_storage_quota_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFileSharePermissionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_file_share_permissions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_files_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTransferLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_transfer_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFileChunksIdQueryParams(BaseModel):
    """Query parameter validation for get_file_chunks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFileChunksIdQueryParams(BaseModel):
    """Query parameter validation for delete_file_chunks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
