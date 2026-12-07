"""Everything a service needs, assembled per request."""
from dataclasses import dataclass
from functools import cached_property

from pymongo.database import Database

from ..core.config import Settings
from ..core.storage import Storage
from ..repositories.audit import AuditRepository
from ..repositories.patients import PatientRepository
from ..repositories.predictions import PredictionRepository
from ..repositories.users import UserRepository


@dataclass
class Context:
    db: Database
    settings: Settings
    storage: Storage
    model: object  # ChestXrayModel or UnavailableModel

    @cached_property
    def users(self) -> UserRepository:
        return UserRepository(self.db)

    @cached_property
    def patients(self) -> PatientRepository:
        return PatientRepository(self.db)

    @cached_property
    def predictions(self) -> PredictionRepository:
        return PredictionRepository(self.db)

    @cached_property
    def audit(self) -> AuditRepository:
        return AuditRepository(self.db)
