"""Pydantic response schemas."""
from pydantic import BaseModel


class JobOut(BaseModel):
    id: str
    title: str
    company: str
    city: str
    experience: str
    posted_on: str
    url: str


class ErrorOut(BaseModel):
    detail: str
