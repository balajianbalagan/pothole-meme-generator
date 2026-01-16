'use client'

import { useState } from 'react'
import Link from 'next/link'
import styles from './ComplaintResultCard.module.css'
import { ComplaintResponse } from './ComplaintUploadForm'
import { API } from '@/utils/config'
import { FaCopy, FaDownload, FaArrowRight, FaEye, FaShareNodes } from 'react-icons/fa6'

interface Props {
  data: ComplaintResponse
  onReportAnother?: () => void
}

export default function ComplaintResultCard({ data, onReportAnother }: Props) {
  const [copied, setCopied] = useState(false)

  const getImageUrl = (memeUrl: string) => {
    if (!memeUrl) return ''
    if (memeUrl.startsWith('http')) return memeUrl
    // If it's just a filename, construct the full URL
    if (!memeUrl.includes('/')) {
      return API.IMAGES(memeUrl)
    }
    return API.MEME_URL(memeUrl)
  }

  const copyToClipboard = async () => {
    const text = `🚨 Pothole Report 🚨
Ward: ${data.ward_no}
Complaint ID: ${data.complaint_id}
Location: ${data.address_json.display_name || 'Unknown'}
Councillor: ${data.councillor?.name || 'Unknown'}
${data.councillor?.contact ? `Contact: ${data.councillor.contact}` : ''}
${data.councillor?.zone ? `Zone: ${data.councillor.zone}` : ''}`

    try {
      await navigator.clipboard.writeText(text)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch (err) {
      console.error('Failed to copy:', err)
    }
  }

  const downloadMeme = async () => {
    if (!data.generated_meme) return

    try {
      let blob: Blob

      // Handle data URLs
      if (data.generated_meme.startsWith('data:')) {
        const arr = data.generated_meme.split(',')
        const mimeMatch = arr[0].match(/:(.*?);/)
        const mimeType = mimeMatch ? mimeMatch[1] : 'image/png'
        const bstr = atob(arr[1])
        const n = bstr.length
        const u8arr = new Uint8Array(n)
        for (let i = 0; i < n; i++) {
          u8arr[i] = bstr.charCodeAt(i)
        }
        blob = new Blob([u8arr], { type: mimeType })
      } else {
        // Handle regular URLs
        const imageUrl = getImageUrl(data.generated_meme)
        const response = await fetch(imageUrl)
        blob = await response.blob()
      }

      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `councillor-card-${data.complaint_id}.png`
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
    } catch (err) {
      console.error('Failed to download:', err)
    }
  }

  const shareToSocialMedia = async () => {
    if (!data.generated_meme) return

    // Construct the public URL to the complaint page
    // OpenGraph will handle showing the meme image
    const shareUrl = `${window.location.origin}/complaint/${data.complaint_id}`

    // Craft concise, tweet-friendly share text
    const location = data.address_json.road || data.address_json.display_name?.split(',')[0] || 'Chennai'
    const councillor = data.councillor?.name || 'Ward Councillor'

    const shareText = data.twitter_share_text ||
      `🚨 Pothole Alert - Ward ${data.ward_no}\n\n📍 ${location}\n👤 ${councillor}\n\nReported via PotholeMemer.com\n\n#FixOurRoads #Chennai #PotholeAlert`

    try {
      // Try Web Share API (works on mobile and some desktop browsers)
      if (navigator.share) {
        await navigator.share({
          title: `Pothole Report - Ward ${data.ward_no}`,
          text: shareText,
          url: shareUrl // Share URL instead of file - works better with text
        })
      } else {
        // Fallback: Open WhatsApp share for desktop
        const whatsappUrl = `https://api.whatsapp.com/send?text=${encodeURIComponent(shareText + '\n\n' + shareUrl)}`
        window.open(whatsappUrl, '_blank')
      }
    } catch (err) {
      console.error('Share failed:', err)
      // If share was cancelled or failed, offer to copy link
      if (err instanceof Error && err.name !== 'AbortError') {
        try {
          await navigator.clipboard.writeText(`${shareText}\n\n${shareUrl}`)
          alert('Share link copied to clipboard! You can now paste it on any social media platform.')
        } catch {
          alert('Unable to share. Please try again.')
        }
      }
    }
  }

  return (
    <div className={styles.resultContainer}>
      {/* Success Header */}
      <div className={styles.successHeader}>
        <span className={styles.checkmark}>✓</span>
        <h2>Complaint Registered Successfully!</h2>
        <p>{data.message}</p>
      </div>

      {/* Main Grid Layout */}
      <div className={styles.gridLayout}>
        {/* Left: Meme Card */}
        {data.generated_meme && (
          <div className={styles.memeSection}>
            <div className={styles.memeCard}>
              <img
                src={getImageUrl(data.generated_meme)}
                alt="Councillor Card"
                className={styles.memeImage}
                onError={(e) => {
                  const img = e.target as HTMLImageElement
                  console.error('Image failed to load from:', img.src)
                }}
                onLoad={() => {
                  console.log('Councillor card loaded successfully')
                }}
              />
              <div className={styles.memeActions}>
                <button onClick={downloadMeme} className={styles.downloadBtn} title="Download card">
                  <FaDownload /> Download
                </button>
                <button onClick={shareToSocialMedia} className={styles.shareBtn} title="Share to social media">
                  <FaShareNodes /> Share to Social Media
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Right: Details Section */}
        <div className={styles.detailsColumn}>
          {/* Complaint Details */}
          <div className={styles.detailsSection}>
            <h3>Report Details</h3>
            <div className={styles.details}>
              <div className={styles.detailRow}>
                <span className={styles.label}>ID:</span>
                <span className={styles.value}>{data.complaint_id}</span>
              </div>
              <div className={styles.detailRow}>
                <span className={styles.label}>Ward:</span>
                <span className={styles.value}>{data.ward_no}</span>
              </div>
              <div className={styles.detailRow}>
                <span className={styles.label}>Location:</span>
                <span className={styles.value}>{data.address_json.display_name || 'N/A'}</span>
              </div>
              {data.address_json.road && (
                <div className={styles.detailRow}>
                  <span className={styles.label}>Road:</span>
                  <span className={styles.value}>{data.address_json.road}</span>
                </div>
              )}
              {data.address_json.city && (
                <div className={styles.detailRow}>
                  <span className={styles.label}>City:</span>
                  <span className={styles.value}>{data.address_json.city}</span>
                </div>
              )}
              {data.address_json.postcode && (
                <div className={styles.detailRow}>
                  <span className={styles.label}>Postcode:</span>
                  <span className={styles.value}>{data.address_json.postcode}</span>
                </div>
              )}
            </div>
          </div>

          {/* Councillor Section */}
          {data.councillor && (
            <div className={styles.councillorSection}>
              <h3>Ward Councillor</h3>
              <div className={styles.councillorCard}>
                {data.councillor.image_url && (
                  <img
                    src={data.councillor.image_url}
                    alt={data.councillor.name}
                    className={styles.councillorImage}
                  />
                )}
                <div className={styles.councillorInfo}>
                  <h4>{data.councillor.name}</h4>
                  {data.councillor.zone && <p className={styles.zone}>📍 {data.councillor.zone}</p>}
                  {data.councillor.contact && (
                    <a href={`tel:${data.councillor.contact}`} className={styles.contact}>
                      📞 {data.councillor.contact}
                    </a>
                  )}
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Official Complaint Channels */}
      <div className={styles.officialChannels}>
        <h3>📢 Take Action: File Official Complaint</h3>
        <p className={styles.officialChannelsDesc}>
          Sharing the meme creates awareness, but for formal action, please also register your
          complaint through official TN Government channels:
        </p>
        <div className={styles.channelButtons}>
          <a
            href="https://frs.tnhw.pmis.cloud/#/register"
            target="_blank"
            rel="noopener noreferrer"
            className={styles.govPortalBtn}
          >
            <span className={styles.btnIcon}>🏛️</span>
            <div className={styles.btnContent}>
              <strong>TN Highway Portal</strong>
              <span>Official Government Complaint Registration</span>
            </div>
          </a>
          <a
            href="https://play.google.com/store/apps/details?id=com.nammasaalai&hl=en_IN"
            target="_blank"
            rel="noopener noreferrer"
            className={styles.appStoreBtn}
          >
            <span className={styles.btnIcon}>📱</span>
            <div className={styles.btnContent}>
              <strong>Namma Salai App</strong>
              <span>Download Official Road Complaint App</span>
            </div>
          </a>
        </div>
        <p className={styles.officialNote}>
          💡 <strong>Pro Tip:</strong> File official complaint + Share meme = Maximum impact! Use
          both channels to ensure your voice is heard.
        </p>
      </div>

      {/* Bottom Actions */}
      <div className={styles.actions}>
        <Link href={`/complaint/${data.complaint_id}`} className={styles.viewDetailsBtn}>
          <FaEye /> View Full Details
        </Link>
        <button onClick={copyToClipboard} className={styles.copyBtn}>
          <FaCopy /> {copied ? 'Copied!' : 'Copy Details'}
        </button>
        <button
          onClick={onReportAnother ? onReportAnother : () => window.location.reload()}
          className={styles.reportBtn}
        >
          <FaArrowRight /> Report Another
        </button>
      </div>
    </div>
  )
}
