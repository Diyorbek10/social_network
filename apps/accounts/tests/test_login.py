import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def create_user():
    def make_user(email="test@mail.com", password="12345"):
        user = User.objects.create_user(
            email=email,
            password=password,
            full_name="test user",
            is_verified=True
        )
        return user
    return make_user


@pytest.mark.django_db
class TestAuthAPI:
    def test_login_success(self, api_client, create_user):
        user = create_user()
        response = api_client.post(
            "/api/v1/accounts/login/",
            {"email": user.email, "password": "12345"},
            format="json",
        )
        assert response.status_code == 200
        assert "access" in response.data
        assert "refresh" in response.data
        assert response.data["user"]["email"] == user.email

    def test_login_invalid_password(self, api_client, create_user):
        user = create_user()
        response = api_client.post(
            "/api/v1/accounts/login/",
            {"email": user.email, "password": "wrongpass"},
            format="json",
        )
        assert response.status_code == 401

    def test_login_user_not_found(self, api_client):
        response = api_client.post(
            "/api/v1/accounts/login/",
            {"email": "nouser@mail.com", "password": "12345"},
            format="json",
        )
        assert response.status_code == 401

    def test_profile_authenticated(self, api_client, create_user):
        user = create_user()
        api_client.force_authenticate(user=user)
        response = api_client.get("/api/v1/accounts/profile/")
        assert response.status_code == 200
        assert response.data["email"] == user.email

    def test_profile_unauthenticated(self, api_client):
        response = api_client.get("/api/v1/accounts/profile/")
        assert response.status_code == 401
