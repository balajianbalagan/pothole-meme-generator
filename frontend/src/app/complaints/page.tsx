'use client'

import { useState, useEffect, Suspense } from 'react'
import Link from 'next/link'
import { useSearchParams } from 'next/navigation'
import styles from './page.module.css'
import { getCouncillorByWard } from '@/utils/councillorData'
import { generateMemeDataUrl } from '@/utils/memeGenerator'
import type { CouncillorData } from '@/utils/councillorData'

function ComplaintsPageContent() {
  const searchParams = useSearchParams()
  const wardParam = searchParams.get('ward')

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string>('')
  const [memeUrl, setMemeUrl] = useState<string | null>(null)
  const [councillor, setCouncillor] = useState<CouncillorData | null>(null)
  const [wardNo, setWardNo] = useState<string | null>(null)

  useEffect(() => {
    const generateMeme = async () => {
      try {
        if (!wardParam) {
          setError('Ward number not provided. Please access this page with ?ward=XXX')
          setLoading(false)
          return
        }

        setWardNo(wardParam)
        console.log(`🔍 Loading councillor data for ward: ${wardParam}`)

        // Fetch councillor data
        const councillorData = await getCouncillorByWard(wardParam)
        if (!councillorData) {
          setError(`No councillor found for ward ${wardParam}`)
          setLoading(false)
          return
        }

        setCouncillor(councillorData)
        console.log(`✓ Councillor found: ${councillorData.name}`)

        // Load default pothole image
        console.log('📥 Loading default pothole image...')
        const potholeResponse = await fetch('/default_pothole.png')
        if (!potholeResponse.ok) {
          throw new Error('Failed to load default pothole image')
        }
        const potholeBlob = await potholeResponse.blob()

        // Generate meme
        console.log('🎬 Generating meme...')
        const generatedUrl = await generateMemeDataUrl({
          templateUrl: '/template_1.jpg',
          councillor: councillorData,
          wardNo: wardParam,
          potholeImageData: potholeBlob,
          phoneNumber: councillorData.phone || councillorData.contact,
        })

        setMemeUrl(generatedUrl)
        console.log('✓ Meme generated successfully')
        setLoading(false)
      } catch (err) {
        const errorMsg = err instanceof Error ? err.message : String(err)
        console.error('Error generating meme:', errorMsg)
        setError(`Failed to generate meme: ${errorMsg}`)
        setLoading(false)
      }
    }

    generateMeme()
  }, [wardParam])

  if (loading) {
    return (
      <div className={styles.container}>
        <div className={styles.loadingBox}>
          <div className={styles.spinner}></div>
          <p>Generating pothole meme for Ward {wardParam}...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className={styles.container}>
        <div className={styles.errorBox}>
          <h1>Error</h1>
          <p>{error}</p>
          <Link href="/report" className={styles.backBtn}>
            Back to Report
          </Link>
        </div>
      </div>
    )
  }

  if (!memeUrl || !councillor) {
    return (
      <div className={styles.container}>
        <div className={styles.errorBox}>
          <h1>No Meme Generated</h1>
          <p>Could not generate meme for the requested ward.</p>
          <Link href="/report" className={styles.backBtn}>
            Back to Report
          </Link>
        </div>
      </div>
    )
  }

  return (
    <div className={styles.container}>
      <div className={styles.content}>
        <div className={styles.header}>
          <h1>Ward {wardNo} Pothole Report</h1>
          <p className={styles.subtitle}>Councillor: {councillor.name}</p>
        </div>

        {/* Meme Preview */}
        <div className={styles.memeSection}>
          <div className={styles.memeContainer}>
            <img src={memeUrl} alt="Pothole meme" className={styles.meme} />
          </div>
        </div>

        {/* Share Section */}
        <div className={styles.shareSection}>
          <h2>Share This Report</h2>

          <div className={styles.shareTexts}>
            <div className={styles.textBox}>
              <label>Twitter Share Text:</label>
              <textarea
                readOnly
                value={`Check out this pothole meme! Ward ${wardNo} - ${councillor.name}\n\n${typeof window !== 'undefined' ? window.location.href : ''}`}
                className={styles.textarea}
              />
              <button
                className={styles.copyBtn}
                onClick={() => {
                  const text = `Check out this pothole meme! Ward ${wardNo} - ${councillor.name}\n\n${window.location.href}`
                  navigator.clipboard.writeText(text)
                }}
              >
                Copy Text
              </button>
            </div>

            <div className={styles.textBox}>
              <label>WhatsApp Share Text:</label>
              <textarea
                readOnly
                value={`Pothole Alert: Ward ${wardNo}\n${councillor.name}\n\n${typeof window !== 'undefined' ? window.location.href : ''}\n\nHelp report potholes in your area!`}
                className={styles.textarea}
              />
              <button
                className={styles.copyBtn}
                onClick={() => {
                  const text = `Pothole Alert: Ward ${wardNo}\n${councillor.name}\n\n${window.location.href}\n\nHelp report potholes in your area!`
                  navigator.clipboard.writeText(text)
                }}
              >
                Copy Text
              </button>
            </div>
          </div>

          <div className={styles.shareButtons}>
            {/* Twitter Share */}
            <button
              className={styles.twitterBtn}
              onClick={() => {
                const text = `🚨 Pothole Report - Ward ${wardNo}\n${councillor.name}\n\n${window.location.href}`
                window.open(
                  `https://twitter.com/intent/tweet?text=${encodeURIComponent(text)}`,
                  '_blank'
                )
              }}
            >
              𝕏 Share on Twitter
            </button>

            {/* WhatsApp Share */}
            <button
              className={styles.whatsappBtn}
              onClick={() => {
                const text = `🚨 Pothole Alert!\n\nWard: ${wardNo}\nCouncillor: ${councillor.name}\n\n${window.location.href}\n\nHelp report and fix potholes in your area!`
                window.open(
                  `https://wa.me/?text=${encodeURIComponent(text)}`,
                  '_blank'
                )
              }}
            >
              💬 Share on WhatsApp
            </button>

            {/* Download */}
            <button
              className={styles.downloadBtn}
              onClick={() => {
                const link = document.createElement('a')
                link.href = memeUrl
                link.download = `pothole-meme-ward-${wardNo}.jpg`
                document.body.appendChild(link)
                link.click()
                document.body.removeChild(link)
              }}
            >
              ⬇️ Download Meme
            </button>
          </div>
        </div>

        {/* Back Link */}
        <div className={styles.footer}>
          <Link href="/report" className={styles.backBtn}>
            Report Another Pothole
          </Link>
          <Link href="/leaderboard" className={styles.leaderboardBtn}>
            View Leaderboard
          </Link>
        </div>
      </div>
    </div>
  )
}

export default function ComplaintsPage() {
  return (
    <Suspense
      fallback={
        <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '100vh' }}>
          <div style={{ textAlign: 'center' }}>
            <div style={{
              width: '3rem',
              height: '3rem',
              border: '4px solid rgba(0, 112, 243, 0.3)',
              borderTopColor: '#0070f3',
              borderRadius: '50%',
              animation: 'spin 0.8s linear infinite',
              margin: '0 auto 1rem'
            }}></div>
            <p>Loading complaint...</p>
          </div>
        </div>
      }
    >
      <ComplaintsPageContent />
    </Suspense>
  )
}
