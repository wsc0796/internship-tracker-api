from enum import StrEnum


class ApplicationStatus(StrEnum):
    SAVED = "saved"
    APPLIED = "applied"
    WRITTEN_TEST = "written_test"
    INTERVIEWING = "interviewing"
    OFFER = "offer"
    REJECTED = "rejected"
    CLOSED = "closed"

    @classmethod
    def allowed_transitions(cls) -> dict["ApplicationStatus", set["ApplicationStatus"]]:
        return {
            cls.SAVED: {cls.APPLIED, cls.REJECTED, cls.CLOSED},
            cls.APPLIED: {cls.WRITTEN_TEST, cls.INTERVIEWING, cls.REJECTED, cls.CLOSED},
            cls.WRITTEN_TEST: {cls.INTERVIEWING, cls.REJECTED, cls.CLOSED},
            cls.INTERVIEWING: {cls.OFFER, cls.REJECTED, cls.CLOSED},
            cls.OFFER: {cls.CLOSED},
            cls.REJECTED: {cls.CLOSED},
            cls.CLOSED: set(),
        }

    @classmethod
    def can_transition(
        cls, current: "ApplicationStatus", target: "ApplicationStatus"
    ) -> bool:
        if current == target:
            return True
        return target in cls.allowed_transitions().get(current, set())
