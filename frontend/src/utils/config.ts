/**
 * Configuration utility for frontend
 * Centralized place for environment variables and config values
 */

export const getBackendUrl = (): string => {
  const url = process.env.NEXT_PUBLIC_BACKEND_URL
  if (!url) {
    // Fallback for development
    return 'http://localhost:8000'
  }
  return url.replace(/\/$/, '') // Remove trailing slash if present
}

export const getApiEndpoint = (path: string): string => {
  const baseUrl = getBackendUrl()
  return `${baseUrl}${path.startsWith('/') ? path : `/${path}`}`
}

export const API = {
  // Config
  CONFIG: () => getApiEndpoint('/api/config'),

  // Geocoding
  REVERSE_GEOCODE: (lat: number, lon: number) =>
    getApiEndpoint(`/api/reverse-geocode?latitude=${lat}&longitude=${lon}`),

  // Complaints
  UPLOAD_COMPLAINT: () => getApiEndpoint('/api/complaints/upload'),
  COMPLAINT_DETAILS: (id: string) => getApiEndpoint(`/api/complaints/${id}`),

  // Meme generation
  UPLOAD_MEME: () => getApiEndpoint('/api/upload'),

  // Leaderboard
  LEADERBOARD: (limit: number, offset: number) =>
    getApiEndpoint(`/api/leaderboard?limit=${limit}&offset=${offset}`),

  // Images
  IMAGES: (filename: string) => getApiEndpoint(`/api/images/${filename}`),

  // Meme URLs (for display)
  MEME_URL: (path: string) => {
    if (!path) return ''
    if (path.startsWith('http')) return path
    return `${getBackendUrl()}${path}`
  },
}

export default {
  getBackendUrl,
  getApiEndpoint,
  API,
}
