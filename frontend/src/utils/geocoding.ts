/**
 * Reverse Geocoding Service using OpenStreetMap Nominatim API
 * Converts GPS coordinates to address and extracts ward number
 */

import { API } from './config'

export interface GeocodingResult {
  address: string
  wardNo: string | null
  city: string | null
  displayName?: string // Full address from OpenStreetMap
}

/**
 * Extract ward number from address string
 * Looks for patterns like "Ward 123", "Ward-123", "ward 123" etc.
 */
function extractWardNumber(address: string): string | null {
  // Try various ward patterns
  const patterns = [
    /[Ww]ard\s+(\d+)/,
    /Ward[_\-\s]*(\d+)/,
    /\b(\d+)\b\s*ward/i,
  ]

  for (const pattern of patterns) {
    const match = address.match(pattern)
    if (match) {
      return match[1]
    }
  }

  return null
}

/**
 * Reverse geocode coordinates to address via backend API
 * Calls backend endpoint which acts as a CORS proxy for OpenStreetMap Nominatim
 * @param latitude GPS latitude
 * @param longitude GPS longitude
 * @returns Geocoding result with address and extracted ward number
 */
export async function reverseGeocode(
  latitude: number,
  longitude: number
): Promise<GeocodingResult> {
  try {
    console.log(`📍 Reverse geocoding coordinates: (${latitude}, ${longitude})`)

    // Call backend endpoint which proxies to OpenStreetMap
    // This avoids CORS issues when calling OSM directly from browser
    const url = API.REVERSE_GEOCODE(latitude, longitude)
    console.log(`🌐 Calling endpoint: ${url}`)

    const response = await fetch(url)

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`)
    }

    const data = await response.json()
    console.log('📦 Geocoding response:', data)

    if (!data.success) {
      console.warn('⚠️ Backend geocoding returned false:', data.error)
      return {
        address: 'Unknown Location',
        wardNo: null,
        city: null,
      }
    }

    const fullAddress = data.display_name || 'Unknown Location'
    console.log(`✓ Geocoding successful - Address: "${fullAddress}", Ward: ${data.ward_no}`)
    return {
      address: fullAddress,
      wardNo: data.ward_no,
      city: data.address?.state || null,
      displayName: fullAddress,
    }
  } catch (error) {
    const errorMsg = error instanceof Error ? error.message : String(error)
    console.error(`✗ Reverse geocoding error: ${errorMsg}`)
    return {
      address: 'Unknown Location',
      wardNo: null,
      city: null,
    }
  }
}

/**
 * Try to extract ward number from address using various methods
 * This is a fallback if ward number wasn't found in reverse geocoding
 */
export function extractWardFromAddress(address: string): string | null {
  return extractWardNumber(address)
}
