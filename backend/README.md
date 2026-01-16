# Backend API - Pothole Complaint System

A FastAPI backend for managing pothole complaints with automatic geolocation and ward identification.

## Features

- **Reverse Geocoding**: Uses Nominatim OpenStreetMap API to convert GPS coordinates to address
- **Ward Detection**: Automatically extracts ward number from location data
- **Councillor Linking**: Associates complaints with ward councillors
- **Image Upload**: Handles pothole images via multipart form data
- **Database Storage**: PostgreSQL integration with SQLAlchemy ORM
- **REST API**: Complete CRUD operations for complaints and councillors

## Setup

### Prerequisites

- Python 3.9+
- PostgreSQL (or Neon serverless PostgreSQL)
- pip

### Installation

1. **Clone and navigate to backend:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # macOS/Linux
   python -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment:**
   ```bash
   cp .env.example .env
   ```

5. **Update `.env` with your Neon PostgreSQL URL:**
   ```env
   DEBUG=True
   HOST=0.0.0.0
   PORT=8000
   DATABASE_URL=postgresql://user:password@host/dbname
   ```

6. **Run the server:**
   ```bash
   python main.py
   ```

   Or with auto-reload:
   ```bash
   uvicorn main:app --reload
   ```

The API will be available at `http://localhost:8000`

## Project Structure

```
backend/
├── main.py              # Main FastAPI application
├── models.py            # SQLAlchemy ORM models
├── schemas.py           # Pydantic validation schemas
├── crud.py              # Database operations
├── database.py          # Database connection setup
├── config.py            # Configuration management
├── geolocation.py       # Nominatim reverse geocoding
├── councillor_data.py   # Councillor data from JSON
├── requirements.txt     # Python dependencies
├── .env.example         # Environment variables template
└── README.md           # This file
```

## API Endpoints

### Health & Status

- **GET** `/` - Welcome message
- **GET** `/api/health` - Health check

### Complaint Upload (Main Feature)

**POST** `/api/complaints/upload` - Upload complaint with GPS coordinates

**Request (multipart/form-data):**
```json
{
  "latitude": 13.0826972,
  "longitude": 80.2706781,
  "image": <binary_image_file>
}
```

**Response:**
```json
{
  "complaint_id": "COMPLAINT-ABC123DEF456",
  "ward_no": "58",
  "address_json": {
    "display_name": "Raja Muthiah Road, Ward 58, Rayapuram, Chennai, India",
    "road": "Raja Muthiah Road",
    "city": "Chennai",
    "state": "Tamil Nadu",
    "postcode": "600001",
    "country": "India",
    "latitude": "13.0826972",
    "longitude": "80.2706781"
  },
  "councillor": {
    "ward_id": "W058",
    "name": "Councillor Name",
    "contact": "+91-9876543210",
    "zone": "Zone Name",
    "image_url": "https://example.com/image.jpg"
  },
  "message": "Complaint registered successfully. Ward councillor: Councillor Name"
}
```

### Complaints Management

- **GET** `/api/complaints` - List all complaints (paginated)
  - Query params: `skip` (default: 0), `limit` (default: 100)

- **GET** `/api/complaints/{complaint_id}` - Get specific complaint

- **GET** `/api/complaints/ward/{ward_no}` - Get complaints by ward

- **PUT** `/api/complaints/{complaint_id}` - Update complaint

- **DELETE** `/api/complaints/{complaint_id}` - Delete complaint

### Councillors Management

- **POST** `/api/councillors` - Create councillor
- **GET** `/api/councillors` - List all councillors
- **GET** `/api/councillors/{councillor_id}` - Get specific councillor
- **GET** `/api/councillors/ward/{ward_id}` - Get councillor by ward
- **PUT** `/api/councillors/{councillor_id}` - Update councillor
- **DELETE** `/api/councillors/{councillor_id}` - Delete councillor

## Database Schema

### Complaints Table

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer | Primary key |
| `complaint_id` | String(50) | Unique complaint identifier |
| `pothole_image` | Binary | Image file data |
| `ward_no` | String(50) | Ward number (indexed) |
| `address_json` | Text | JSON address details |
| `created_at` | DateTime | Timestamp of creation |
| `updated_at` | DateTime | Last update timestamp |

### Councillors Table

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer | Primary key |
| `ward_id` | String(50) | Ward ID (indexed) |
| `name` | String(255) | Councillor name |
| `image_url` | String(500) | Profile image URL |
| `contact` | String(20) | Phone number (optional) |
| `zone` | String(100) | Zone name (optional) |
| `created_at` | DateTime | Timestamp of creation |
| `updated_at` | DateTime | Last update timestamp |

## How It Works

### Complaint Upload Flow

1. **User submits** GPS coordinates (latitude, longitude) and image
2. **Nominatim API** reverse geocodes coordinates to get address
3. **Ward Extraction** identifies ward number from address
4. **Database Storage** saves complaint with image and address
5. **Councillor Lookup** retrieves ward councillor from JSON file
6. **Response** returns complaint details with councillor information

### Ward Number Extraction

The system looks for ward information in multiple places:
- `address.ward` field in Nominatim response
- "Ward XX" pattern in display_name
- Full response text search

Example: "Ward 58" → extracted as "58"

### Councillor Matching

Councillors are loaded from `councillors.json` and matched by:
- Exact ward_id match (case-insensitive)
- Returns basic councillor info: name, contact, zone, image_url

## Interactive API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Error Handling

The upload endpoint returns:
- `400` - Ward number not found in location
- `400` - Complaint ID already exists
- `404` - Complaint/Councillor not found
- `500` - Server error with details

## Dependencies

- **fastapi** - Web framework
- **uvicorn** - ASGI server
- **sqlalchemy** - ORM
- **psycopg2-binary** - PostgreSQL adapter
- **pydantic** - Data validation
- **httpx** - Async HTTP client for Nominatim
- **python-dotenv** - Environment configuration

## Testing

To test the upload endpoint using curl:

```bash
curl -X POST "http://localhost:8000/api/complaints/upload" \
  -F "latitude=13.0826972" \
  -F "longitude=80.2706781" \
  -F "image=@/path/to/image.jpg"
```

Or using Python requests:

```python
import requests

with open('image.jpg', 'rb') as f:
    files = {'image': f}
    data = {'latitude': 13.0826972, 'longitude': 80.2706781}
    response = requests.post(
        'http://localhost:8000/api/complaints/upload',
        files=files,
        data=data
    )
    print(response.json())
```

## Troubleshooting

### Nominatim API Rate Limiting
If you hit rate limits, the API will return an error. Wait a bit before retrying.

### Ward Not Found
This means the Nominatim API didn't return ward information for that location. Try coordinates in a different area.

### Database Connection Issues
Verify your `DATABASE_URL` is correct and the database is running.

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DEBUG` | True | Enable debug mode |
| `HOST` | 0.0.0.0 | Server host |
| `PORT` | 8000 | Server port |
| `DATABASE_URL` | - | PostgreSQL connection string |

## License

MIT
