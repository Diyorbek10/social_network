import pytest
from rest_framework.test import APIClient
from apps.accounts.models import EmailVerificationCode, User


@pytest.fixture
def api_client():
    return APIClient()


@pytest.mark.django_db
class TestRegistrationFlow:
    def test_request_email_success(self, api_client):
        response = api_client.post(
            "/api/v1/accounts/register/request-email/",
            {"email": "newuser@example.com"},
            format="json",
        )
        assert response.status_code == 201
        assert EmailVerificationCode.objects.filter(email="newuser@example.com").exists()

    def test_request_email_already_exists(self, api_client):
        User.objects.create_user(
            email="exists@example.com",
            password="12345",
            full_name="Test User",
            is_verified=True,
        )
        response = api_client.post(
            "/api/v1/accounts/register/request-email/",
            {"email": "exists@example.com"},
            format="json",
        )
        assert response.status_code == 400

    def test_verify_code_success(self, api_client):
        EmailVerificationCode.objects.create(email="verify@example.com", code="123456")
        response = api_client.post(
            "/api/v1/accounts/register/verify-code/",
            {"email": "verify@example.com", "code": "123456"},
            format="json",
        )
        assert response.status_code == 201
        obj = EmailVerificationCode.objects.get(email="verify@example.com")
        assert obj.is_verified is True

    def test_verify_code_invalid(self, api_client):
        EmailVerificationCode.objects.create(email="wrong@example.com", code="654321")
        response = api_client.post(
            "/api/v1/accounts/register/verify-code/",
            {"email": "wrong@example.com", "code": "000000"},
            format="json",
        )
        assert response.status_code == 400

    def test_finalize_registration_success(self, api_client):
        EmailVerificationCode.objects.create(
            email="final@example.com", code="111111", is_verified=True
        )
        response = api_client.post(
            "/api/v1/accounts/register/finalize/",
            {
                "email": "final@example.com",
                "full_name": "diyorbek",
                "password": "PyTest123",
                "password2": "PyTest123",
            },
            format="json",
        )
        assert response.status_code == 201
        assert "access" in response.data
        assert "refresh" in response.data
        assert User.objects.filter(email="final@example.com").exists()

    def test_finalize_registration_invalid_name(self, api_client):
        EmailVerificationCode.objects.create(
            email="short@example.com", code="111111", is_verified=True
        )
        response = api_client.post(
            "/api/v1/accounts/register/finalize/",
            {
                "email": "short@example.com",
                "full_name": "abc",
                "password": "secret123",
            },
            format="json",
        )
        assert response.status_code == 400
        assert "full_name" in response.data
