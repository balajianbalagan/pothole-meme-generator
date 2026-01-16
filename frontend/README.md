# PotholeMemer Frontend

A modern, responsive React/Next.js frontend for reporting potholes with AI-generated memes of your ward councillors.

## Features

- **🎯 Modern UI** - Beautiful, responsive design with gradient backgrounds and smooth animations
- **📸 Image Upload** - Easy image upload with preview and drag-and-drop support
- **📍 GPS Integration** - Auto-detect location or manually enter GPS coordinates
- **🎨 Meme Generation** - AI-powered meme generation using Freepik API
- **👔 Councillor Lookup** - Automatic display of your ward councillor with contact info
- **📤 Share & Download** - Download meme and share complaint details
- **📱 Mobile Responsive** - Works seamlessly on desktop, tablet, and mobile devices
- **♿ Accessible** - Built with accessibility in mind

## Project Structure

```
frontend/
├── src/
│   ├── app/
│   │   ├── page.tsx              # Home page
│   │   ├── page.module.css       # Home page styles
│   │   ├── layout.tsx            # Root layout
│   │   └── globals.css           # Global styles
│   ├── components/
│   │   ├── Header.tsx            # Navigation header
│   │   ├── Header.module.css     # Header styles
│   │   ├── Footer.tsx            # Footer component
│   │   ├── Footer.module.css     # Footer styles
│   │   ├── ComplaintUploadForm.tsx     # Upload form
│   │   ├── ComplaintUploadForm.module.css # Form styles
│   │   ├── ComplaintResultCard.tsx     # Results display
│   │   └── ComplaintResultCard.module.css # Results styles
├── public/
├── package.json
├── tsconfig.json
├── next.config.js
└── README.md
```

## Setup

### Prerequisites

- Node.js 18+ and npm/yarn
- Backend API running at `http://localhost:8000`

### Installation

```bash
cd frontend
npm install
```

### Environment Variables

Create `.env.local` (optional for local development):

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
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

## Components

### Header Component
Sticky navigation header with logo and links.
- Location: [src/components/Header.tsx](src/components/Header.tsx)
- Features:
  - Branding with emoji logo
  - Navigation links
  - GitHub link
  - Responsive design

### Footer Component
Information and social links footer.
- Location: [src/components/Footer.tsx](src/components/Footer.tsx)
- Features:
  - About section
  - Quick links
  - Social media links
  - Copyright info

### ComplaintUploadForm Component
Form for uploading pothole complaints.
- Location: [src/components/ComplaintUploadForm.tsx](src/components/ComplaintUploadForm.tsx)
- Features:
  - Image upload with preview
  - GPS coordinate input
  - Auto-location detection via browser GPS
  - Loading states
  - Error handling
  - Form validation

**Props:**
```typescript
interface Props {
  onSuccess: (data: ComplaintResponse) => void
}
```

### ComplaintResultCard Component
Displays complaint results and generated meme.
- Location: [src/components/ComplaintResultCard.tsx](src/components/ComplaintResultCard.tsx)
- Features:
  - Meme image display
  - Download meme as image
  - Share functionality
  - Complaint details display
  - Councillor information card
  - Copy to clipboard action
  - Report another button

**Props:**
```typescript
interface Props {
  data: ComplaintResponse
}
```

## Pages

### Home Page
Main landing page with complaint upload flow.
- Location: [src/app/page.tsx](src/app/page.tsx)
- Features:
  - Hero section with stats
  - Upload form or results display
  - "How It Works" guide (4 steps)
  - FAQ section
  - Responsive layout

## Styling

The project uses CSS Modules for component styling with:
- Gradient backgrounds
- Smooth transitions and animations
- Responsive design with media queries
- Accessible color contrasts
- Modern UI components

### Global Styles
- Location: [src/app/globals.css](src/app/globals.css)
- Includes:
  - Reset styles
  - Font families
  - Link styling
  - Color definitions

## API Integration

The frontend communicates with the backend API at `http://localhost:8000`:

### Complaint Upload
**Endpoint:** `POST /api/complaints/upload`

**Request (multipart/form-data):**
```typescript
{
  latitude: number
  longitude: number
  image: File
}
```

**Response:**
```typescript
{
  complaint_id: string
  ward_no: string
  address_json: {
    display_name: string
    road?: string
    city?: string
    postcode?: string
    latitude: string
    longitude: string
  }
  councillor?: {
    ward_id: string
    name: string
    image_url?: string
    contact?: string
    zone?: string
  }
  generated_meme?: string
  message: string
}
```

## Features in Detail

### 1. Image Upload
- Click to upload or drag-and-drop support
- Image preview before submission
- Supported formats: JPG, PNG, WebP
- Max size: 5MB

### 2. Location Detection
- Auto-detect location using browser GPS API
- Manual latitude/longitude input
- Validates coordinates before submission

### 3. Form Validation
- Required field validation
- GPS coordinate format validation
- Image file validation
- Error messages display

### 4. Loading States
- Spinner animation during upload
- Disabled buttons during processing
- Loading text indicators

### 5. Success Display
- Animated success header with checkmark
- Meme image display with download/share buttons
- Complaint details in structured format
- Councillor information card
- Copy to clipboard functionality
- Report another complaint button

### 6. Error Handling
- Error messages for failed uploads
- Geolocation errors
- API response errors
- User-friendly error display

## Mobile Responsive Design

All components are fully responsive with breakpoints at:
- **1024px** - Tablet landscape
- **768px** - Tablet portrait and mobile landscape
- **< 768px** - Mobile portrait

Features:
- Touch-friendly buttons and inputs
- Optimized form layout for small screens
- Stack layout for mobile
- Readable font sizes
- Proper spacing and padding

## Accessibility

- Semantic HTML structure
- ARIA labels where needed
- Keyboard navigation support
- Color contrast compliance
- Alt text for images
- Form labels properly associated

## Performance

- Code splitting with Next.js
- Image optimization
- CSS modules for scoped styling
- Lazy loading of components
- Optimized animations (60fps)

## Browser Support

- Chrome/Edge (latest 2 versions)
- Firefox (latest 2 versions)
- Safari (latest 2 versions)
- Mobile browsers (iOS Safari, Chrome Mobile)

## Development Tools

- **TypeScript** - Type safety
- **Next.js 14** - React framework
- **CSS Modules** - Scoped styling
- **React Hooks** - State management

## Deployment

### Vercel (Recommended)

```bash
npm i -g vercel
vercel
```

### Docker

```bash
docker build -t pothole-Memer-frontend .
docker run -p 3000:3000 pothole-Memer-frontend
```

### Manual Deployment

```bash
npm run build
npm start
```

## Environment Variables

### Development
No required environment variables for local development.

### Production
Set `NEXT_PUBLIC_API_URL` to your backend API URL.

## Troubleshooting

### GPS Not Working
- Check browser permissions for location access
- Ensure you're using HTTPS in production
- Try manual coordinate entry as fallback

### Upload Fails
- Check backend API is running
- Verify API URL in network tab
- Check image file size (max 5MB)
- Ensure coordinates are valid

### Meme Not Generated
- Check Freepik API key is configured on backend
- Verify councillor image URL is valid
- Check backend logs for errors

## Contributing

1. Create a feature branch
2. Make your changes
3. Test responsiveness
4. Submit a pull request

## License

MIT
