'use client'

import { useState, useRef, useEffect } from 'react'
import styles from './ComplaintUploadForm.module.css'
import { reverseGeocode } from '@/utils/geocoding'
import { getCouncillorByWard } from '@/utils/councillorData'
import { generateMemeDataUrl } from '@/utils/memeGenerator'
import { API } from '@/utils/config'
import type { CouncillorData } from '@/utils/councillorData'

// Declare Cloudflare Turnstile global
declare global {
  interface Window {
    turnstile?: {
      render: (selector: string, options: any) => string
      reset: (id?: string) => void
      remove: (id?: string) => void
      getResponse: (id?: string) => string | undefined
    }
  }
}

export interface ComplaintResponse {
  complaint_id: string
  ward_no: string
  address_json: any
  councillor: CouncillorData | null
  generated_meme: string | null
  message: string
  twitter_share_text?: string
  whatsapp_share_text?: string
}

interface Props {
  onSuccess: (data: ComplaintResponse) => void
}

const MAX_FILE_SIZE_MB = 5

export default function ComplaintUploadForm({ onSuccess }: Props) {
  const [latitude, setLatitude] = useState<string>('')
  const [longitude, setLongitude] = useState<string>('')
  const [image, setImage] = useState<File | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string>('')
  const [preview, setPreview] = useState<string>('')
  const [captchaToken, setCaptchaToken] = useState<string>('')
  const [captchaEnabled, setCaptchaEnabled] = useState(false)
  const [wardNo, setWardNo] = useState<string | null>(null)
  const [councillor, setCouncillor] = useState<CouncillorData | null>(null)
  const [generatedMemeUrl, setGeneratedMemeUrl] = useState<string | null>(null)
  const [showSuccessView, setShowSuccessView] = useState(false)
  const [frontendMemeEnabled, setFrontendMemeEnabled] = useState(false)
  const [backendEnabled, setBackendEnabled] = useState(true)
  const [memeGenerating, setMemeGenerating] = useState(false)
  const [memeReady, setMemeReady] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)
  const turnstileRef = useRef<string | null>(null)

  // Load Cloudflare Turnstile script (only if site key is provided)
  useEffect(() => {
    const siteKey = process.env.NEXT_PUBLIC_TURNSTILE_SITE_KEY

    // If no site key, CAPTCHA is disabled
    if (!siteKey) {
      setCaptchaToken('disabled') // Set a placeholder token so button is enabled
      setCaptchaEnabled(false)
      return
    }

    setCaptchaEnabled(true)

    // Check if script already loaded
    if (window.turnstile) {
      // Check if widget already exists in the container
      const container = document.getElementById('cf-turnstile')
      if (container && container.innerHTML) {
        // Widget already rendered, skip
        return
      }

      turnstileRef.current = window.turnstile.render('#cf-turnstile', {
        sitekey: siteKey,
        theme: 'light',
        callback: handleTurnstileSuccess,
        'error-callback': handleTurnstileError,
        'expired-callback': handleTurnstileExpire,
      })
      return
    }

    // Check if script is already being loaded
    const existingScript = document.querySelector('script[src*="turnstile"]')
    if (existingScript) {
      // Script already exists, wait for it to load
      existingScript.addEventListener('load', () => {
        if (window.turnstile) {
          const container = document.getElementById('cf-turnstile')
          if (container && !container.innerHTML) {
            turnstileRef.current = window.turnstile.render('#cf-turnstile', {
              sitekey: siteKey,
              theme: 'light',
              callback: handleTurnstileSuccess,
              'error-callback': handleTurnstileError,
              'expired-callback': handleTurnstileExpire,
            })
          }
        }
      })
      return
    }

    const script = document.createElement('script')
    script.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js'
    script.async = true
    script.defer = true
    script.onload = () => {
      if (window.turnstile) {
        const container = document.getElementById('cf-turnstile')
        if (container && !container.innerHTML) {
          turnstileRef.current = window.turnstile.render('#cf-turnstile', {
            sitekey: siteKey,
            theme: 'light',
            callback: handleTurnstileSuccess,
            'error-callback': handleTurnstileError,
            'expired-callback': handleTurnstileExpire,
          })
        }
      }
    }
    document.body.appendChild(script)

    return () => {
      if (turnstileRef.current && window.turnstile) {
        window.turnstile.remove(turnstileRef.current)
      }
    }
  }, [])

  // Check if backend is enabled
  // Set NEXT_PUBLIC_ENABLE_BACKEND=false to completely disable backend submissions
  // Useful for: testing frontend-only, developing without backend, maintenance mode
  useEffect(() => {
    const backendEnabledFlag = process.env.NEXT_PUBLIC_ENABLE_BACKEND !== 'false'
    setBackendEnabled(backendEnabledFlag)
  }, [])

  // Frontend meme generation is only enabled when backend is disabled
  // When backend is available, let the backend handle meme generation
  useEffect(() => {
    if (!backendEnabled) {
      // Backend is disabled/offline - enable frontend meme generation as fallback
      setFrontendMemeEnabled(true)
      console.log('Backend disabled: Using frontend meme generation')
    } else {
      // Backend is enabled - disable frontend meme generation (let backend handle it)
      setFrontendMemeEnabled(false)
      console.log('Backend enabled: Frontend meme generation disabled (backend will handle it)')
    }
  }, [backendEnabled])

  // Auto-fill location on component mount
  useEffect(() => {
    getLocation()
  }, [])

  // Reverse geocode and get ward number when location changes
  useEffect(() => {
    if (!latitude || !longitude || !frontendMemeEnabled) return

    const reverseGeocodeLocation = async () => {
      try {
        const result = await reverseGeocode(parseFloat(latitude), parseFloat(longitude))
        if (result.wardNo) {
          setWardNo(result.wardNo)
          // Get councillor data
          const councillorData = await getCouncillorByWard(result.wardNo)
          setCouncillor(councillorData)
        }
      } catch (error) {
        console.warn('Reverse geocoding error:', error)
      }
    }

    reverseGeocodeLocation()
  }, [latitude, longitude, frontendMemeEnabled])

  // Generate meme preview when image or councillor data changes
  useEffect(() => {
    if (!frontendMemeEnabled || !image || !councillor || !wardNo) {
      setGeneratedMemeUrl(null)
      setMemeReady(false)
      return
    }

    const generatePreview = async () => {
      try {
        setMemeGenerating(true)
        setMemeReady(false)
        console.log('🎬 Generating meme preview with image:', image.name, image.size, 'bytes')
        const memeUrl = await generateMemeDataUrl({
          templateUrl: '/template_1.jpg',
          councillor,
          wardNo,
          potholeImageData: image,
          phoneNumber: (councillor as any).phone || councillor.contact,
        })
        console.log('✓ Meme preview generated successfully')
        setGeneratedMemeUrl(memeUrl)
        setMemeReady(true)
        setError('')
      } catch (error) {
        const errorMsg = error instanceof Error ? error.message : String(error)
        console.error('✗ Meme generation error:', errorMsg)
        setError(`Meme generation failed: ${errorMsg}`)
        setMemeReady(false)
      } finally {
        setMemeGenerating(false)
      }
    }

    generatePreview()
  }, [image, councillor, wardNo, frontendMemeEnabled])

  const handleTurnstileSuccess = (token: string) => {
    setCaptchaToken(token)
    setError('')
  }

  const handleTurnstileError = () => {
    setError('CAPTCHA verification failed. Please try again.')
    setCaptchaToken('')
  }

  const handleTurnstileExpire = () => {
    setCaptchaToken('')
  }

  const getLocation = () => {
    if (!navigator.geolocation) {
      setError('Geolocation is not supported by your browser')
      return
    }

    setLoading(true)
    navigator.geolocation.getCurrentPosition(
      (position) => {
        setLatitude(position.coords.latitude.toString())
        setLongitude(position.coords.longitude.toString())
        setError('')
        setLoading(false)
      },
      (error) => {
        setError(`Error getting location: ${error.message}`)
        setLoading(false)
      }
    )
  }

  const handleImageChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    // Check file size
    const fileSizeMB = file.size / (1024 * 1024)
    if (fileSizeMB > MAX_FILE_SIZE_MB) {
      setError(`File size must be less than ${MAX_FILE_SIZE_MB}MB (current: ${fileSizeMB.toFixed(2)}MB)`)
      setImage(null)
      setPreview('')
      return
    }

    // Check file type
    const allowedTypes = ['image/jpeg', 'image/png', 'image/webp']
    if (!allowedTypes.includes(file.type)) {
      setError('File type must be JPG, PNG, or WebP')
      setImage(null)
      setPreview('')
      return
    }

    setImage(file)
    const reader = new FileReader()
    reader.onloadend = () => {
      setPreview(reader.result as string)
    }
    reader.readAsDataURL(file)
    setError('')
  }

  const handleReset = () => {
    setLatitude('')
    setLongitude('')
    setImage(null)
    setPreview('')
    setGeneratedMemeUrl(null)
    setShowSuccessView(false)
    setMemeReady(false)
    setError('')
    getLocation()
  }

  const handleNativeShare = async () => {
    if (!generatedMemeUrl) return

    const caption = `🏆 Award for Best Potholes: Ward ${wardNo}\nCouncillor: ${councillor?.name}\n\nFix this mess! #ChennaiPotholes #Ward${wardNo}`

    try {
      // Check if Web Share API is supported
      if (navigator.share) {
        // Convert Base64 to Blob to File
        const response = await fetch(generatedMemeUrl)
        const blob = await response.blob()
        const file = new File([blob], `pothole_ward_${wardNo}.jpg`, { type: 'image/jpeg' })

        // Check if we can share files
        if (navigator.canShare && navigator.canShare({ files: [file] })) {
          await navigator.share({
            title: 'Best Pothole Award',
            text: caption,
            files: [file],
          })
          return
        }
      }

      // Fallback: Copy Link/Text if native share fails
      await navigator.clipboard.writeText(caption)
      alert('Caption copied! Image downloading...')

      // Trigger download
      const link = document.createElement('a')
      link.href = generatedMemeUrl
      link.download = `pothole_ward_${wardNo}.jpg`
      link.click()

    } catch (err) {
      console.error('Sharing failed:', err)
    }
  }

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    setError('')

    if (!latitude || !longitude || !image) {
      setError('Please provide location and image')
      return
    }

    setLoading(true)

    try {
      // 1. Generate the Meme (Frontend)
      let memeUrl = null
      if (frontendMemeEnabled && councillor && wardNo) {
        memeUrl = await generateMemeDataUrl({
          templateUrl: '/template_1.jpg',
          councillor,
          wardNo,
          potholeImageData: image,
          phoneNumber: (councillor as any).phone || councillor.contact,
        })
        setGeneratedMemeUrl(memeUrl)
      }

      // 2. Offline Mode Flow
      if (!backendEnabled) {
        if (!memeUrl) throw new Error('Could not generate meme locally')

        // Switch to Success View immediately
        setShowSuccessView(true)
        setLoading(false)
        return
      }

      // 3. Online Mode Flow (Backend Upload)
      const formData = new FormData()
      formData.append('latitude', latitude)
      formData.append('longitude', longitude)
      formData.append('image', image)
      formData.append('captcha_token', captchaToken)

      const response = await fetch(API.UPLOAD_COMPLAINT(), {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) throw new Error('Upload failed')

      const data: ComplaintResponse = await response.json()
      if (memeUrl) data.generated_meme = memeUrl

      onSuccess(data)
      handleReset()

    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
    } finally {
      setLoading(false)
    }
  }

  // 1. SUCCESS VIEW (Offline/Meme Mode)
  if (showSuccessView && generatedMemeUrl) {
    return (
      <div className={styles.formContainer}>
        <div className={styles.successWrapper}>
          <div className={styles.successHeader}>
            <span className={styles.successIcon}>🏆</span>
            <h2>Award Generated!</h2>
            <p>Ready to shame... err, share.</p>
          </div>

          <div className={styles.memeDisplay}>
            <img src={generatedMemeUrl} alt="Generated Award" />
          </div>

          <div className={styles.actionButtons}>
            <button
              onClick={handleNativeShare}
              className={styles.sharePrimaryBtn}
            >
              📤 Share Image
            </button>

            <button
              onClick={() => {
                const text = `🏆 Award for Best Potholes: Ward ${wardNo}\nCouncillor: ${councillor?.name}\n#ChennaiPotholes`
                navigator.clipboard.writeText(text)
                alert('Caption copied to clipboard!')
              }}
              className={styles.copyBtn}
            >
              📋 Copy Caption
            </button>

            <button
              onClick={handleReset}
              className={styles.resetBtn}
            >
              🔄 Create Another
            </button>
          </div>
        </div>
      </div>
    )
  }

  // 2. FORM VIEW (Default)
  return (
    <div className={styles.formContainer}>
      <div className={styles.formWrapper}>
        {error && <div className={styles.error}>{error}</div>}

        {!backendEnabled && (
          <div className={styles.backendDisabledWarning}>
            <span>⚡</span> Offline Mode: Memes will be generated on your device.
          </div>
        )}

        <form onSubmit={handleSubmit} className={styles.form}>
          {/* Image Upload Area */}
          <div className={styles.formGroup}>
            <div
              className={`${styles.imageUpload} ${preview ? styles.hasImage : ''}`}
              onClick={() => fileInputRef.current?.click()}
            >
              {preview ? (
                <img src={preview} alt="Preview" className={styles.previewImage} />
              ) : (
                <div className={styles.uploadPlaceholder}>
                  <span className={styles.uploadIcon}>📸</span>
                  <p>Tap to take photo</p>
                </div>
              )}
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                onChange={handleImageChange}
                hidden
              />
            </div>
          </div>

          {/* Location Area (Compact) */}
          <div className={styles.locationBar}>
            <div className={styles.coords}>
              {latitude ? (
                <span>📍 {latitude.slice(0, 6)}, {longitude.slice(0, 6)}</span>
              ) : (
                <span className={styles.placeholderText}>Location needed</span>
              )}
            </div>
            <button
              type="button"
              onClick={getLocation}
              disabled={loading}
              className={styles.gpsButton}
            >
              {latitude ? 'Update GPS' : '📍 Get GPS'}
            </button>
          </div>

          {captchaEnabled && backendEnabled && (
            <div id="cf-turnstile" style={{ margin: '0 auto' }}></div>
          )}

          {image && frontendMemeEnabled && !memeReady && (
            <div className={styles.memeGeneratingIndicator}>
              <span className={styles.memeGeneratingIcon}>⚙️</span>
              Generating meme preview... (this may take a few seconds)
            </div>
          )}

          <button
            type="submit"
            disabled={
              !image ||
              loading ||
              Boolean(image && frontendMemeEnabled && !memeReady) ||
              Boolean(captchaEnabled && backendEnabled && !captchaToken)
            }
            className={styles.submitButton}
            title={
              !image
                ? 'Please upload a photo first'
                : captchaEnabled && backendEnabled && !captchaToken
                  ? 'Please complete the CAPTCHA verification'
                  : image && frontendMemeEnabled && !memeReady
                    ? 'Waiting for meme preview to generate...'
                    : ''
            }
          >
            {loading ? (
              <>
                <span className={styles.spinner}></span> Uploading...
              </>
            ) : !image ? (
              '📸 Upload Photo First'
            ) : captchaEnabled && backendEnabled && !captchaToken ? (
              '🔒 Complete CAPTCHA...'
            ) : memeReady ? (
              '🔥 Generate Meme'
            ) : image && frontendMemeEnabled ? (
              '⏳ Wait for preview...'
            ) : (
              '🔥 Generate Meme'
            )}
          </button>
        </form>
      </div>
    </div>
  )
}
