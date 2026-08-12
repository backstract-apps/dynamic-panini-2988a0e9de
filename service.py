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
    if isinstance(date_string, datetime):
        return date_string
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


async def get_programs(
    request: Request,
    db: Session,
):

    query = db.query(models.Programs)

    programs_all = query.all()
    programs_all = (
        [new_data.to_dict() for new_data in programs_all]
        if programs_all
        else programs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"programs_all": programs_all},
    }
    return res


async def get_user_progress(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProgress)

    user_progress_all = query.all()
    user_progress_all = (
        [new_data.to_dict() for new_data in user_progress_all]
        if user_progress_all
        else user_progress_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_all": user_progress_all},
    }
    return res


async def get_workout_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.WorkoutLogs)

    workout_logs_all = query.all()
    workout_logs_all = (
        [new_data.to_dict() for new_data in workout_logs_all]
        if workout_logs_all
        else workout_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workout_logs_all": workout_logs_all},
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

    secret_key = """Yqto2BOghqc4VowzwU37MiMu9JwYc6ZpJP1qnoNKj30="""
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

    secret_key = """Yqto2BOghqc4VowzwU37MiMu9JwYc6ZpJP1qnoNKj30="""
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


async def get_programs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Programs)
    query = query.filter(and_(models.Programs.id == id))

    programs_one = query.first()

    programs_one = (
        (
            programs_one.to_dict()
            if hasattr(programs_one, "to_dict")
            else vars(programs_one)
        )
        if programs_one
        else programs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"programs_one": programs_one},
    }
    return res


async def post_programs(
    request: Request,
    db: Session,
    raw_data: schemas.PostPrograms,
):
    title: str = raw_data.title
    description: str = raw_data.description
    difficulty_level: str = raw_data.difficulty_level
    target_tier: str = raw_data.target_tier
    trainer_id: Union[int, float] = raw_data.trainer_id
    exercises: str = raw_data.exercises
    thumbnail_url: str = raw_data.thumbnail_url
    is_published: Union[int, float] = raw_data.is_published
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "exercises": exercises,
        "trainer_id": trainer_id,
        "description": description,
        "target_tier": target_tier,
        "is_published": is_published,
        "created_at_dt": created_at_dt,
        "thumbnail_url": thumbnail_url,
        "updated_at_dt": updated_at_dt,
        "difficulty_level": difficulty_level,
    }
    new_programs = models.Programs(**record_to_be_added)
    db.add(new_programs)
    db.commit()
    db.refresh(new_programs)
    programs_inserted_record = new_programs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"programs_inserted_record": programs_inserted_record},
    }
    return res


async def put_programs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProgramsId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    description: str = raw_data.description
    difficulty_level: str = raw_data.difficulty_level
    target_tier: str = raw_data.target_tier
    trainer_id: Union[int, float] = raw_data.trainer_id
    exercises: str = raw_data.exercises
    thumbnail_url: str = raw_data.thumbnail_url
    is_published: Union[int, float] = raw_data.is_published
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Programs)
    query = query.filter(and_(models.Programs.id == id))
    programs_edited_record = query.first()

    if programs_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "exercises": exercises,
            "trainer_id": trainer_id,
            "description": description,
            "target_tier": target_tier,
            "is_published": is_published,
            "created_at_dt": created_at_dt,
            "thumbnail_url": thumbnail_url,
            "updated_at_dt": updated_at_dt,
            "difficulty_level": difficulty_level,
        }.items():
            setattr(programs_edited_record, key, value)

        db.commit()

        db.refresh(programs_edited_record)

        programs_edited_record = (
            programs_edited_record.to_dict()
            if hasattr(programs_edited_record, "to_dict")
            else vars(programs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"programs_edited_record": programs_edited_record},
    }
    return res


async def delete_programs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Programs)
    query = query.filter(and_(models.Programs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        programs_deleted = record_to_delete.to_dict()
    else:
        programs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"programs_deleted": programs_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJkaXZ5ZXNobXVyZGFyaXlhMDJAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiYTIyYmFjZWE0NzgxNDk1MDgwYTlhNmJlOWY1ZjMwYTYiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiRElWWUVTSE1VUkRBUklZQSIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4NzE1MDUzMiwgImV4cGlyeV90aW1lIjogMTc4NzE1MDUzMn2nm4sBQ7gcltIdccZJKi4Xtpwk2kfx3mK2J3VAVu__Hp9m2XBY60ahCw_C1mAlR202U4ebo0f67nM12NY4kWwB",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_06ccb08884c444b2a0ddf07ea2879505",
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


async def get_user_progress_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProgress)
    query = query.filter(and_(models.UserProgress.id == id))

    user_progress_one = query.first()

    user_progress_one = (
        (
            user_progress_one.to_dict()
            if hasattr(user_progress_one, "to_dict")
            else vars(user_progress_one)
        )
        if user_progress_one
        else user_progress_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_one": user_progress_one},
    }
    return res


async def post_user_progress(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProgress,
):
    user_id: Union[int, float] = raw_data.user_id
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)
    weight_kg: float = raw_data.weight_kg
    body_fat_percent: float = raw_data.body_fat_percent
    measurements: str = raw_data.measurements
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "user_id": user_id,
        "weight_kg": weight_kg,
        "measurements": measurements,
        "created_at_dt": created_at_dt,
        "recorded_at_dt": recorded_at_dt,
        "body_fat_percent": body_fat_percent,
    }
    new_user_progress = models.UserProgress(**record_to_be_added)
    db.add(new_user_progress)
    db.commit()
    db.refresh(new_user_progress)
    user_progress_inserted_record = new_user_progress.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_inserted_record": user_progress_inserted_record},
    }
    return res


async def put_user_progress_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProgressId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)
    weight_kg: float = raw_data.weight_kg
    body_fat_percent: float = raw_data.body_fat_percent
    measurements: str = raw_data.measurements
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserProgress)
    query = query.filter(and_(models.UserProgress.id == id))
    user_progress_edited_record = query.first()

    if user_progress_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "user_id": user_id,
            "weight_kg": weight_kg,
            "measurements": measurements,
            "created_at_dt": created_at_dt,
            "recorded_at_dt": recorded_at_dt,
            "body_fat_percent": body_fat_percent,
        }.items():
            setattr(user_progress_edited_record, key, value)

        db.commit()

        db.refresh(user_progress_edited_record)

        user_progress_edited_record = (
            user_progress_edited_record.to_dict()
            if hasattr(user_progress_edited_record, "to_dict")
            else vars(user_progress_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_edited_record": user_progress_edited_record},
    }
    return res


async def delete_user_progress_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProgress)
    query = query.filter(and_(models.UserProgress.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_progress_deleted = record_to_delete.to_dict()
    else:
        user_progress_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_deleted": user_progress_deleted},
    }
    return res


async def get_workout_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WorkoutLogs)
    query = query.filter(and_(models.WorkoutLogs.id == id))

    workout_logs_one = query.first()

    workout_logs_one = (
        (
            workout_logs_one.to_dict()
            if hasattr(workout_logs_one, "to_dict")
            else vars(workout_logs_one)
        )
        if workout_logs_one
        else workout_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workout_logs_one": workout_logs_one},
    }
    return res


async def get_trainers(
    request: Request,
    db: Session,
):

    query = db.query(models.Trainers)

    trainers_all = query.all()
    trainers_all = (
        [new_data.to_dict() for new_data in trainers_all]
        if trainers_all
        else trainers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trainers_all": trainers_all},
    }
    return res


async def post_workout_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostWorkoutLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    program_id: Union[int, float] = raw_data.program_id
    session_date_dt: str = convert_to_datetime(raw_data.session_date_dt)
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    notes: str = raw_data.notes
    exercises_completed: str = raw_data.exercises_completed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "user_id": user_id,
        "program_id": program_id,
        "created_at_dt": created_at_dt,
        "session_date_dt": session_date_dt,
        "duration_minutes": duration_minutes,
        "exercises_completed": exercises_completed,
    }
    new_workout_logs = models.WorkoutLogs(**record_to_be_added)
    db.add(new_workout_logs)
    db.commit()
    db.refresh(new_workout_logs)
    workout_logs_inserted_record = new_workout_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workout_logs_inserted_record": workout_logs_inserted_record},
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


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_memberships(
    request: Request,
    db: Session,
):

    query = db.query(models.Memberships)

    memberships_all = query.all()
    memberships_all = (
        [new_data.to_dict() for new_data in memberships_all]
        if memberships_all
        else memberships_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memberships_all": memberships_all},
    }
    return res


async def get_memberships_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Memberships)
    query = query.filter(and_(models.Memberships.id == id))

    memberships_one = query.first()

    memberships_one = (
        (
            memberships_one.to_dict()
            if hasattr(memberships_one, "to_dict")
            else vars(memberships_one)
        )
        if memberships_one
        else memberships_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memberships_one": memberships_one},
    }
    return res


async def post_memberships(
    request: Request,
    db: Session,
    raw_data: schemas.PostMemberships,
):
    user_id: Union[int, float] = raw_data.user_id
    plan_name: str = raw_data.plan_name
    plan_tier: str = raw_data.plan_tier
    price_monthly: float = raw_data.price_monthly
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    status: str = raw_data.status
    payment_reference: str = raw_data.payment_reference
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "plan_name": plan_name,
        "plan_tier": plan_tier,
        "end_date_dt": end_date_dt,
        "created_at_dt": created_at_dt,
        "price_monthly": price_monthly,
        "start_date_dt": start_date_dt,
        "payment_reference": payment_reference,
    }
    new_memberships = models.Memberships(**record_to_be_added)
    db.add(new_memberships)
    db.commit()
    db.refresh(new_memberships)
    memberships_inserted_record = new_memberships.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memberships_inserted_record": memberships_inserted_record},
    }
    return res


async def put_memberships_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMembershipsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    plan_name: str = raw_data.plan_name
    plan_tier: str = raw_data.plan_tier
    price_monthly: float = raw_data.price_monthly
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    status: str = raw_data.status
    payment_reference: str = raw_data.payment_reference
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Memberships)
    query = query.filter(and_(models.Memberships.id == id))
    memberships_edited_record = query.first()

    if memberships_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "plan_name": plan_name,
            "plan_tier": plan_tier,
            "end_date_dt": end_date_dt,
            "created_at_dt": created_at_dt,
            "price_monthly": price_monthly,
            "start_date_dt": start_date_dt,
            "payment_reference": payment_reference,
        }.items():
            setattr(memberships_edited_record, key, value)

        db.commit()

        db.refresh(memberships_edited_record)

        memberships_edited_record = (
            memberships_edited_record.to_dict()
            if hasattr(memberships_edited_record, "to_dict")
            else vars(memberships_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memberships_edited_record": memberships_edited_record},
    }
    return res


async def delete_memberships_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Memberships)
    query = query.filter(and_(models.Memberships.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        memberships_deleted = record_to_delete.to_dict()
    else:
        memberships_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memberships_deleted": memberships_deleted},
    }
    return res


async def get_trainers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Trainers)
    query = query.filter(and_(models.Trainers.id == id))

    trainers_one = query.first()

    trainers_one = (
        (
            trainers_one.to_dict()
            if hasattr(trainers_one, "to_dict")
            else vars(trainers_one)
        )
        if trainers_one
        else trainers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trainers_one": trainers_one},
    }
    return res


async def post_trainers(
    request: Request,
    db: Session,
    raw_data: schemas.PostTrainers,
):
    full_name: str = raw_data.full_name
    bio: str = raw_data.bio
    specialties: str = raw_data.specialties
    certifications: str = raw_data.certifications
    photo_url: str = raw_data.photo_url
    email: str = raw_data.email
    is_active: Union[int, float] = raw_data.is_active
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "email": email,
        "full_name": full_name,
        "is_active": is_active,
        "photo_url": photo_url,
        "sort_order": sort_order,
        "specialties": specialties,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "certifications": certifications,
    }
    new_trainers = models.Trainers(**record_to_be_added)
    db.add(new_trainers)
    db.commit()
    db.refresh(new_trainers)
    trainers_inserted_record = new_trainers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trainers_inserted_record": trainers_inserted_record},
    }
    return res


async def put_trainers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTrainersId,
):
    id: str = raw_data.id
    full_name: str = raw_data.full_name
    bio: str = raw_data.bio
    specialties: str = raw_data.specialties
    certifications: str = raw_data.certifications
    photo_url: str = raw_data.photo_url
    email: str = raw_data.email
    is_active: Union[int, float] = raw_data.is_active
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Trainers)
    query = query.filter(and_(models.Trainers.id == id))
    trainers_edited_record = query.first()

    if trainers_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "email": email,
            "full_name": full_name,
            "is_active": is_active,
            "photo_url": photo_url,
            "sort_order": sort_order,
            "specialties": specialties,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "certifications": certifications,
        }.items():
            setattr(trainers_edited_record, key, value)

        db.commit()

        db.refresh(trainers_edited_record)

        trainers_edited_record = (
            trainers_edited_record.to_dict()
            if hasattr(trainers_edited_record, "to_dict")
            else vars(trainers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trainers_edited_record": trainers_edited_record},
    }
    return res


async def delete_trainers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Trainers)
    query = query.filter(and_(models.Trainers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        trainers_deleted = record_to_delete.to_dict()
    else:
        trainers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trainers_deleted": trainers_deleted},
    }
    return res


async def get_contact_inquiries(
    request: Request,
    db: Session,
):

    query = db.query(models.ContactInquiries)

    contact_inquiries_all = query.all()
    contact_inquiries_all = (
        [new_data.to_dict() for new_data in contact_inquiries_all]
        if contact_inquiries_all
        else contact_inquiries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_inquiries_all": contact_inquiries_all},
    }
    return res


async def get_contact_inquiries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ContactInquiries)
    query = query.filter(and_(models.ContactInquiries.id == id))

    contact_inquiries_one = query.first()

    contact_inquiries_one = (
        (
            contact_inquiries_one.to_dict()
            if hasattr(contact_inquiries_one, "to_dict")
            else vars(contact_inquiries_one)
        )
        if contact_inquiries_one
        else contact_inquiries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_inquiries_one": contact_inquiries_one},
    }
    return res


async def post_contact_inquiries(
    request: Request,
    db: Session,
    raw_data: schemas.PostContactInquiries,
):
    name: str = raw_data.name
    email: str = raw_data.email
    phone: str = raw_data.phone
    inquiry_type: str = raw_data.inquiry_type
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    responded_at_dt: str = convert_to_datetime(raw_data.responded_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "email": email,
        "phone": phone,
        "is_read": is_read,
        "message": message,
        "inquiry_type": inquiry_type,
        "created_at_dt": created_at_dt,
        "responded_at_dt": responded_at_dt,
    }
    new_contact_inquiries = models.ContactInquiries(**record_to_be_added)
    db.add(new_contact_inquiries)
    db.commit()
    db.refresh(new_contact_inquiries)
    contact_inquiries_inserted_record = new_contact_inquiries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "contact_inquiries_inserted_record": contact_inquiries_inserted_record
        },
    }
    return res


async def put_contact_inquiries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutContactInquiriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    email: str = raw_data.email
    phone: str = raw_data.phone
    inquiry_type: str = raw_data.inquiry_type
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    responded_at_dt: str = convert_to_datetime(raw_data.responded_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ContactInquiries)
    query = query.filter(and_(models.ContactInquiries.id == id))
    contact_inquiries_edited_record = query.first()

    if contact_inquiries_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "email": email,
            "phone": phone,
            "is_read": is_read,
            "message": message,
            "inquiry_type": inquiry_type,
            "created_at_dt": created_at_dt,
            "responded_at_dt": responded_at_dt,
        }.items():
            setattr(contact_inquiries_edited_record, key, value)

        db.commit()

        db.refresh(contact_inquiries_edited_record)

        contact_inquiries_edited_record = (
            contact_inquiries_edited_record.to_dict()
            if hasattr(contact_inquiries_edited_record, "to_dict")
            else vars(contact_inquiries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_inquiries_edited_record": contact_inquiries_edited_record},
    }
    return res


async def put_workout_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWorkoutLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    program_id: Union[int, float] = raw_data.program_id
    session_date_dt: str = convert_to_datetime(raw_data.session_date_dt)
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    notes: str = raw_data.notes
    exercises_completed: str = raw_data.exercises_completed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.WorkoutLogs)
    query = query.filter(and_(models.WorkoutLogs.id == id))
    workout_logs_edited_record = query.first()

    if workout_logs_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "user_id": user_id,
            "program_id": program_id,
            "created_at_dt": created_at_dt,
            "session_date_dt": session_date_dt,
            "duration_minutes": duration_minutes,
            "exercises_completed": exercises_completed,
        }.items():
            setattr(workout_logs_edited_record, key, value)

        db.commit()

        db.refresh(workout_logs_edited_record)

        workout_logs_edited_record = (
            workout_logs_edited_record.to_dict()
            if hasattr(workout_logs_edited_record, "to_dict")
            else vars(workout_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workout_logs_edited_record": workout_logs_edited_record},
    }
    return res


async def delete_workout_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WorkoutLogs)
    query = query.filter(and_(models.WorkoutLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        workout_logs_deleted = record_to_delete.to_dict()
    else:
        workout_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workout_logs_deleted": workout_logs_deleted},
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


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    first_name: str = raw_data.first_name
    last_name: str = raw_data.last_name
    phone: str = raw_data.phone
    role: str = raw_data.role
    date_of_birth_dt: str = convert_to_datetime(raw_data.date_of_birth_dt)
    profile_photo_url: str = raw_data.profile_photo_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "role": role,
        "phone": phone,
        "user_id": user_id,
        "last_name": last_name,
        "first_name": first_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "date_of_birth_dt": date_of_birth_dt,
        "profile_photo_url": profile_photo_url,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    first_name: str = raw_data.first_name
    last_name: str = raw_data.last_name
    phone: str = raw_data.phone
    role: str = raw_data.role
    date_of_birth_dt: str = convert_to_datetime(raw_data.date_of_birth_dt)
    profile_photo_url: str = raw_data.profile_photo_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "phone": phone,
            "user_id": user_id,
            "last_name": last_name,
            "first_name": first_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "date_of_birth_dt": date_of_birth_dt,
            "profile_photo_url": profile_photo_url,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def delete_contact_inquiries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ContactInquiries)
    query = query.filter(and_(models.ContactInquiries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        contact_inquiries_deleted = record_to_delete.to_dict()
    else:
        contact_inquiries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_inquiries_deleted": contact_inquiries_deleted},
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
            """Yqto2BOghqc4VowzwU37MiMu9JwYc6ZpJP1qnoNKj30=""",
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
