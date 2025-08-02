# API Documentation

## Posts API Endpoint

### Overview
The Posts API provides an infinite scrolling list of posts with their associated comments, designed for frontend integration.

---

## Endpoint Details

### `GET /api/posts/`

**Description**: Retrieve a paginated list of posts with comments

**Method**: `GET`

**URL**: `http://localhost:8000/api/posts/`

**Authentication**: None required

---

## Query Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `cursor` | string | No | - | Pagination cursor for next/previous pages |
| `page_size` | integer | No | 10 | Number of posts per page (max: 50) |

---

## Response Format

### Success Response (200 OK)

```json
{
  "next": "http://localhost:8000/api/posts/?cursor=bz0yMDI1LTA4LTAy...",
  "previous": null,
  "results": [
    {
      "text": "Successfully implemented cursor-based pagination. Much better than offset-based for large datasets!",
      "timestamp": "2025-08-02T09:34:16.887789Z",
      "author_username": "bob_coder",
      "comment_count": 4,
      "latest_comments": [
        {
          "text": "React is a solid choice. Keep it up!",
          "timestamp": "2025-08-02T09:35:49.032691Z",
          "author_username": "bob_coder"
        },
        {
          "text": "Thanks! I used React for the frontend. Still learning though.",
          "timestamp": "2025-08-02T09:35:49.019770Z",
          "author_username": "alice_dev"
        },
        {
          "text": "Great work Alice! Documentation is key for API adoption.",
          "timestamp": "2025-08-02T09:35:49.006742Z",
          "author_username": "admin"
        }
      ]
    }
  ]
}
```

### Response Fields

#### Root Object
| Field | Type | Description |
|-------|------|-------------|
| `next` | string or null | URL for next page of results |
| `previous` | string or null | URL for previous page of results |
| `results` | array | Array of post objects |

#### Post Object
| Field | Type | Description |
|-------|------|-------------|
| `text` | string | Post content |
| `timestamp` | string (ISO 8601) | Post creation timestamp |
| `author_username` | string | Username of post author |
| `comment_count` | integer | Total number of comments on this post |
| `latest_comments` | array | Array of latest 3 comment objects |

#### Comment Object
| Field | Type | Description |
|-------|------|-------------|
| `text` | string | Comment content |
| `timestamp` | string (ISO 8601) | Comment creation timestamp |
| `author_username` | string | Username of comment author |

---

## Usage Examples

### Basic Request
```bash
curl -X GET "http://localhost:8000/api/posts/"
```

### With Custom Page Size
```bash
curl -X GET "http://localhost:8000/api/posts/?page_size=5"
```

### Next Page (using cursor from previous response)
```bash
curl -X GET "http://localhost:8000/api/posts/?cursor=bz0yMDI1LTA4LTAy..."
```

### JavaScript Fetch Example
```javascript
// Initial request
fetch('http://localhost:8000/api/posts/')
  .then(response => response.json())
  .then(data => {
    console.log('Posts:', data.results);
    
    // Load next page if available
    if (data.next) {
      return fetch(data.next);
    }
  })
  .then(response => response?.json())
  .then(nextPageData => {
    if (nextPageData) {
      console.log('Next page posts:', nextPageData.results);
    }
  });
```

---

## Data Characteristics

### Ordering
- **Posts**: Ordered by timestamp, newest first
- **Comments**: Latest 3 comments per post, newest first

### Pagination
- **Type**: Cursor-based pagination (ideal for infinite scroll)
- **Benefits**: Consistent results even when new posts are added
- **Performance**: Optimized with database indexes

### Comment Limits
- Shows up to **3 latest comments** per post
- `comment_count` field shows total number of comments
- To fetch more comments, implement separate comment endpoint

---

## Performance Notes

### Query Optimization
The API is optimized to prevent N+1 queries:
- Uses `select_related('user')` for post authors
- Uses `prefetch_related('comments__user')` for comments and their authors
- Reduces queries from ~18 to 3 for typical requests

### Recommended Usage
- Use `page_size` between 5-20 for optimal performance
- Implement infinite scroll using the `next` URL
- Cache responses on frontend to improve user experience

---

## Error Handling

### Invalid Cursor (400 Bad Request)
```json
{
  "detail": "Invalid cursor"
}
```

### Invalid Page Size (400 Bad Request)
```json
{
  "detail": "Invalid page size"
}
```

---

## Testing the API

### Using Django Management Commands
```bash
# Start development server
python manage.py runserver

# Test basic functionality
curl -X GET "http://localhost:8000/api/posts/" | python -m json.tool
```

### Using Django Shell
```python
from django.test import Client
client = Client()
response = client.get('/api/posts/')
print(response.json())
```

---

## Implementation Details

### Technology Stack
- **Framework**: Django REST Framework 3.13.1
- **Database**: SQLite (development) / PostgreSQL (production recommended)
- **Pagination**: DRF CursorPagination
- **Serialization**: ModelSerializer with nested relationships

### File Structure
```
apps/demo/
├── models.py          # Post and Comment models
├── serializers.py     # API serializers with nested comments
├── views.py           # PostListAPIView with pagination
└── migrations/        # Database migrations
```

---

## Future Enhancements

### Possible Extensions
1. **Filtering**: Add query parameters for filtering by author, date range
2. **Full-text Search**: Search posts and comments by content
3. **Comment Endpoint**: Dedicated endpoint for loading more comments
4. **Real-time Updates**: WebSocket support for live updates
5. **Authentication**: User-specific content and permissions

### Random Comments Feature
The codebase includes a solution for fetching 3 random comments instead of latest comments. See `apps/demo/serializers.py` for implementation details.