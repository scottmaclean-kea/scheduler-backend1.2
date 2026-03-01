from pydantic import BaseModel, Field
from typing import Dict, List, Literal

ShiftType = Literal["0600", "2400"]
Block = Literal["A", "B"]

class AvailabilityCell(BaseModel):
    A: bool = True
    B: bool = True

class PhysicianPreference(BaseModel):
    id: str
    name: str
    requested_shifts: int = Field(ge=0)
    min_shifts: int = Field(ge=0)
    max_shifts: int = Field(ge=0)

    requested_0600: int = Field(ge=0)
    requested_2400: int = Field(ge=0)

    availability: Dict[str, AvailabilityCell]

class CoverageRequirement(BaseModel):
    per_block: Dict[Block, Dict[ShiftType, int]]

class MonthRequirements(BaseModel):
    month: str  # "YYYY-MM"
    days: List[str]  # "YYYY-MM-DD"
    weekend_days: List[str]
    coverage: CoverageRequirement

class RuleWeights(BaseModel):
    w_unfilled_coverage: int = 10_000
    w_outside_minmax: int = 50_000
    w_shift_count_deviation: int = 200
    w_0600_deviation: int = 150
    w_2400_deviation: int = 150
    w_weekend_deviation: int = 250
    w_consecutive_violation: int = 400
    w_call_shift_same_day: int = 50_000

    max_consecutive_days: int = 4
    proportional_weekends: bool = True

class GenerateRequest(BaseModel):
    preferences: List[PhysicianPreference]
    requirements: MonthRequirements
    rules: RuleWeights

class Assignment(BaseModel):
    date: str
    block: Block
    shift_type: ShiftType
    physician_id: str

class GenerateResponse(BaseModel):
    assignments: List[Assignment]
    objective: int
    diagnostics: Dict
