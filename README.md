# Pothole Memer

## Report Potholes. Fix Roads. Troll Your Councillors.

Empower Indian citizens to hold elected representatives accountable. Report potholes in Chennai with GPS precision and share memes to demand action from your ward councillor.

📍 **Currently Available:** Greater Chennai Corporation (GCC) wards only

![Example](example.jpg)

## Project Structure

```
.
├── frontend/          # Next.js React application
│   ├── src/
│   │   └── app/      # Next.js 14+ App Router
│   ├── package.json
│   ├── next.config.js
│   └── tsconfig.json
├── backend/          # FastAPI application
│   ├── main.py      # Main FastAPI application
│   ├── config.py    # Configuration settings
│   ├── requirements.txt
│   └── .env.example
└── README.md
```

## Frontend Setup

### Prerequisites
- Node.js 18+ and npm/yarn

### Installation

```bash
cd frontend
npm install
```

### Development

```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

### Build

```bash
npm run build
npm start
```

## Backend Setup

### Prerequisites
- Python 3.9+
- pip

### Installation

```bash
cd backend
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### Development

```bash
python main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --reload
```

The backend API will be available at `http://localhost:8000`

### API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Health Check
- `GET /api/health` - Returns health status

### Hello
- `GET /api/hello` - Returns a hello message

### Echo
- `POST /api/echo` - Echo back the sent message

## Configuration

### Backend Environment Variables

Create a `.env` file in the `backend/` directory:

```bash
cp .env.example .env
```

Edit `.env` with your settings:

```
DEBUG=True
HOST=0.0.0.0
PORT=8000
```

## Communication Between Frontend and Backend

The frontend is configured to communicate with the backend at `http://localhost:8000`.

Example fetch from frontend:

```typescript
const response = await fetch('http://localhost:8000/api/hello')
const data = await response.json()
```

CORS is already configured on the backend to allow requests from the frontend.

## Development Workflow

1. Start the backend:
   ```bash
   cd backend
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   python main.py
   ```

2. In a new terminal, start the frontend:
   ```bash
   cd frontend
   npm run dev
   ```

3. Open http://localhost:3000 in your browser

## License

MIT
