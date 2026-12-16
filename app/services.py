from threading import Lock

from .schemas import Employee, EmployeeCreate, EmployeeUpdate


class EmployeeNotFoundError(Exception):
    pass


class DuplicateEmailError(Exception):
    pass


class EmployeeService:
    def __init__(self):
        self._lock = Lock()
        self._store: dict[int, Employee] = {}
        self._next_id = 1

    def _email_taken(self, email, exclude=None):
        return any(e.email == email and e.id != exclude for e in self._store.values())

    def create(self, data: EmployeeCreate) -> Employee:
        with self._lock:
            fields = data.model_dump()
            fields["email"] = fields["email"].lower()
            if self._email_taken(fields["email"]):
                raise DuplicateEmailError(fields["email"])
            emp = Employee(id=self._next_id, **fields)
            self._store[emp.id] = emp
            self._next_id += 1
            return emp

    def list(self) -> "list[Employee]":
        with self._lock:
            return list(self._store.values())

    def get(self, id: int) -> Employee:
        with self._lock:
            try:
                return self._store[id]
            except KeyError:
                raise EmployeeNotFoundError(id) from None

    def get_by_email(self, email: str) -> Employee:
        email = email.lower()
        with self._lock:
            for e in self._store.values():
                if e.email == email:
                    return e
            raise EmployeeNotFoundError(email)

    def update(self, id: int, data: EmployeeUpdate) -> Employee:
        with self._lock:
            if id not in self._store:
                raise EmployeeNotFoundError(id)
            changes = data.model_dump(exclude_unset=True)
            if "email" in changes:
                changes["email"] = changes["email"].lower()
                if self._email_taken(changes["email"], exclude=id):
                    raise DuplicateEmailError(changes["email"])
            emp = Employee(**{**self._store[id].model_dump(), **changes})
            self._store[id] = emp
            return emp

    def delete(self, id: int) -> None:
        with self._lock:
            if self._store.pop(id, None) is None:
                raise EmployeeNotFoundError(id)

    def reset(self) -> None:
        with self._lock:
            self._store.clear()
            self._next_id = 1


employee_service = EmployeeService()
