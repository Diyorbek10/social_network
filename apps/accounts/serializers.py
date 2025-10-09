from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.accounts.models import EmailVerificationCode, User
from apps.accounts.utils import send_verification_email
from rest_framework_simplejwt.tokens import RefreshToken


class EmailSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("This email is already registered")
        return value

    def create(self, validated_data):
        email = validated_data["email"]

        obj = EmailVerificationCode.objects.filter(email=email).first()

        if obj:
            if not obj.is_expired():
                raise serializers.ValidationError({
                    "message": "A verification code has already been sent. Please wait before requesting a new one."
                })
            else:
                obj.generate_code()
                send_verification_email(email, obj.code)
                return obj
        else:
            obj = EmailVerificationCode.objects.create(email=email)
            obj.generate_code()
            send_verification_email(email, obj.code)
            return obj

class VerifyCodeSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField(max_length=6)

    def validate(self, attrs):
        email = attrs.get("email")
        code = attrs.get("code")

        try:
            record = EmailVerificationCode.objects.get(email=email)
        except EmailVerificationCode.DoesNotExist:
            raise serializers.ValidationError("Verification record not found")

        if record.is_expired():
            raise serializers.ValidationError("Verification code expired")

        if record.code != code:
            raise serializers.ValidationError("Invalid verification code")

        attrs["record"] = record
        return attrs

    def create(self, validated_data):
        record = validated_data["record"]
        record.is_verified = True
        record.save()
        return record


class FinalRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True)
    email = serializers.EmailField()
    full_name = serializers.CharField(
        min_length=5,
        max_length=1000,
        error_messages={
            "min_length": "Full name must be at least 5 characters long.",
            "max_length": "Full name must be less than 1000 characters."
        }
    )

    class Meta:
        model = User
        fields = ("email", "full_name", "password", "password2")

    def validate(self, attrs):
        email = attrs["email"]
        if not EmailVerificationCode.objects.filter(email=email, is_verified=True).exists():
            raise serializers.ValidationError("Email is not verified yet")
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError({"password": "Passwords do not match"})
        return attrs

    def create(self, validated_data):
        validated_data.pop("password2")
        user = User.objects.create_user(
            email=validated_data["email"],
            full_name=validated_data["full_name"],
            password=validated_data["password"],
            is_verified=True
        )
        EmailVerificationCode.objects.filter(email=user.email).delete()

        return user

    def to_representation(self, instance):
        refresh = RefreshToken.for_user(instance)
        data = super().to_representation(instance)
        data["refresh"] = str(refresh)
        data["access"] = str(refresh.access_token)
        return data


class UserUpdateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True, required=False, validators=[validate_password]
    )
    password2 = serializers.CharField(write_only=True, required=False)
    full_name = serializers.CharField(
        required=False,
        min_length=5,
        max_length=1000,
        error_messages={
            "min_length": "Full name must be at least 5 characters long.",
            "max_length": "Full name must be less than 1000 characters.",
        },
    )

    class Meta:
        model = User
        fields = ("email", "full_name", "password", "password2", "is_verified")
        read_only_fields = ("email", "is_verified")

    def validate(self, attrs):
        if "password" in attrs:
            if "password2" not in attrs or attrs["password"] != attrs["password2"]:
                raise serializers.ValidationError({"password": "Passwords do not match."})
        return attrs

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        validated_data.pop("password2", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if password:
            instance.set_password(password)

        instance.save()
        return instance


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["email"] = user.email
        token["full_name"] = user.full_name
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data["user"] = {
            "id": str(self.user.id),
            "email": self.user.email,
            "full_name": self.user.full_name,
            "is_verified": self.user.is_verified,
        }
        return data