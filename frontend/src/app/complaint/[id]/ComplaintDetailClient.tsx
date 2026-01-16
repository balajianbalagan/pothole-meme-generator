'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import ComplaintResultCard from '@/components/ComplaintResultCard'
import { ComplaintResponse } from '@/components/ComplaintUploadForm'
import { API } from '@/utils/config'
import styles from './complaint.module.css'

interface Props {
  complaintId: string
}

export default function ComplaintDetailClient({ complaintId }: Props) {
  const [complaint, setComplaint] = useState<ComplaintResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const router = useRouter()

  useEffect(() => {
    const fetchComplaint = async () => {
      try {
        const response = await fetch(API.COMPLAINT_DETAILS(complaintId))

        if (!response.ok) {
          throw new Error('Complaint not found')
        }

        const data = await response.json()
        setComplaint(data)
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load complaint')
      } finally {
        setLoading(false)
      }
    }

    fetchComplaint()
  }, [complaintId])

  const handleReportAnother = () => {
    router.push('/report')
  }

  if (loading) {
    return (
      <div className={styles.container}>
        <div className={styles.loading}>
          <div className={styles.spinner}></div>
          <p>Loading complaint details...</p>
        </div>
      </div>
    )
  }

  if (error || !complaint) {
    return (
      <div className={styles.container}>
        <div className={styles.error}>
          <h1>❌ Complaint Not Found</h1>
          <p>{error || 'The complaint you are looking for does not exist.'}</p>
          <button onClick={() => router.push('/report')} className={styles.backButton}>
            Report a New Pothole
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className={styles.container}>
      <ComplaintResultCard data={complaint} onReportAnother={handleReportAnother} />
    </div>
  )
}
