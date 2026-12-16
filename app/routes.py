from fastapi import APIRouter, HTTPException, Response, status

from .schemas import Employee, EmployeeCreate, EmployeeUpdate
from .services import DuplicateEmailError, EmployeeNotFoundError, employee_service

router = APIRouter(prefix="/employees", tags=["employees"])

NOT_FOUND = {404: {"description": "Employee not found"}}
CONFLICT = {409: {"description": "Email already in use"}}


def _not_found(id: int) -> HTTPException:
    return HTTPException(status.HTTP_404_NOT_FOUND, f"Employee {id} not found")


def _conflict() -> HTTPException:
    return HTTPException(status.HTTP_409_CONFLICT, "Email already in use")


@router.post("", response_model=Employee, status_code=status.HTTP_201_CREATED, summary="Create an employee", responses=CONFLICT)
def create_employee(data: EmployeeCreate):
    try:
        return employee_service.create(data)
    except DuplicateEmailError:
        raise _conflict()


@router.get("", response_model=list[Employee], summary="List employees")
def list_employees():
    return employee_service.list()


@router.get("/by-email/{email}", response_model=Employee, summary="Get an employee by email", responses=NOT_FOUND)
def get_employee_by_email(email: str):
    try:
        return employee_service.get_by_email(email)
    except EmployeeNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Employee with email {email} not found")


@router.get("/{employee_id}", response_model=Employee, summary="Get an employee", responses=NOT_FOUND)
def get_employee(employee_id: int):
    try:
        return employee_service.get(employee_id)
    except EmployeeNotFoundError:
        raise _not_found(employee_id)


@router.put("/{employee_id}", response_model=Employee, summary="Partially update an employee", responses={**NOT_FOUND, **CONFLICT})
def update_employee(employee_id: int, data: EmployeeUpdate):
    try:
        return employee_service.update(employee_id, data)
    except EmployeeNotFoundError:
        raise _not_found(employee_id)
    except DuplicateEmailError:
        raise _conflict()


@router.delete("/{employee_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete an employee", responses=NOT_FOUND)
def delete_employee(employee_id: int):
    try:
        employee_service.delete(employee_id)
    except EmployeeNotFoundError:
        raise _not_found(employee_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
