from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from apps.accounts.auth import CustomLoginView, FinalRegisterView, RequestEmailVerificationView, VerifyEmailCodeView
from apps.accounts.views import UserUpdateView

urlpatterns = [
    # Registration
    path(
        "register/request-email/",
        RequestEmailVerificationView.as_view(),
        name="request_email",
    ),
    path("register/verify-code/", VerifyEmailCodeView.as_view(), name="verify_code"),
    path("register/finalize/", FinalRegisterView.as_view(), name="final_register"),
    # Login
    path("login/", CustomLoginView.as_view(), name="login"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    # Profile
    path("profile/", UserUpdateView.as_view(), name="user_update"),
]
