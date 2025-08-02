from django.db import models
from django.contrib.auth.models import User
import uuid


class Post(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    text = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    
    class Meta:
        # Default ordering for infinite scroll API (newest posts first)
        ordering = ['-timestamp']
        
        indexes = [
            # Index on timestamp for fast ordering in infinite scroll queries
            # Critical for performance when paginating through large datasets
            models.Index(fields=['-timestamp'], name='post_timestamp_idx'),
        ]


class Comment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    text = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    
    class Meta:
        # Default ordering for comments (newest first within each post)
        ordering = ['-timestamp']
        
        indexes = [
            # Composite index for efficient "get latest 3 comments per post" queries
            # Covers: WHERE post_id = ? ORDER BY timestamp DESC LIMIT 3
            models.Index(fields=['post', '-timestamp'], name='comment_post_timestamp_idx'),
        ]
