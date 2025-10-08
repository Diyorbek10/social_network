from rest_framework import serializers
from .models import Post, Comment, Like


class CommentSerializer(serializers.ModelSerializer):
    author_email = serializers.ReadOnlyField(source="author.email")

    class Meta:
        model = Comment
        fields = ["id", "author_email", "content", "created_at"]


class PostSerializer(serializers.ModelSerializer):
    author_email = serializers.ReadOnlyField(source="author.email")
    likes_count = serializers.ReadOnlyField()
    comments_count = serializers.ReadOnlyField()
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

    def create(self, validated_data):
        user = self.context["request"].user
        return Post.objects.create(author=user, **validated_data)
