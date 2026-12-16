import re
from datetime import date
from typing import Annotated, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints, field_validator, model_validator

NAME_RE = re.compile(r"^[A-Za-z][A-Za-z \-']*$")

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]
Text50 = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]
Salary = Annotated[float, Field(gt=0, le=10_000_000)]


def _check_name(v):
    if v is not None and not NAME_RE.match(v):
        raise ValueError("must contain only letters, spaces, hyphens and apostrophes")
    return v


def _check_date(v):
    if v is not None and v > date.today():
        raise ValueError("hire_date cannot be in the future")
    return v


class EmployeeBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    first_name: Name
    last_name: Name
    email: EmailStr
    department: Text50
    position: Text50
    salary: Salary
    hire_date: date

    _names = field_validator("first_name", "last_name")(_check_name)
    _date = field_validator("hire_date")(_check_date)


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    first_name: Optional[Name] = None
    last_name: Optional[Name] = None
    email: Optional[EmailStr] = None
    department: Optional[Text50] = None
    position: Optional[Text50] = None
    salary: Optional[Salary] = None
    hire_date: Optional[date] = None

    _names = field_validator("first_name", "last_name")(_check_name)
    _date = field_validator("hire_date")(_check_date)

    @model_validator(mode="after")
    def _validate(self):
        if not self.model_fields_set:
            raise ValueError("at least one field must be provided")
        for f in self.model_fields_set:
            if getattr(self, f) is None:
                raise ValueError(f"{f} cannot be null")
        return self


class Employee(EmployeeBase):
    id: int
