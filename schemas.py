from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ContactInquiries(BaseModel):
    name: str
    email: str
    phone: Optional[str]=None
    inquiry_type: Optional[str]=None
    message: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    responded_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadContactInquiries(BaseModel):
    name: str
    email: str
    phone: Optional[str]=None
    inquiry_type: Optional[str]=None
    message: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    responded_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Memberships(BaseModel):
    user_id: Optional[Union[int, float]]=None
    plan_name: Optional[str]=None
    plan_tier: Optional[str]=None
    price_monthly: Optional[float]=None
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    status: Optional[str]=None
    payment_reference: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadMemberships(BaseModel):
    user_id: Optional[Union[int, float]]=None
    plan_name: Optional[str]=None
    plan_tier: Optional[str]=None
    price_monthly: Optional[float]=None
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    status: Optional[str]=None
    payment_reference: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    first_name: Optional[str]=None
    last_name: Optional[str]=None
    phone: Optional[str]=None
    role: Optional[str]=None
    date_of_birth_dt: Optional[Any]=None
    profile_photo_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    first_name: Optional[str]=None
    last_name: Optional[str]=None
    phone: Optional[str]=None
    role: Optional[str]=None
    date_of_birth_dt: Optional[Any]=None
    profile_photo_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Programs(BaseModel):
    title: str
    description: Optional[str]=None
    difficulty_level: Optional[str]=None
    target_tier: Optional[str]=None
    trainer_id: Optional[Union[int, float]]=None
    exercises: Optional[str]=None
    thumbnail_url: Optional[str]=None
    is_published: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPrograms(BaseModel):
    title: str
    description: Optional[str]=None
    difficulty_level: Optional[str]=None
    target_tier: Optional[str]=None
    trainer_id: Optional[Union[int, float]]=None
    exercises: Optional[str]=None
    thumbnail_url: Optional[str]=None
    is_published: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Trainers(BaseModel):
    full_name: str
    bio: Optional[str]=None
    specialties: Optional[str]=None
    certifications: Optional[str]=None
    photo_url: Optional[str]=None
    email: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadTrainers(BaseModel):
    full_name: str
    bio: Optional[str]=None
    specialties: Optional[str]=None
    certifications: Optional[str]=None
    photo_url: Optional[str]=None
    email: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProgress(BaseModel):
    user_id: Optional[Union[int, float]]=None
    recorded_at_dt: Optional[Any]=None
    weight_kg: Optional[float]=None
    body_fat_percent: Optional[float]=None
    measurements: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadUserProgress(BaseModel):
    user_id: Optional[Union[int, float]]=None
    recorded_at_dt: Optional[Any]=None
    weight_kg: Optional[float]=None
    body_fat_percent: Optional[float]=None
    measurements: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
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


class WorkoutLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    program_id: Optional[Union[int, float]]=None
    session_date_dt: Optional[Any]=None
    duration_minutes: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    exercises_completed: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadWorkoutLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    program_id: Optional[Union[int, float]]=None
    session_date_dt: Optional[Any]=None
    duration_minutes: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    exercises_completed: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPrograms(BaseModel):
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    difficulty_level: Optional[str]=None
    target_tier: Optional[str]=None
    trainer_id: Optional[int]=None
    exercises: Optional[str]=None
    thumbnail_url: Optional[str]=None
    is_published: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProgramsId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    difficulty_level: Optional[str]=None
    target_tier: Optional[str]=None
    trainer_id: Optional[int]=None
    exercises: Optional[str]=None
    thumbnail_url: Optional[str]=None
    is_published: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProgress(BaseModel):
    user_id: Optional[int]=None
    recorded_at_dt: Optional[str]=None
    weight_kg: Optional[Any]=None
    body_fat_percent: Optional[Any]=None
    measurements: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProgressId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[int]=None
    recorded_at_dt: Optional[str]=None
    weight_kg: Optional[Any]=None
    body_fat_percent: Optional[Any]=None
    measurements: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWorkoutLogs(BaseModel):
    user_id: Optional[int]=None
    program_id: Optional[int]=None
    session_date_dt: Optional[str]=None
    duration_minutes: Optional[int]=None
    notes: Optional[str]=None
    exercises_completed: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMemberships(BaseModel):
    user_id: Optional[int]=None
    plan_name: Optional[str]=None
    plan_tier: Optional[str]=None
    price_monthly: Optional[Any]=None
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    status: Optional[str]=None
    payment_reference: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMembershipsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[int]=None
    plan_name: Optional[str]=None
    plan_tier: Optional[str]=None
    price_monthly: Optional[Any]=None
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    status: Optional[str]=None
    payment_reference: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTrainers(BaseModel):
    full_name: str = Field(..., max_length=255)
    bio: Optional[str]=None
    specialties: Optional[str]=None
    certifications: Optional[str]=None
    photo_url: Optional[str]=None
    email: Optional[str]=None
    is_active: Optional[int]=None
    sort_order: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTrainersId(BaseModel):
    id: str = Field(..., max_length=100)
    full_name: str = Field(..., max_length=255)
    bio: Optional[str]=None
    specialties: Optional[str]=None
    certifications: Optional[str]=None
    photo_url: Optional[str]=None
    email: Optional[str]=None
    is_active: Optional[int]=None
    sort_order: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostContactInquiries(BaseModel):
    name: str = Field(..., max_length=255)
    email: str = Field(..., max_length=255)
    phone: Optional[str]=None
    inquiry_type: Optional[str]=None
    message: Optional[str]=None
    is_read: Optional[int]=None
    responded_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutContactInquiriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    email: str = Field(..., max_length=255)
    phone: Optional[str]=None
    inquiry_type: Optional[str]=None
    message: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    responded_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWorkoutLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    program_id: Optional[Union[int, float]]=None
    session_date_dt: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    exercises_completed: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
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



class PostProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    first_name: Optional[str]=None
    last_name: Optional[str]=None
    phone: Optional[str]=None
    role: Optional[str]=None
    date_of_birth_dt: Optional[str]=None
    profile_photo_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    first_name: Optional[str]=None
    last_name: Optional[str]=None
    phone: Optional[str]=None
    role: Optional[str]=None
    date_of_birth_dt: Optional[str]=None
    profile_photo_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetProgramsIdQueryParams(BaseModel):
    """Query parameter validation for get_programs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProgramsIdQueryParams(BaseModel):
    """Query parameter validation for delete_programs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProgressIdQueryParams(BaseModel):
    """Query parameter validation for get_user_progress_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProgressIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_progress_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWorkoutLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_workout_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMembershipsIdQueryParams(BaseModel):
    """Query parameter validation for get_memberships_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMembershipsIdQueryParams(BaseModel):
    """Query parameter validation for delete_memberships_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTrainersIdQueryParams(BaseModel):
    """Query parameter validation for get_trainers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTrainersIdQueryParams(BaseModel):
    """Query parameter validation for delete_trainers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetContactInquiriesIdQueryParams(BaseModel):
    """Query parameter validation for get_contact_inquiries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWorkoutLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_workout_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteContactInquiriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_contact_inquiries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
