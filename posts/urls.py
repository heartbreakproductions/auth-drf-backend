from django.urls import path
from .views import (
    PostListCreateView,
    PostDetailView,
    PostUpdateByPKView,
    CommentListCreateView,
    CommentDeleteView,
)

urlpatterns = [
    # Comments MUST be above the slug route
    path('comments/', CommentListCreateView.as_view(), name="comments"),
    path('comments/<int:pk>/', CommentDeleteView.as_view(), name="comment-delete"),

    # Posts
    path('', PostListCreateView.as_view(), name="posts"),
    path('edit/<int:pk>/', PostUpdateByPKView.as_view(), name="post-edit-pk"),

    # Slug MUST ALWAYS BE LAST
    path('<slug:slug>/', PostDetailView.as_view(), name="post-detail"),
]
