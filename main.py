from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware

from sqlmodel import (
    SQLModel,
    create_engine,
    Session,
    select,
    Field
)

from typing import Optional

from dotenv import load_dotenv

from pydantic import BaseModel

import boto3
import os
import random

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL, echo=True)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

s3 = boto3.client(
    "s3",
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name=os.getenv("AWS_REGION")
)

BUCKET = os.getenv("S3_BUCKET")


# =========================
# MODELS
# =========================

class User(SQLModel, table=True):

    id: Optional[int] = Field(default=None, primary_key=True)

    username: str

    email: str

    password: str


class Category(SQLModel, table=True):

    id: Optional[int] = Field(default=None, primary_key=True)

    name: str


class Video(SQLModel, table=True):

    id: Optional[int] = Field(default=None, primary_key=True)

    title: str

    description: str

    video_url: str

    thumbnail_url: str

    user_id: int

    category_id: int


class Comment(SQLModel, table=True):

    id: Optional[int] = Field(default=None, primary_key=True)

    content: str

    user_id: int

    video_id: int


# =========================
# LOGIN MODEL
# =========================

class LoginData(BaseModel):

    email: str

    password: str


# =========================
# CREATE TABLES
# =========================

SQLModel.metadata.create_all(engine)


# =========================
# ROOT
# =========================

@app.get("/")
def root():

    return {
        "message": "API funcionando"
    }


# =========================
# USERS
# =========================

@app.post("/register")
def register(user: User):

    with Session(engine) as session:

        existing_user = session.exec(
            select(User).where(
                User.email == user.email
            )
        ).first()

        if existing_user:

            return {
                "message": "Email already exists"
            }

        session.add(user)

        session.commit()

        session.refresh(user)

        return {
            "message": "Register success",
            "user": user
        }


@app.post("/login")
def login(data: LoginData):

    with Session(engine) as session:

        statement = select(User).where(
            User.email == data.email,
            User.password == data.password
        )

        user = session.exec(statement).first()

        if not user:

            return {
                "message": "Invalid credentials"
            }

        return {
            "message": "Login success",
            "user": user
        }


# =========================
# VIDEOS
# =========================

@app.get("/videos")
def get_videos():

    with Session(engine) as session:

        videos = session.exec(
            select(Video)
        ).all()

        return videos


@app.post("/videos")
def create_video(video: Video):

    with Session(engine) as session:

        session.add(video)

        session.commit()

        session.refresh(video)

        return video


@app.get("/videos/{video_id}")
def get_video(video_id: int):

    with Session(engine) as session:

        video = session.get(
            Video,
            video_id
        )

        return video


@app.delete("/videos/{video_id}")
def delete_video(video_id: int):

    with Session(engine) as session:

        video = session.get(
            Video,
            video_id
        )

        if video:

            session.delete(video)

            session.commit()

        return {
            "message": "Video eliminado"
        }


# =========================
# COMMENTS
# =========================

@app.post("/comments")
def create_comment(comment: Comment):

    with Session(engine) as session:

        session.add(comment)

        session.commit()

        session.refresh(comment)

        return comment


@app.get("/comments/{video_id}")
def get_comments(video_id: int):

    with Session(engine) as session:

        comments = session.exec(
            select(Comment).where(
                Comment.video_id == video_id
            )
        ).all()

        return comments


# =========================
# CATEGORIES
# =========================

@app.get("/categories")
def get_categories():

    with Session(engine) as session:

        categories = session.exec(
            select(Category)
        ).all()

        return categories


@app.post("/categories")
def create_category(category: Category):

    with Session(engine) as session:

        session.add(category)

        session.commit()

        session.refresh(category)

        return category


@app.get("/categories/{category_id}/videos")
def videos_by_category(category_id: int):

    with Session(engine) as session:

        videos = session.exec(
            select(Video).where(
                Video.category_id == category_id
            )
        ).all()

        return videos


# =========================
# RANDOM VIDEOS
# =========================

@app.get("/videos/random/{category_id}")
def random_videos(category_id: int):

    with Session(engine) as session:

        videos = session.exec(
            select(Video).where(
                Video.category_id == category_id
            )
        ).all()

        random.shuffle(videos)

        return videos[:10]


# =========================
# UPLOAD
# =========================

@app.post("/upload")
async def upload_video(
    file: UploadFile = File(...)
):

    contents = await file.read()

    s3.put_object(
        Bucket=BUCKET,
        Key=file.filename,
        Body=contents,
        ContentType=file.content_type
    )

    url = (
        f"https://{BUCKET}.s3."
        f"{os.getenv('AWS_REGION')}.amazonaws.com/"
        f"{file.filename}"
    )

    return {
        "url": url
    }