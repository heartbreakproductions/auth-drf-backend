from rest_framework import generics, permissions
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from .models import Comment
from .serializers import CommentSerializer
from rest_framework import generics, permissions
from rest_framework.exceptions import PermissionDenied

from .models import Post
from .serializers import PostSerializer


# ----------------------------
# LIST + CREATE (slug not used)
# ----------------------------
class PostListCreateView(generics.ListCreateAPIView):
    queryset = Post.objects.all().order_by('-created_at')
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


# ----------------------------
# UPDATE USING PK (safe because slug may change)
# ----------------------------
class PostUpdateByPKView(generics.RetrieveUpdateAPIView):
    queryset = Post.objects.all()
    serializer_class = PostSerializer

    def perform_update(self, serializer):
        instance = serializer.instance
        if self.request.user != instance.author:
            raise PermissionDenied("You cannot edit this post")
        serializer.save()

    def update(self, request, *args, **kwargs):
        # Perform update normally
        super().update(request, *args, **kwargs)

        # Reload updated post (slug may have changed)
        updated_post = Post.objects.get(pk=self.get_object().pk)

        # Return fresh data (with new slug)
        serializer = self.get_serializer(updated_post)
        return Response(serializer.data)


# ----------------------------
# GET + DELETE USING SLUG
# (editing does NOT happen here anymore)
# ----------------------------
class PostDetailView(generics.RetrieveDestroyAPIView):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    lookup_field = "slug"

    def perform_destroy(self, instance):
        if self.request.user != instance.author:
            raise PermissionDenied("You cannot delete this post")
        instance.delete()


# -------------------------
# COMMENT LIST + CREATE
# -------------------------
class CommentListCreateView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        post_id = self.request.query_params.get("post")
        return Comment.objects.filter(post_id=post_id).order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


# -------------------------
# COMMENT DELETE
# -------------------------
class CommentDeleteView(generics.DestroyAPIView):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_destroy(self, instance):
        if instance.author != self.request.user:
            raise PermissionDenied("You cannot delete this comment")
        instance.delete()