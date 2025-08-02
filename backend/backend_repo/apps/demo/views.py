from rest_framework import generics
from rest_framework.pagination import CursorPagination
from .models import Post
from .serializers import PostSerializer


class PostCursorPagination(CursorPagination):
    """
    Cursor pagination for Posts API.
    
    Uses timestamp ordering for consistent pagination results.
    Perfect for infinite scroll - new posts won't affect current page results.
    """
    page_size = 10
    ordering = '-timestamp'  # Newest first (matches model Meta.ordering)
    cursor_query_param = 'cursor'
    page_size_query_param = 'page_size'
    max_page_size = 50


class PostListAPIView(generics.ListAPIView):
    """
    API endpoint for retrieving posts with comments.
    
    Returns posts ordered by timestamp (newest first) with:
    - Post text, timestamp, author username, comment count
    - Latest 3 comments per post (nested)
    
    Supports cursor-based pagination for infinite scroll:
    - ?cursor=xxx for next/previous pages
    - ?page_size=N to control page size (max 50)
    """
    serializer_class = PostSerializer
    pagination_class = PostCursorPagination
    
    def get_queryset(self):
        """
        Optimize queryset to prevent N+1 queries.
        
        - select_related('user'): Fetch post authors in single query
        - prefetch_related('comments__user'): Fetch comments and their authors efficiently
        """
        return Post.objects.select_related('user').prefetch_related(
            'comments__user'
        )
