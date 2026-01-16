'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import styles from './MemeGallery.module.css'
import { API } from '@/utils/config'

interface LeaderboardEntry {
  rank: number
  ward_no: string
  councillor_name: string
  councillor_zone: string | null
  complaint_count: number
  meme_image_url: string | null
  contact: string | null
}

interface LeaderboardData {
  total_councillors: number
  total_complaints: number
  entries: LeaderboardEntry[]
}

export default function MemeGallery() {
  const [leaderboard, setLeaderboard] = useState<LeaderboardData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string>('')
  const [backendEnabled, setBackendEnabled] = useState(true)
  const [currentPage, setCurrentPage] = useState(1)
  const itemsPerPage = 12

  const getImageUrl = (memeUrl: string | null) => {
    if (!memeUrl) return ''
    if (memeUrl.startsWith('http')) return memeUrl
    return API.MEME_URL(memeUrl)
  }

  useEffect(() => {
    const backendEnabledFlag = process.env.NEXT_PUBLIC_ENABLE_BACKEND !== 'false'
    setBackendEnabled(backendEnabledFlag)

    if (backendEnabledFlag) {
      fetchLeaderboard()
    } else {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    if (backendEnabled) {
      fetchLeaderboard()
    }
  }, [currentPage, backendEnabled])

  const fetchLeaderboard = async () => {
    try {
      setLoading(true)
      setError('')
      const offset = (currentPage - 1) * itemsPerPage
      const response = await fetch(
        API.LEADERBOARD(itemsPerPage, offset)
      )

      if (!response.ok) {
        throw new Error('Failed to fetch leaderboard')
      }

      const data: LeaderboardData = await response.json()
      setLeaderboard(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      console.error('Error fetching leaderboard:', err)
    } finally {
      setLoading(false)
    }
  }

  const downloadMeme = async (entry: LeaderboardEntry) => {
    if (!entry.meme_image_url) return

    try {
      const imageUrl = getImageUrl(entry.meme_image_url)
      const response = await fetch(imageUrl)
      const blob = await response.blob()

      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `meme-${entry.councillor_name.replace(/\s+/g, '-')}.jpg`
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
    } catch (err) {
      console.error('Failed to download:', err)
    }
  }

  if (!backendEnabled) {
    return (
      <div className={styles.comingSoonContainer}>
        <div className={styles.comingSoonBox}>
          <p className={styles.comingSoonIcon}>🎨</p>
          <h2>Coming Soon</h2>
          <p>The meme gallery will be available when the backend is enabled.</p>
          <p className={styles.comingSoonSubtext}>
            Once enabled, you'll be able to view memes generated from pothole reports across all wards.
          </p>
          <Link href="/report" className={styles.reportBtn}>
            🎯 Generate Your Own Meme
          </Link>
        </div>
      </div>
    )
  }

  if (loading) {
    return (
      <div className={styles.loadingContainer}>
        <div className={styles.spinner}></div>
        <p>Loading ward memes...</p>
      </div>
    )
  }

  if (error) {
    return (
      <div className={styles.errorContainer}>
        <p className={styles.errorText}>❌ {error}</p>
        <button onClick={() => { setCurrentPage(1); fetchLeaderboard(); }} className={styles.retryBtn}>
          Retry
        </button>
      </div>
    )
  }

  if (!leaderboard || leaderboard.entries.length === 0) {
    return (
      <div className={styles.emptyContainer}>
        <p className={styles.emptyText}>🎨 No memes yet! Be the first to report a pothole and create one.</p>
      </div>
    )
  }

  const totalPages = Math.ceil(leaderboard.total_councillors / itemsPerPage)

  return (
    <div className={styles.galleryContainer}>
      <div className={styles.header}>
        <h1>🖼️ Ward Meme Gallery</h1>
        <p className={styles.subtitle}>Pothole memes generated for councillor wards</p>
      </div>

      <div className={styles.gallery}>
        {leaderboard.entries.map((entry) => (
          <div key={entry.ward_no} className={styles.card}>
            {entry.meme_image_url && (
              <div className={styles.imageContainer}>
                <img
                  src={getImageUrl(entry.meme_image_url)}
                  alt={`Meme for ${entry.councillor_name}`}
                  className={styles.memeImage}
                  loading="lazy"
                />
              </div>
            )}

            <div className={styles.cardContent}>
              <div className={styles.complaintInfo}>
                <p className={styles.rank}>🏆 Rank #{entry.rank}</p>
                <p className={styles.councillorName}>{entry.councillor_name}</p>
                <p className={styles.zone}>📍 {entry.councillor_zone || 'N/A'}</p>
                <p className={styles.count}>📊 {entry.complaint_count} complaints</p>
              </div>

              {entry.contact && (
                <div className={styles.councillorInfo}>
                  <p className={styles.councillorContact}>📞 {entry.contact}</p>
                </div>
              )}

              <div className={styles.actions}>
                {entry.meme_image_url && (
                  <button
                    onClick={() => downloadMeme(entry)}
                    className={styles.downloadBtn}
                    title="Download meme"
                  >
                    ⬇️ Download
                  </button>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className={styles.pagination}>
        <button
          onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
          disabled={currentPage === 1}
          className={styles.paginationBtn}
        >
          ← Previous
        </button>
        <span className={styles.pageInfo}>Page {currentPage} of {totalPages}</span>
        <button
          onClick={() => setCurrentPage((p) => p + 1)}
          disabled={currentPage >= totalPages}
          className={styles.paginationBtn}
        >
          Next →
        </button>
      </div>
    </div>
  )
}
