from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Users(BaseModel):
    email: Optional[str]=None
    password: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: Optional[str]=None
    password: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Categories(BaseModel):
    name: Optional[str]=None
    slug: Optional[str]=None


class ReadCategories(BaseModel):
    name: Optional[str]=None
    slug: Optional[str]=None
    class Config:
        from_attributes = True


class Articles(BaseModel):
    author_id: Optional[Union[int, float]]=None
    category_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    content: Optional[str]=None
    published_at_dt: Optional[Any]=None


class ReadArticles(BaseModel):
    author_id: Optional[Union[int, float]]=None
    category_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    content: Optional[str]=None
    published_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Tags(BaseModel):
    name: Optional[str]=None
    slug: Optional[str]=None


class ReadTags(BaseModel):
    name: Optional[str]=None
    slug: Optional[str]=None
    class Config:
        from_attributes = True


class ArticleTags(BaseModel):
    article_id: int
    tag_id: int


class ReadArticleTags(BaseModel):
    article_id: int
    tag_id: int
    class Config:
        from_attributes = True




class PostArticleTags(BaseModel):
    article_id: int = Field(...)
    tag_id: int = Field(...)

    class Config:
        from_attributes = True



class PutArticleTagsArticleId(BaseModel):
    article_id: int = Field(...)
    tag_id: int = Field(...)

    class Config:
        from_attributes = True



class PostArticles(BaseModel):
    author_id: Optional[int]=None
    category_id: Optional[int]=None
    title: Optional[str]=None
    content: Optional[str]=None
    published_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutArticlesId(BaseModel):
    id: Union[int, float] = Field(...)
    author_id: Optional[Union[int, float]]=None
    category_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    content: Optional[str]=None
    published_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostTags(BaseModel):
    name: Optional[str]=None
    slug: Optional[str]=None

    class Config:
        from_attributes = True



class PutTagsId(BaseModel):
    id: int = Field(...)
    name: Optional[str]=None
    slug: Optional[str]=None

    class Config:
        from_attributes = True



class PostCategories(BaseModel):
    name: Optional[str]=None
    slug: Optional[str]=None

    class Config:
        from_attributes = True



class PutCategoriesId(BaseModel):
    id: int = Field(...)
    name: Optional[str]=None
    slug: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: Optional[str]=None
    password: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: int = Field(...)
    email: Optional[str]=None
    password: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetArticleTagsArticleIdQueryParams(BaseModel):
    """Query parameter validation for get_article_tags_article_id"""
    article_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class GetArticlesIdQueryParams(BaseModel):
    """Query parameter validation for get_articles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteArticlesIdQueryParams(BaseModel):
    """Query parameter validation for delete_articles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteArticleTagsArticleIdQueryParams(BaseModel):
    """Query parameter validation for delete_article_tags_article_id"""
    article_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
