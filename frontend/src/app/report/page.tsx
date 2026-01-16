'use client'

import { useState } from 'react'
import Link from 'next/link'
import ComplaintUploadForm, { ComplaintResponse } from '@/components/ComplaintUploadForm'
import ComplaintResultCard from '@/components/ComplaintResultCard'
import styles from './page.module.css'

export default function ReportPage() {
  const [result, setResult] = useState<ComplaintResponse | null>(null)

  const handleSuccess = (data: ComplaintResponse) => {
    setResult(data)
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  const handleReportAnother = () => {
    setResult(null)
  }

  return (
    <div className={styles.container}>
      {/* Header with Back Button */}
      <header className={styles.header}>
        <Link href="/" className={styles.backButton}>
          ← Back to Home
        </Link>
        {result && <h1 className={styles.title}>Success! 🎉</h1>}
      </header>

      {/* Main Content */}
      <main className={styles.main}>
        {result ? (
          <div className={styles.resultSection}>
            <ComplaintResultCard data={result} onReportAnother={handleReportAnother} />
          </div>
        ) : (
          <div className={styles.formSection}>
            <div className={styles.formHeader}>
              <h1>Report a Pothole</h1>
              <p>Help us fix roads in your area by sharing a photo and location</p>
            </div>
            <ComplaintUploadForm onSuccess={handleSuccess} />
          </div>
        )}
      </main>
    </div>
  )
}
