from rest_framework import serializers
from apps.posts.models import Post, Comment
from apps.accounts.models import User


class CommentSerializer(serializers.ModelSerializer):
    author_email = serializers.ReadOnlyField(source="author.email")

    class Meta:
        model = Comment
        fields = ["id", "author_email", "content", "created_at"]


class PostSerializer(serializers.ModelSerializer):
    author_email = serializers.ReadOnlyField(source="author.email")
    likes_count = serializers.IntegerField(read_only=True)
    comments_count = serializers.IntegerField(read_only=True)
    comments = CommentSerializer(many=True, read_only=True)

    class Meta:
        model = Post
        fields = [
            "id",
            "author_email",
            "title",
            "content",
            "created_at",
            "likes_count",
            "comments_count",
            "comments",
        ]

    def validate(self, data):
        title = data.get("title", "")
        content = data.get("content", "")

        if not (5 < len(title) < 1000):
            raise serializers.ValidationError(
                {"title": "Title must be between 5 and 1000 characters."}
            )

        if len(content) > 10_000:
            raise serializers.ValidationError(
                {"content": "Content must not exceed 10,000 characters."}
            )

        return data


class PostNestedSerializer(serializers.ModelSerializer):
    likes = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = ["id", "title", "content", "likes"]

    def get_likes(self, obj):
        return [str(like.user_id) for like in obj.likes.all()]


class UserPostsSerializer(serializers.ModelSerializer):
    username = serializers.SerializerMethodField()
    articles = PostNestedSerializer(source="posts", many=True)

    class Meta:
        model = User
        fields = ["username", "articles"]

    def get_username(self, obj):
        return obj.full_name or obj.email.split("@")[0]
