from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """-ZDB8ar-5OHK1_lIVOmc1DauSS9m25Q8T-7eaXpFLFM="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """-ZDB8ar-5OHK1_lIVOmc1DauSS9m25Q8T-7eaXpFLFM="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_share_links(
    request: Request,
    db: Session,
):

    query = db.query(models.ShareLinks)

    share_links_all = query.all()
    share_links_all = (
        [new_data.to_dict() for new_data in share_links_all]
        if share_links_all
        else share_links_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"share_links_all": share_links_all},
    }
    return res


async def get_share_links_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShareLinks)
    query = query.filter(and_(models.ShareLinks.id == id))

    share_links_one = query.first()

    share_links_one = (
        (
            share_links_one.to_dict()
            if hasattr(share_links_one, "to_dict")
            else vars(share_links_one)
        )
        if share_links_one
        else share_links_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"share_links_one": share_links_one},
    }
    return res


async def post_share_links(
    request: Request,
    db: Session,
    raw_data: schemas.PostShareLinks,
):
    file_id: Union[int, float] = raw_data.file_id
    token: str = raw_data.token
    access_type: str = raw_data.access_type
    password_hash: str = raw_data.password_hash
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "token": token,
        "file_id": file_id,
        "access_type": access_type,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
        "password_hash": password_hash,
    }
    new_share_links = models.ShareLinks(**record_to_be_added)
    db.add(new_share_links)
    db.commit()
    db.refresh(new_share_links)
    share_links_inserted_record = new_share_links.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"share_links_inserted_record": share_links_inserted_record},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_share_links_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutShareLinksId,
):
    id: str = raw_data.id
    file_id: Union[int, float] = raw_data.file_id
    token: str = raw_data.token
    access_type: str = raw_data.access_type
    password_hash: str = raw_data.password_hash
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ShareLinks)
    query = query.filter(and_(models.ShareLinks.id == id))
    share_links_edited_record = query.first()

    if share_links_edited_record:
        for key, value in {
            "id": id,
            "token": token,
            "file_id": file_id,
            "access_type": access_type,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
            "password_hash": password_hash,
        }.items():
            setattr(share_links_edited_record, key, value)

        db.commit()

        db.refresh(share_links_edited_record)

        share_links_edited_record = (
            share_links_edited_record.to_dict()
            if hasattr(share_links_edited_record, "to_dict")
            else vars(share_links_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"share_links_edited_record": share_links_edited_record},
    }
    return res


async def delete_share_links_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShareLinks)
    query = query.filter(and_(models.ShareLinks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        share_links_deleted = record_to_delete.to_dict()
    else:
        share_links_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"share_links_deleted": share_links_deleted},
    }
    return res


async def get_storage_quota_events(
    request: Request,
    db: Session,
):

    query = db.query(models.StorageQuotaEvents)

    storage_quota_events_all = query.all()
    storage_quota_events_all = (
        [new_data.to_dict() for new_data in storage_quota_events_all]
        if storage_quota_events_all
        else storage_quota_events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"storage_quota_events_all": storage_quota_events_all},
    }
    return res


async def get_storage_quota_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StorageQuotaEvents)
    query = query.filter(and_(models.StorageQuotaEvents.id == id))

    storage_quota_events_one = query.first()

    storage_quota_events_one = (
        (
            storage_quota_events_one.to_dict()
            if hasattr(storage_quota_events_one, "to_dict")
            else vars(storage_quota_events_one)
        )
        if storage_quota_events_one
        else storage_quota_events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"storage_quota_events_one": storage_quota_events_one},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def get_files(
    request: Request,
    db: Session,
):

    query = db.query(models.Files)

    files_all = query.all()
    files_all = (
        [new_data.to_dict() for new_data in files_all] if files_all else files_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"files_all": files_all},
    }
    return res


async def get_files_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Files)
    query = query.filter(and_(models.Files.id == id))

    files_one = query.first()

    files_one = (
        (files_one.to_dict() if hasattr(files_one, "to_dict") else vars(files_one))
        if files_one
        else files_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"files_one": files_one},
    }
    return res


async def post_files(
    request: Request,
    db: Session,
    raw_data: schemas.PostFiles,
):
    owner_id: Union[int, float] = raw_data.owner_id
    file_name: str = raw_data.file_name
    file_size_bytes: Union[int, float] = raw_data.file_size_bytes
    mime_type: str = raw_data.mime_type
    storage_path: str = raw_data.storage_path
    upload_status: str = raw_data.upload_status
    download_count: Union[int, float] = raw_data.download_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "owner_id": owner_id,
        "file_name": file_name,
        "mime_type": mime_type,
        "storage_path": storage_path,
        "created_at_dt": created_at_dt,
        "upload_status": upload_status,
        "download_count": download_count,
        "file_size_bytes": file_size_bytes,
    }
    new_files = models.Files(**record_to_be_added)
    db.add(new_files)
    db.commit()
    db.refresh(new_files)
    files_inserted_record = new_files.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"files_inserted_record": files_inserted_record},
    }
    return res


async def put_files_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFilesId,
):
    id: str = raw_data.id
    owner_id: Union[int, float] = raw_data.owner_id
    file_name: str = raw_data.file_name
    file_size_bytes: Union[int, float] = raw_data.file_size_bytes
    mime_type: str = raw_data.mime_type
    storage_path: str = raw_data.storage_path
    upload_status: str = raw_data.upload_status
    download_count: Union[int, float] = raw_data.download_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Files)
    query = query.filter(and_(models.Files.id == id))
    files_edited_record = query.first()

    if files_edited_record:
        for key, value in {
            "id": id,
            "owner_id": owner_id,
            "file_name": file_name,
            "mime_type": mime_type,
            "storage_path": storage_path,
            "created_at_dt": created_at_dt,
            "upload_status": upload_status,
            "download_count": download_count,
            "file_size_bytes": file_size_bytes,
        }.items():
            setattr(files_edited_record, key, value)

        db.commit()

        db.refresh(files_edited_record)

        files_edited_record = (
            files_edited_record.to_dict()
            if hasattr(files_edited_record, "to_dict")
            else vars(files_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"files_edited_record": files_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_file_share_permissions(
    request: Request,
    db: Session,
):

    query = db.query(models.FileSharePermissions)

    file_share_permissions_all = query.all()
    file_share_permissions_all = (
        [new_data.to_dict() for new_data in file_share_permissions_all]
        if file_share_permissions_all
        else file_share_permissions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"file_share_permissions_all": file_share_permissions_all},
    }
    return res


async def get_file_share_permissions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FileSharePermissions)
    query = query.filter(and_(models.FileSharePermissions.id == id))

    file_share_permissions_one = query.first()

    file_share_permissions_one = (
        (
            file_share_permissions_one.to_dict()
            if hasattr(file_share_permissions_one, "to_dict")
            else vars(file_share_permissions_one)
        )
        if file_share_permissions_one
        else file_share_permissions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"file_share_permissions_one": file_share_permissions_one},
    }
    return res


async def get_transfer_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.TransferLogs)

    transfer_logs_all = query.all()
    transfer_logs_all = (
        [new_data.to_dict() for new_data in transfer_logs_all]
        if transfer_logs_all
        else transfer_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transfer_logs_all": transfer_logs_all},
    }
    return res


async def get_transfer_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TransferLogs)
    query = query.filter(and_(models.TransferLogs.id == id))

    transfer_logs_one = query.first()

    transfer_logs_one = (
        (
            transfer_logs_one.to_dict()
            if hasattr(transfer_logs_one, "to_dict")
            else vars(transfer_logs_one)
        )
        if transfer_logs_one
        else transfer_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transfer_logs_one": transfer_logs_one},
    }
    return res


async def post_transfer_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostTransferLogs,
):
    file_id: Union[int, float] = raw_data.file_id
    user_id: Union[int, float] = raw_data.user_id
    transfer_type: str = raw_data.transfer_type
    avg_speed_bps: Union[int, float] = raw_data.avg_speed_bps
    duration_ms: Union[int, float] = raw_data.duration_ms
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    record_to_be_added = {
        "file_id": file_id,
        "user_id": user_id,
        "duration_ms": duration_ms,
        "avg_speed_bps": avg_speed_bps,
        "transfer_type": transfer_type,
        "completed_at_dt": completed_at_dt,
    }
    new_transfer_logs = models.TransferLogs(**record_to_be_added)
    db.add(new_transfer_logs)
    db.commit()
    db.refresh(new_transfer_logs)
    transfer_logs_inserted_record = new_transfer_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transfer_logs_inserted_record": transfer_logs_inserted_record},
    }
    return res


async def put_transfer_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTransferLogsId,
):
    id: str = raw_data.id
    file_id: Union[int, float] = raw_data.file_id
    user_id: Union[int, float] = raw_data.user_id
    transfer_type: str = raw_data.transfer_type
    avg_speed_bps: Union[int, float] = raw_data.avg_speed_bps
    duration_ms: Union[int, float] = raw_data.duration_ms
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    query = db.query(models.TransferLogs)
    query = query.filter(and_(models.TransferLogs.id == id))
    transfer_logs_edited_record = query.first()

    if transfer_logs_edited_record:
        for key, value in {
            "id": id,
            "file_id": file_id,
            "user_id": user_id,
            "duration_ms": duration_ms,
            "avg_speed_bps": avg_speed_bps,
            "transfer_type": transfer_type,
            "completed_at_dt": completed_at_dt,
        }.items():
            setattr(transfer_logs_edited_record, key, value)

        db.commit()

        db.refresh(transfer_logs_edited_record)

        transfer_logs_edited_record = (
            transfer_logs_edited_record.to_dict()
            if hasattr(transfer_logs_edited_record, "to_dict")
            else vars(transfer_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transfer_logs_edited_record": transfer_logs_edited_record},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    related_file_id: Union[int, float] = raw_data.related_file_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_read": is_read,
        "message": message,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "related_file_id": related_file_id,
        "notification_type": notification_type,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def post_storage_quota_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostStorageQuotaEvents,
):
    user_id: Union[int, float] = raw_data.user_id
    event_type: str = raw_data.event_type
    old_quota_bytes: Union[int, float] = raw_data.old_quota_bytes
    new_quota_bytes: Union[int, float] = raw_data.new_quota_bytes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "event_type": event_type,
        "created_at_dt": created_at_dt,
        "new_quota_bytes": new_quota_bytes,
        "old_quota_bytes": old_quota_bytes,
    }
    new_storage_quota_events = models.StorageQuotaEvents(**record_to_be_added)
    db.add(new_storage_quota_events)
    db.commit()
    db.refresh(new_storage_quota_events)
    storage_quota_events_inserted_record = new_storage_quota_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "storage_quota_events_inserted_record": storage_quota_events_inserted_record
        },
    }
    return res


async def put_storage_quota_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStorageQuotaEventsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    event_type: str = raw_data.event_type
    old_quota_bytes: Union[int, float] = raw_data.old_quota_bytes
    new_quota_bytes: Union[int, float] = raw_data.new_quota_bytes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StorageQuotaEvents)
    query = query.filter(and_(models.StorageQuotaEvents.id == id))
    storage_quota_events_edited_record = query.first()

    if storage_quota_events_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "event_type": event_type,
            "created_at_dt": created_at_dt,
            "new_quota_bytes": new_quota_bytes,
            "old_quota_bytes": old_quota_bytes,
        }.items():
            setattr(storage_quota_events_edited_record, key, value)

        db.commit()

        db.refresh(storage_quota_events_edited_record)

        storage_quota_events_edited_record = (
            storage_quota_events_edited_record.to_dict()
            if hasattr(storage_quota_events_edited_record, "to_dict")
            else vars(storage_quota_events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "storage_quota_events_edited_record": storage_quota_events_edited_record
        },
    }
    return res


async def delete_storage_quota_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StorageQuotaEvents)
    query = query.filter(and_(models.StorageQuotaEvents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        storage_quota_events_deleted = record_to_delete.to_dict()
    else:
        storage_quota_events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"storage_quota_events_deleted": storage_quota_events_deleted},
    }
    return res


async def post_file_share_permissions(
    request: Request,
    db: Session,
    raw_data: schemas.PostFileSharePermissions,
):
    share_link_id: Union[int, float] = raw_data.share_link_id
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "share_link_id": share_link_id,
    }
    new_file_share_permissions = models.FileSharePermissions(**record_to_be_added)
    db.add(new_file_share_permissions)
    db.commit()
    db.refresh(new_file_share_permissions)
    file_share_permissions_inserted_record = new_file_share_permissions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "file_share_permissions_inserted_record": file_share_permissions_inserted_record
        },
    }
    return res


async def put_file_share_permissions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFileSharePermissionsId,
):
    id: str = raw_data.id
    share_link_id: Union[int, float] = raw_data.share_link_id
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.FileSharePermissions)
    query = query.filter(and_(models.FileSharePermissions.id == id))
    file_share_permissions_edited_record = query.first()

    if file_share_permissions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "share_link_id": share_link_id,
        }.items():
            setattr(file_share_permissions_edited_record, key, value)

        db.commit()

        db.refresh(file_share_permissions_edited_record)

        file_share_permissions_edited_record = (
            file_share_permissions_edited_record.to_dict()
            if hasattr(file_share_permissions_edited_record, "to_dict")
            else vars(file_share_permissions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "file_share_permissions_edited_record": file_share_permissions_edited_record
        },
    }
    return res


async def delete_file_share_permissions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FileSharePermissions)
    query = query.filter(and_(models.FileSharePermissions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        file_share_permissions_deleted = record_to_delete.to_dict()
    else:
        file_share_permissions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"file_share_permissions_deleted": file_share_permissions_deleted},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    related_file_id: Union[int, float] = raw_data.related_file_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "message": message,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "related_file_id": related_file_id,
            "notification_type": notification_type,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def delete_files_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Files)
    query = query.filter(and_(models.Files.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        files_deleted = record_to_delete.to_dict()
    else:
        files_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"files_deleted": files_deleted},
    }
    return res


async def delete_transfer_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TransferLogs)
    query = query.filter(and_(models.TransferLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        transfer_logs_deleted = record_to_delete.to_dict()
    else:
        transfer_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transfer_logs_deleted": transfer_logs_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJ3aWphbGFsNzAwQG9jdXNlci5jb20iLCAidXNlcl9pZCI6ICIyYzFiN2YxZjE0Yzc0MzM3Yjk3YjhjY2RlYzY0OTc3MSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICIyYzFiN2YxZjE0Yzc0MzM3Yjk3YjhjY2RlYzY0OTc3MSIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MjI5MTg0NiwgImV4cGlyeV90aW1lIjogMTc4MjI5MTg0Nn3vlrpToIX3uNsybia1XIxTu-er7Ax8mzna5qqyZXu2Tn5FV-OvoLInWGM5S_74YUvspiADdOq0Zea_wk2YgRQE",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_4a96d1de9d474ea2a7134b6cfad267c8",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_file_chunks(
    request: Request,
    db: Session,
):

    query = db.query(models.FileChunks)

    file_chunks_all = query.all()
    file_chunks_all = (
        [new_data.to_dict() for new_data in file_chunks_all]
        if file_chunks_all
        else file_chunks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"file_chunks_all": file_chunks_all},
    }
    return res


async def get_file_chunks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FileChunks)
    query = query.filter(and_(models.FileChunks.id == id))

    file_chunks_one = query.first()

    file_chunks_one = (
        (
            file_chunks_one.to_dict()
            if hasattr(file_chunks_one, "to_dict")
            else vars(file_chunks_one)
        )
        if file_chunks_one
        else file_chunks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"file_chunks_one": file_chunks_one},
    }
    return res


async def post_file_chunks(
    request: Request,
    db: Session,
    raw_data: schemas.PostFileChunks,
):
    file_id: Union[int, float] = raw_data.file_id
    chunk_index: Union[int, float] = raw_data.chunk_index
    chunk_size_bytes: Union[int, float] = raw_data.chunk_size_bytes
    storage_path: str = raw_data.storage_path
    is_uploaded: Union[int, float] = raw_data.is_uploaded
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "file_id": file_id,
        "chunk_index": chunk_index,
        "is_uploaded": is_uploaded,
        "storage_path": storage_path,
        "created_at_dt": created_at_dt,
        "chunk_size_bytes": chunk_size_bytes,
    }
    new_file_chunks = models.FileChunks(**record_to_be_added)
    db.add(new_file_chunks)
    db.commit()
    db.refresh(new_file_chunks)
    file_chunks_inserted_record = new_file_chunks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"file_chunks_inserted_record": file_chunks_inserted_record},
    }
    return res


async def put_file_chunks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFileChunksId,
):
    id: str = raw_data.id
    file_id: Union[int, float] = raw_data.file_id
    chunk_index: Union[int, float] = raw_data.chunk_index
    chunk_size_bytes: Union[int, float] = raw_data.chunk_size_bytes
    storage_path: str = raw_data.storage_path
    is_uploaded: Union[int, float] = raw_data.is_uploaded
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.FileChunks)
    query = query.filter(and_(models.FileChunks.id == id))
    file_chunks_edited_record = query.first()

    if file_chunks_edited_record:
        for key, value in {
            "id": id,
            "file_id": file_id,
            "chunk_index": chunk_index,
            "is_uploaded": is_uploaded,
            "storage_path": storage_path,
            "created_at_dt": created_at_dt,
            "chunk_size_bytes": chunk_size_bytes,
        }.items():
            setattr(file_chunks_edited_record, key, value)

        db.commit()

        db.refresh(file_chunks_edited_record)

        file_chunks_edited_record = (
            file_chunks_edited_record.to_dict()
            if hasattr(file_chunks_edited_record, "to_dict")
            else vars(file_chunks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"file_chunks_edited_record": file_chunks_edited_record},
    }
    return res


async def delete_file_chunks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FileChunks)
    query = query.filter(and_(models.FileChunks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        file_chunks_deleted = record_to_delete.to_dict()
    else:
        file_chunks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"file_chunks_deleted": file_chunks_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """-ZDB8ar-5OHK1_lIVOmc1DauSS9m25Q8T-7eaXpFLFM=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
