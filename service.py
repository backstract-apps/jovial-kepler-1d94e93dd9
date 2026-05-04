from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import os
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv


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


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request, db: Session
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

    secret_key = """u5KRXc64yWxt-ACOZDJGPRvzYSC_I0kjTnczpRRCf04="""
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


async def get_article_tags(request: Request, db: Session):

    query = db.query(models.ArticleTags)

    article_tags_all = query.all()
    article_tags_all = (
        [new_data.to_dict() for new_data in article_tags_all]
        if article_tags_all
        else article_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"article_tags_all": article_tags_all},
    }
    return res


async def get_article_tags_article_id(
    request: Request, db: Session, article_id: Union[int, float]
):

    query = db.query(models.ArticleTags)
    query = query.filter(and_(models.ArticleTags.article_id == article_id))

    article_tags_one = query.first()

    article_tags_one = (
        (
            article_tags_one.to_dict()
            if hasattr(article_tags_one, "to_dict")
            else vars(article_tags_one)
        )
        if article_tags_one
        else article_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"article_tags_one": article_tags_one},
    }
    return res


async def post_article_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostArticleTags,
):
    article_id: Union[int, float] = raw_data.article_id
    tag_id: Union[int, float] = raw_data.tag_id

    record_to_be_added = {"tag_id": tag_id, "article_id": article_id}
    new_article_tags = models.ArticleTags(**record_to_be_added)
    db.add(new_article_tags)
    db.commit()
    db.refresh(new_article_tags)
    article_tags_inserted_record = new_article_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"article_tags_inserted_record": article_tags_inserted_record},
    }
    return res


async def put_article_tags_article_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutArticleTagsArticleId,
):
    article_id: Union[int, float] = raw_data.article_id
    tag_id: Union[int, float] = raw_data.tag_id

    query = db.query(models.ArticleTags)
    query = query.filter(and_(models.ArticleTags.article_id == article_id))
    article_tags_edited_record = query.first()

    if article_tags_edited_record:
        for key, value in {"tag_id": tag_id, "article_id": article_id}.items():
            setattr(article_tags_edited_record, key, value)

        db.commit()

        db.refresh(article_tags_edited_record)

        article_tags_edited_record = (
            article_tags_edited_record.to_dict()
            if hasattr(article_tags_edited_record, "to_dict")
            else vars(article_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"article_tags_edited_record": article_tags_edited_record},
    }
    return res


async def get_articles(request: Request, db: Session):

    query = db.query(models.Articles)

    articles_all = query.all()
    articles_all = (
        [new_data.to_dict() for new_data in articles_all]
        if articles_all
        else articles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"articles_all": articles_all},
    }
    return res


async def get_articles_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Articles)
    query = query.filter(and_(models.Articles.id == id))

    articles_one = query.first()

    articles_one = (
        (
            articles_one.to_dict()
            if hasattr(articles_one, "to_dict")
            else vars(articles_one)
        )
        if articles_one
        else articles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"articles_one": articles_one},
    }
    return res


async def post_articles(
    request: Request,
    db: Session,
    raw_data: schemas.PostArticles,
):
    author_id: Union[int, float] = raw_data.author_id
    category_id: Union[int, float] = raw_data.category_id
    title: str = raw_data.title
    content: str = raw_data.content
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)

    record_to_be_added = {
        "title": title,
        "content": content,
        "author_id": author_id,
        "category_id": category_id,
        "published_at_dt": published_at_dt,
    }
    new_articles = models.Articles(**record_to_be_added)
    db.add(new_articles)
    db.commit()
    db.refresh(new_articles)
    articles_inserted_record = new_articles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"articles_inserted_record": articles_inserted_record},
    }
    return res


async def put_articles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutArticlesId,
):
    id: Union[int, float] = raw_data.id
    author_id: Union[int, float] = raw_data.author_id
    category_id: Union[int, float] = raw_data.category_id
    title: str = raw_data.title
    content: str = raw_data.content
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)

    query = db.query(models.Articles)
    query = query.filter(and_(models.Articles.id == id))
    articles_edited_record = query.first()

    if articles_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "content": content,
            "author_id": author_id,
            "category_id": category_id,
            "published_at_dt": published_at_dt,
        }.items():
            setattr(articles_edited_record, key, value)

        db.commit()

        db.refresh(articles_edited_record)

        articles_edited_record = (
            articles_edited_record.to_dict()
            if hasattr(articles_edited_record, "to_dict")
            else vars(articles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"articles_edited_record": articles_edited_record},
    }
    return res


async def delete_articles_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Articles)
    query = query.filter(and_(models.Articles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        articles_deleted = record_to_delete.to_dict()
    else:
        articles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"articles_deleted": articles_deleted},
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

    secret_key = """u5KRXc64yWxt-ACOZDJGPRvzYSC_I0kjTnczpRRCf04="""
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


async def get_platform_auth_package_mayson_sso_auth_me(request: Request, db: Session):

    # get auth header

    try:
        auth_header = request.headers.get("authorization").replace("Bearer ", "")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """u5KRXc64yWxt-ACOZDJGPRvzYSC_I0kjTnczpRRCf04=""",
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


async def get_tags(request: Request, db: Session):

    query = db.query(models.Tags)

    tags_all = query.all()
    tags_all = [new_data.to_dict() for new_data in tags_all] if tags_all else tags_all

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tags_all": tags_all},
    }
    return res


async def get_tags_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Tags)
    query = query.filter(and_(models.Tags.id == id))

    tags_one = query.first()

    tags_one = (
        (tags_one.to_dict() if hasattr(tags_one, "to_dict") else vars(tags_one))
        if tags_one
        else tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tags_one": tags_one},
    }
    return res


async def post_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostTags,
):
    name: str = raw_data.name
    slug: str = raw_data.slug

    record_to_be_added = {"name": name, "slug": slug}
    new_tags = models.Tags(**record_to_be_added)
    db.add(new_tags)
    db.commit()
    db.refresh(new_tags)
    tags_inserted_record = new_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tags_inserted_record": tags_inserted_record},
    }
    return res


async def put_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTagsId,
):
    id: Union[int, float] = raw_data.id
    name: str = raw_data.name
    slug: str = raw_data.slug

    query = db.query(models.Tags)
    query = query.filter(and_(models.Tags.id == id))
    tags_edited_record = query.first()

    if tags_edited_record:
        for key, value in {"id": id, "name": name, "slug": slug}.items():
            setattr(tags_edited_record, key, value)

        db.commit()

        db.refresh(tags_edited_record)

        tags_edited_record = (
            tags_edited_record.to_dict()
            if hasattr(tags_edited_record, "to_dict")
            else vars(tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tags_edited_record": tags_edited_record},
    }
    return res


async def delete_tags_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Tags)
    query = query.filter(and_(models.Tags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tags_deleted = record_to_delete.to_dict()
    else:
        tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tags_deleted": tags_deleted},
    }
    return res


async def get_categories(request: Request, db: Session):

    query = db.query(models.Categories)

    categories_all = query.all()
    categories_all = (
        [new_data.to_dict() for new_data in categories_all]
        if categories_all
        else categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_all": categories_all},
    }
    return res


async def get_categories_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    categories_one = query.first()

    categories_one = (
        (
            categories_one.to_dict()
            if hasattr(categories_one, "to_dict")
            else vars(categories_one)
        )
        if categories_one
        else categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_one": categories_one},
    }
    return res


async def post_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostCategories,
):
    name: str = raw_data.name
    slug: str = raw_data.slug

    record_to_be_added = {"name": name, "slug": slug}
    new_categories = models.Categories(**record_to_be_added)
    db.add(new_categories)
    db.commit()
    db.refresh(new_categories)
    categories_inserted_record = new_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_inserted_record": categories_inserted_record},
    }
    return res


async def put_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCategoriesId,
):
    id: Union[int, float] = raw_data.id
    name: str = raw_data.name
    slug: str = raw_data.slug

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))
    categories_edited_record = query.first()

    if categories_edited_record:
        for key, value in {"id": id, "name": name, "slug": slug}.items():
            setattr(categories_edited_record, key, value)

        db.commit()

        db.refresh(categories_edited_record)

        categories_edited_record = (
            categories_edited_record.to_dict()
            if hasattr(categories_edited_record, "to_dict")
            else vars(categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_edited_record": categories_edited_record},
    }
    return res


async def get_users(request: Request, db: Session):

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


async def get_users_id(request: Request, db: Session, id: Union[int, float]):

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
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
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
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "role": role,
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


async def delete_article_tags_article_id(
    request: Request, db: Session, article_id: Union[int, float]
):

    query = db.query(models.ArticleTags)
    query = query.filter(and_(models.ArticleTags.article_id == article_id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        article_tags_deleted = record_to_delete.to_dict()
    else:
        article_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"article_tags_deleted": article_tags_deleted},
    }
    return res


async def delete_users_id(request: Request, db: Session, id: Union[int, float]):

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


async def delete_categories_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        categories_deleted = record_to_delete.to_dict()
    else:
        categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_deleted": categories_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request, db: Session
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJ1bWVyYWRpbDE3QGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjA5ZGM3MTM4M2FkYzQ3MmViOWNlYTY4N2NmYzQ5YTRkIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMTQiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIk11aGFtbWFkIFVtZXJBZGlsIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzc4NTIxMzczLCAiZXhwaXJ5X3RpbWUiOiAxNzc4NTIxMzczfaPftsI41EZxNOP3WwnebyeTJspQGOcQ_5vqJN0cRjmKXu7AI1_9PS-d5TMqP8ixdThmNoQOxx7l9ZSArRQPsAs",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_a7764ec007b94e36ae7ca7be69ee6e4e",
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
