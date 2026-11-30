from typing import Literal
from pydantic import BaseModel


class Result(BaseModel):
    dataset: str
    metric: str
    value: float | None
    is_relative: bool


class TopMethod(BaseModel):
    method: str
    scope: str | None


class PaperRecord(BaseModel):
    paper_type: Literal["empirical", "survey", "benchmark",
                        "theory", "position", "not_ml"]
    task: str | None
    method_name: str | None
    top_methods: list[TopMethod]
    datasets: list[str]
    results: list[Result]
    code_available: bool | None