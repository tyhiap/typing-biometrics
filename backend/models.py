import math

from pydantic import BaseModel, Field, field_validator
from typing import Literal

class TypingSample(BaseModel):
    username: str = Field(
        min_length=1,
        max_length=50
    )
    mode: Literal["enroll", "verify"]
    dwell_times: list[float] = Field(
        min_length=1,
        max_length=500
    )
    flight_times: list[float] = Field(
        min_length=1,
        max_length=500
    )
    error_rate: float = Field(
        ge=0,
        le=1
    )

    @field_validator("username")
    @classmethod
    def normalize_username(cls, value):
        value = value.strip().lower()
        if not value:
            raise ValueError("Username cannot be empty")
        return value

    @field_validator("dwell_times")
    @classmethod
    def validate_dwell_times(cls, values):
        if any(
            not math.isfinite(value) or value <= 0
            for value in values
        ):
            raise ValueError("Invalid dwell time")
        return values

    @field_validator("flight_times")
    @classmethod
    def validate_flight_times(cls, values):
        if any(
            not math.isfinite(value) or value <= 0
            for value in values
        ):
            raise ValueError("Invalid flight time")
        return values