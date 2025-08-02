from rest_framework import serializers
from .models import Comment, Post


class CommentSerializer(serializers.ModelSerializer):
    # Get username from related User model
    author_username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = Comment
        fields = ['text', 'timestamp', 'author_username']


class PostSerializer(serializers.ModelSerializer):
    # Get username from related User model
    author_username = serializers.CharField(source='user.username', read_only=True)
    
    # Count total comments for this post
    comment_count = serializers.SerializerMethodField()
    
    # Latest 3 comments for this post (nested)
    latest_comments = serializers.SerializerMethodField()
    
    class Meta:
        model = Post
        fields = ['text', 'timestamp', 'author_username', 'comment_count', 'latest_comments']
    
    def get_comment_count(self, obj):
        """Return the total number of comments for this post."""
        return obj.comments.count()
    
    def get_latest_comments(self, obj):
        """Return the latest 3 comments for this post, ordered by timestamp (newest first)."""
        latest_comments = obj.comments.all()[:3]  # Uses model Meta.ordering (-timestamp)
        return CommentSerializer(latest_comments, many=True).data
    
    # FOLLOW-UP QUESTION ANSWER:
    # To fetch 3 RANDOM comments instead of latest, replace the above method with:
    #
    # def get_latest_comments(self, obj):
    #     """Return 3 random comments for this post."""
    #     random_comments = obj.comments.order_by('?')[:3]
    #     return CommentSerializer(random_comments, many=True).data
    #
    # Alternative approaches for better performance with large datasets:
    #
    # APPROACH 1: Using Python random sampling (fetches all, samples in memory)
    # def get_latest_comments(self, obj):
    #     """Return 3 random comments using Python random sampling."""
    #     import random
    #     all_comments = list(obj.comments.all())
    #     if len(all_comments) <= 3:
    #         random_comments = all_comments
    #     else:
    #         random_comments = random.sample(all_comments, 3)
    #     return CommentSerializer(random_comments, many=True).data
    #
    # APPROACH 2: Database-level random with PostgreSQL (most efficient)
    # def get_latest_comments(self, obj):
    #     """Return 3 random comments using PostgreSQL TABLESAMPLE."""
    #     # Requires PostgreSQL and larger datasets for effectiveness
    #     from django.db import connection
    #     if connection.vendor == 'postgresql':
    #         random_comments = obj.comments.extra(
    #             select={'random': 'RANDOM()'}).order_by('random')[:3]
    #     else:
    #         # Fallback to order_by('?') for other databases
    #         random_comments = obj.comments.order_by('?')[:3]
    #     return CommentSerializer(random_comments, many=True).data
    #
    # APPROACH 3: Using raw SQL for maximum control
    # def get_latest_comments(self, obj):
    #     """Return 3 random comments using raw SQL."""
    #     from django.db import connection
    #     with connection.cursor() as cursor:
    #         cursor.execute("""
    #             SELECT id FROM demo_comment 
    #             WHERE post_id = %s 
    #             ORDER BY RANDOM() 
    #             LIMIT 3
    #         """, [obj.id])
    #         comment_ids = [row[0] for row in cursor.fetchall()]
    #     
    #     random_comments = Comment.objects.filter(id__in=comment_ids).select_related('user')
    #     return CommentSerializer(random_comments, many=True).data
    #
    # RECOMMENDATION:
    # - For small datasets (< 1000 comments per post): Use order_by('?')
    # - For large datasets: Use APPROACH 1 (Python sampling) or APPROACH 2 (PostgreSQL)
    # - For maximum performance: Use APPROACH 3 (raw SQL) with proper indexing
