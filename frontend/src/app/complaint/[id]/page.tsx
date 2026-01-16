import { Metadata } from 'next'
import ComplaintDetailClient from './ComplaintDetailClient'
import { API } from '@/utils/config'

// Helper function to fetch complaint data
async function getComplaint(id: string) {
  try {
    const response = await fetch(API.COMPLAINT_DETAILS(id), {
      cache: 'no-store' // Always fetch fresh data for metadata
    })

    if (!response.ok) {
      return null
    }

    return await response.json()
  } catch (error) {
    console.error('Failed to fetch complaint:', error)
    return null
  }
}

// Generate dynamic metadata for OpenGraph
export async function generateMetadata({
  params,
}: {
  params: { id: string }
}): Promise<Metadata> {
  const data = await getComplaint(params.id)

  if (!data) {
    return {
      title: 'Complaint Not Found | PotholeMemer',
      description: 'The requested pothole complaint could not be found.'
    }
  }

  // Construct absolute image URL for OpenGraph
  // IMPORTANT: Must be absolute URL (https://...) for social media crawlers
  const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'https://potholememer.com'
  const memeUrl = data.generated_meme?.startsWith('http')
    ? data.generated_meme
    : `${baseUrl}/api/images/${data.generated_meme}`

  const location = data.address_json?.road || data.address_json?.display_name?.split(',')[0] || 'Chennai'
  const councillorName = data.councillor?.name || 'Ward Councillor'

  return {
    title: `Pothole Report - Ward ${data.ward_no} | PotholeMemer`,
    description: `Pothole reported at ${location}. Councillor: ${councillorName}. View the accountability card and help fix our roads!`,
    openGraph: {
      title: `🚨 Pothole Alert - Ward ${data.ward_no}`,
      description: `📍 ${location}\n👤 Councillor: ${councillorName}\n\nReported via PotholeMemer.com - Help us demand accountability!`,
      url: `https://potholememer.com/complaint/${params.id}`,
      siteName: 'PotholeMemer',
      images: [
        {
          url: memeUrl,
          width: 1200,
          height: 630,
          alt: `Pothole report for Ward ${data.ward_no} - ${councillorName}`,
          type: 'image/jpeg',
        },
      ],
      locale: 'en_IN',
      type: 'website',
    },
    twitter: {
      card: 'summary_large_image',
      site: '@chennaicorp',
      creator: '@chennaicorp',
      title: `🚨 Pothole Alert - Ward ${data.ward_no}`,
      description: `📍 ${location} | 👤 ${councillorName}`,
      images: [memeUrl],
    },
  }
}

// Server Component
export default function ComplaintDetailPage({ params }: { params: { id: string } }) {
  return <ComplaintDetailClient complaintId={params.id} />
}
