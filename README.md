# File Parser CRUD API with Progress Tracking

A Django-based backend application that supports uploading, storing, parsing, and retrieving files with real-time progress tracking for large uploads.

## Features

- ✅ File upload with progress tracking
- ✅ Support for CSV, Excel, and text files
- ✅ Asynchronous file parsing
- ✅ Real-time progress updates
- ✅ Complete CRUD operations
- ✅ RESTful API design
- ✅ Large file support (up to 50MB)
- ✅ Error handling and status tracking

## Tech Stack

- **Backend Framework**: Django 5.2.5
- **API Framework**: Django REST Framework 3.14.0
- **Database**: SQLite (can be easily changed to PostgreSQL/MySQL)
- **File Parsing**: pandas, openpyxl, csv
- **CORS**: django-cors-headers

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd dj
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run database migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create a superuser (optional)**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

The API will be available at `http://localhost:8000/`

## API Documentation

### Base URL
```
http://localhost:8000/api/
```

### Endpoints

#### 1. Upload File
**POST** `/files/`

Upload a file for parsing.

**Request:**
- Content-Type: `multipart/form-data`
- Body: File in a field named `original_file`

**Response:**
```json
{
    "file_id": "uuid-string",
    "filename": "example.csv",
    "status": "uploading",
    "message": "File uploaded successfully. Processing started."
}
```

#### 2. Get Upload Progress
**GET** `/files/{file_id}/progress/`

Get the current progress of file upload and processing.

**Response:**
```json
{
    "file_id": "uuid-string",
    "status": "processing",
    "progress": 42
}
```

**Status Values:**
- `uploading`: File is being uploaded
- `processing`: File is being parsed
- `ready`: File parsing is complete
- `failed`: File parsing failed

#### 3. Get File Content
**GET** `/files/{file_id}/content/`

Get the parsed content of a file.

**Response (if ready):**
```json
{
    "id": "uuid-string",
    "filename": "example.csv",
    "status": "ready",
    "parsed_content": {
        "type": "csv",
        "headers": ["Name", "Age", "City"],
        "total_rows": 100,
        "data": [
            {"Name": "John", "Age": "25", "City": "New York"},
            {"Name": "Jane", "Age": "30", "City": "Los Angeles"}
        ],
        "has_more": false
    }
}
```

**Response (if processing):**
```json
{
    "message": "File upload or processing in progress. Please try again later.",
    "file_id": "uuid-string",
    "status": "processing",
    "progress": 75
}
```

#### 4. List All Files
**GET** `/files/`

Get a list of all uploaded files with metadata.

**Response:**
```json
{
    "files": [
        {
            "id": "uuid-string",
            "filename": "example.csv",
            "file_size": 1024,
            "status": "ready",
            "progress": 100,
            "created_at": "2024-01-01T12:00:00Z",
            "updated_at": "2024-01-01T12:01:00Z"
        }
    ],
    "total_count": 1
}
```

#### 5. Get File Details
**GET** `/files/{file_id}/`

Get detailed information about a specific file.

**Response:**
```json
{
    "id": "uuid-string",
    "filename": "example.csv",
    "file_size": 1024,
    "status": "ready",
    "progress": 100,
    "created_at": "2024-01-01T12:00:00Z",
    "updated_at": "2024-01-01T12:01:00Z",
    "error_message": null
}
```

#### 6. Delete File
**DELETE** `/files/{file_id}/`

Delete a file and its parsed content.

**Response:**
```json
{
    "message": "File deleted successfully"
}
```

## Supported File Types

### CSV Files (.csv)
- Parsed as structured data with headers
- Returns JSON with headers and data rows
- Limited to first 1000 rows in response (with `has_more` flag)

### Excel Files (.xlsx, .xls)
- Supports multiple sheets
- Returns JSON with sheet names and data
- Limited to first 1000 rows per sheet

### Text Files (.txt, .log)
- Returns text content and line count
- Limited to first 10KB of content

## Error Handling

The API returns appropriate HTTP status codes:

- `200 OK`: Successful operation
- `201 Created`: File uploaded successfully
- `202 Accepted`: File is being processed
- `400 Bad Request`: Invalid request or file processing failed
- `404 Not Found`: File not found
- `500 Internal Server Error`: Server error

## File Size Limits

- Maximum file size: 50MB
- Large files are processed asynchronously
- Progress tracking for upload and processing

## Development

### Running Tests
```bash
python manage.py test
```

### Admin Interface
Access the Django admin interface at `http://localhost:8000/admin/` to manage files.

### Database
The application uses SQLite by default. To use a different database:

1. Update `DATABASES` in `p1/settings.py`
2. Run migrations: `python manage.py migrate`

## Project Structure

```
dj/
├── appli/                    # Main application
│   ├── models.py            # File model
│   ├── views.py             # API views
│   ├── serializers.py       # DRF serializers
│   ├── file_parser.py       # File parsing utilities
│   ├── admin.py             # Admin interface
│   └── urls.py              # URL routing
├── p1/                      # Django project
│   ├── settings.py          # Project settings
│   └── urls.py              # Main URL configuration
├── media/                   # Uploaded files (created automatically)
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Sample Usage

### Using curl

1. **Upload a file:**
   ```bash
   curl -X POST -F "original_file=@example.csv" http://localhost:8000/api/files/
   ```

2. **Check progress:**
   ```bash
   curl http://localhost:8000/api/files/{file_id}/progress/
   ```

3. **Get content:**
   ```bash
   curl http://localhost:8000/api/files/{file_id}/content/
   ```

4. **List files:**
   ```bash
   curl http://localhost:8000/api/files/
   ```

5. **Delete file:**
   ```bash
   curl -X DELETE http://localhost:8000/api/files/{file_id}/
   ```

### Using Python requests

```python
import requests

# Upload file
with open('example.csv', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/files/',
        files={'original_file': f}
    )
    file_id = response.json()['file_id']

# Check progress
progress = requests.get(f'http://localhost:8000/api/files/{file_id}/progress/')

# Get content
content = requests.get(f'http://localhost:8000/api/files/{file_id}/content/')
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License.

