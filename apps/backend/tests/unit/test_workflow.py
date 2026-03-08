import pytest
from app.models.document import DocumentStatus
from app.models.user import UserRole
from app.services.workflow_service import can_transition, get_allowed_transitions


class TestWorkflowTransitions:
    def test_employee_can_submit_draft(self):
        assert can_transition(DocumentStatus.DRAFT, DocumentStatus.SUBMITTED, UserRole.EMPLOYEE)

    def test_employee_cannot_approve(self):
        assert not can_transition(DocumentStatus.UNDER_REVIEW, DocumentStatus.APPROVED, UserRole.EMPLOYEE)

    def test_reviewer_can_move_to_under_review(self):
        assert can_transition(DocumentStatus.SUBMITTED, DocumentStatus.UNDER_REVIEW, UserRole.REVIEWER)

    def test_approver_can_approve(self):
        assert can_transition(DocumentStatus.UNDER_REVIEW, DocumentStatus.APPROVED, UserRole.APPROVER)

    def test_approver_can_reject(self):
        assert can_transition(DocumentStatus.UNDER_REVIEW, DocumentStatus.REJECTED, UserRole.APPROVER)

    def test_admin_can_override_any_state(self):
        assert can_transition(DocumentStatus.APPROVED, DocumentStatus.ARCHIVED, UserRole.ADMIN)
        assert can_transition(DocumentStatus.ARCHIVED, DocumentStatus.DRAFT, UserRole.ADMIN)

    def test_employee_cannot_archive(self):
        assert not can_transition(DocumentStatus.APPROVED, DocumentStatus.ARCHIVED, UserRole.EMPLOYEE)

    def test_get_allowed_transitions_employee_draft(self):
        transitions = get_allowed_transitions(DocumentStatus.DRAFT, UserRole.EMPLOYEE)
        assert DocumentStatus.SUBMITTED in transitions
        assert DocumentStatus.APPROVED not in transitions

    def test_invalid_transition_not_in_map(self):
        # Employee trying to approve from submitted — not allowed
        assert not can_transition(DocumentStatus.SUBMITTED, DocumentStatus.APPROVED, UserRole.EMPLOYEE)
