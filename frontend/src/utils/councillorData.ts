/**
 * Councillor Data Management
 * Loads and manages councillor information from JSON file
 */

export interface CouncillorData {
  zone_number?: number
  name: string
  ward_description?: string
  ward_number: number | string
  phone?: string
  email?: string
  image_url?: string
  // Legacy fields for backward compatibility
  id?: string
  ward_id?: string
  contact?: string
  zone?: string
  ward_no?: string
}

/**
 * Load councillors from JSON file
 */
async function loadCouncillorsJson(): Promise<CouncillorData[]> {
  try {
    console.log('📥 Loading councillors from /councillors_scraped.json...')
    const response = await fetch('/councillors_scraped.json')
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`)
    }

    const data = await response.json()
    const councillors = data.councillors || data
    console.log(`✓ Councillors loaded: ${councillors.length} councillors`)

    return councillors
  } catch (error) {
    const errorMsg = error instanceof Error ? error.message : String(error)
    console.error(`✗ Error loading councillors: ${errorMsg}`)
    return []
  }
}

/**
 * Get councillor by ward number
 */
export async function getCouncillorByWard(
  wardNo: string
): Promise<CouncillorData | null> {
  console.log(`🔍 Looking for councillor with ward number: "${wardNo}"`)

  const councillors = await loadCouncillorsJson()

  // Try different ward number formats
  const normalizedWard = wardNo.toString()
  console.log(`   Searching through ${councillors.length} councillors...`)

  // Search by ward_number (primary field in JSON), then fallback to other formats
  const councillor = councillors.find(
    (c) =>
      c.ward_number?.toString() === normalizedWard ||
      c.ward_id?.toString() === normalizedWard ||
      c.ward_no?.toString() === normalizedWard ||
      c.id?.toString() === normalizedWard
  )

  if (councillor) {
    console.log(`✓ Councillor found:`, {
      name: councillor.name,
      ward_number: councillor.ward_number,
      ward_description: councillor.ward_description,
      zone_number: councillor.zone_number,
      hasImage: !!councillor.image_url,
      hasContact: !!councillor.phone || !!councillor.contact,
    })
  } else {
    console.warn(`⚠️ No councillor found for ward: "${wardNo}"`)
    console.warn(`   Available wards in data:`, councillors.map((c) => c.ward_number).slice(0, 10), '...')
  }

  return councillor || null
}

/**
 * Get all councillors
 */
export async function getAllCouncillors(): Promise<CouncillorData[]> {
  return loadCouncillorsJson()
}

/**
 * Search councillor by name or zone
 */
export async function searchCouncillors(
  query: string
): Promise<CouncillorData[]> {
  const councillors = await loadCouncillorsJson()
  const lowerQuery = query.toLowerCase()

  return councillors.filter(
    (c) =>
      c.name?.toLowerCase().includes(lowerQuery) ||
      c.zone?.toLowerCase().includes(lowerQuery) ||
      c.ward_id?.toString().includes(query)
  )
}
