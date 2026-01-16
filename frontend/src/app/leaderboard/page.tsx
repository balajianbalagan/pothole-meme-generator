'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import styles from './page.module.css'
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

export default function LeaderboardPage() {
  const [leaderboard, setLeaderboard] = useState<LeaderboardData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string>('')
  const [backendEnabled, setBackendEnabled] = useState(true)
  const limit = 50
  const [offset, setOffset] = useState(0)

  useEffect(() => {
    const backendEnabledFlag = process.env.NEXT_PUBLIC_ENABLE_BACKEND !== 'false'
    setBackendEnabled(backendEnabledFlag)

    if (backendEnabledFlag) {
      fetchLeaderboard()
    } else {
      setLoading(false)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  useEffect(() => {
    if (backendEnabled) {
      fetchLeaderboard()
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [offset, backendEnabled])

  const fetchLeaderboard = async () => {
    setLoading(true)
    setError('')

    try {
      const response = await fetch(
        API.LEADERBOARD(limit, offset)
      )

      if (!response.ok) {
        throw new Error('Failed to fetch leaderboard')
      }

      const data: LeaderboardData = await response.json()
      setLeaderboard(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      setLeaderboard(null)
    } finally {
      setLoading(false)
    }
  }

  const getMemeImageUrl = (memeUrl: string | null): string => {
    if (!memeUrl) return ''
    if (memeUrl.startsWith('http')) return memeUrl
    return API.MEME_URL(memeUrl)
  }

  return (
    <div className={styles.container}>
      {/* Header */}
      <div className={styles.header}>
        <div className={styles.headerContent}>
          <h1>🏆 Pothole Leaderboard</h1>
          <p>Councillors with the most reported potholes in their wards</p>
          <Link href="/" className={styles.homeLink}>
            ← Back to Home
          </Link>
        </div>
      </div>

      {/* Coming Soon - When Backend Disabled */}
      {!backendEnabled && !loading && (
        <div className={styles.comingSoonContainer}>
          <div className={styles.comingSoonBox}>
            <p className={styles.comingSoonIcon}>🚀</p>
            <h2>Coming Soon</h2>
            <p>The leaderboard will be available when the backend is enabled.</p>
            <p className={styles.comingSoonSubtext}>
              Leaderboards will showcase the top councillors with the most reported potholes in their wards.
            </p>
            <Link href="/report" className={styles.reportBtn}>
              🎯 Report a Pothole Instead
            </Link>
          </div>
        </div>
      )}

      {/* Stats */}
      {leaderboard && (
        <div className={styles.stats}>
          <div className={styles.statCard}>
            <span className={styles.statNumber}>{leaderboard.total_councillors}</span>
            <span className={styles.statLabel}>Councillors</span>
          </div>
          <div className={styles.statCard}>
            <span className={styles.statNumber}>{leaderboard.total_complaints}</span>
            <span className={styles.statLabel}>Total Complaints</span>
          </div>
        </div>
      )}

      {/* Loading State */}
      {loading && (
        <div className={styles.loadingContainer}>
          <div className={styles.spinner}></div>
          <p>Loading leaderboard...</p>
        </div>
      )}

      {/* Error State */}
      {error && !loading && (
        <div className={styles.errorContainer}>
          <p className={styles.errorMessage}>{error}</p>
          <button onClick={fetchLeaderboard} className={styles.retryBtn}>
            🔄 Try Again
          </button>
        </div>
      )}

      {/* Leaderboard Table */}
      {leaderboard && !loading && (
        <>
          <div className={styles.tableWrapper}>
            <table className={styles.leaderboardTable}>
              <thead>
                <tr>
                  <th>Rank</th>
                  <th>Councillor</th>
                  <th>Zone</th>
                  <th>Complaints</th>
                  <th>Meme Card</th>
                  <th>Contact</th>
                </tr>
              </thead>
              <tbody>
                {leaderboard.entries.length > 0 ? (
                  leaderboard.entries.map((entry) => (
                    <tr key={`${entry.ward_no}-${entry.rank}`}>
                      <td className={styles.rankCell}>
                        <span className={styles.rank}>{entry.rank}</span>
                      </td>
                      <td className={styles.nameCell}>
                        <span className={styles.name}>{entry.councillor_name}</span>
                      </td>
                      <td className={styles.zoneCell}>
                        {entry.councillor_zone ? `📍 ${entry.councillor_zone}` : 'N/A'}
                      </td>
                      <td className={styles.countCell}>
                        <span className={styles.count}>{entry.complaint_count}</span>
                      </td>
                      <td className={styles.memeCell}>
                        {entry.meme_image_url ? (
                          <div className={styles.memePreview}>
                            <img
                              src={getMemeImageUrl(entry.meme_image_url)}
                              alt={`${entry.councillor_name} meme`}
                              className={styles.memeThumbnail}
                            />
                            <a
                              href={getMemeImageUrl(entry.meme_image_url)}
                              target="_blank"
                              rel="noopener noreferrer"
                              className={styles.viewMemeBtn}
                              title="View meme image"
                            >
                              👁️ View
                            </a>
                          </div>
                        ) : (
                          <span className={styles.noMeme}>No meme yet</span>
                        )}
                      </td>
                      <td className={styles.contactCell}>
                        {entry.contact ? (
                          <a href={`tel:${entry.contact}`} className={styles.phoneLink}>
                            📞 {entry.contact}
                          </a>
                        ) : (
                          <span className={styles.noContact}>N/A</span>
                        )}
                      </td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={6} className={styles.noDataCell}>
                      <p>No councillors with complaints yet</p>
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          {/* Pagination */}
          {leaderboard.entries.length > 0 && (
            <div className={styles.pagination}>
              <button
                onClick={() => setOffset(Math.max(0, offset - limit))}
                disabled={offset === 0}
                className={styles.paginationBtn}
              >
                ← Previous
              </button>
              <span className={styles.pageInfo}>
                Showing {offset + 1} - {Math.min(offset + limit, leaderboard.total_councillors)} of{' '}
                {leaderboard.total_councillors}
              </span>
              <button
                onClick={() => setOffset(offset + limit)}
                disabled={offset + limit >= leaderboard.total_councillors}
                className={styles.paginationBtn}
              >
                Next →
              </button>
            </div>
          )}
        </>
      )}

      {/* Empty State */}
      {leaderboard && !loading && leaderboard.entries.length === 0 && (
        <div className={styles.emptyState}>
          <p className={styles.emptyIcon}>📊</p>
          <p className={styles.emptyText}>No complaints reported yet. Be the first to report a pothole!</p>
          <Link href="/report" className={styles.reportBtn}>
            🚀 Report a Pothole
          </Link>
        </div>
      )}
    </div>
  )
}
