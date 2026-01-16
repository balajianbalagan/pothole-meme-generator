'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import styles from '../page.module.css'
import { usePotholeStore } from '../store'
import { API } from '@/utils/config'

const jokes = [
  "Why did the pothole go to the party? To break the ice!",
  "What do you call a lazy pothole? A road bump.",
  "Our AI is working hard... probably harder than the road repair crew.",
  "Generating laughs... and maybe some road rage.",
  "This is taking longer than a traffic jam on a Monday morning.",
]

export default function CreateMeme() {
  const router = useRouter()
  const { image, lat, lng, imageUrl } = usePotholeStore()
  const [description, setDescription] = useState('')
  const [loading, setLoading] = useState(false)
  const [joke, setJoke] = useState(jokes[0])
  const [memeUrl, setMemeUrl] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!image || !lat || !lng) {
      router.push('/')
    }
  }, [image, lat, lng, router])

  useEffect(() => {
    let interval: NodeJS.Timeout
    if (loading) {
      interval = setInterval(() => {
        setJoke(jokes[Math.floor(Math.random() * jokes.length)])
      }, 2000)
    }
    return () => clearInterval(interval)
  }, [loading])

  const handleGenerateMeme = async () => {
    if (!image || lat === null || lng === null) {
      setError('Missing required data. Please go back and try again.')
      return
    }

    const formData = new FormData()
    formData.append('image', image)
    formData.append('lat', lat.toString())
    formData.append('lng', lng.toString())
    if (description) {
      formData.append('description', description)
    }

    setLoading(true)
    setError(null)

    try {
      const response = await fetch(API.UPLOAD_MEME(), {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        throw new Error('Failed to generate meme')
      }

      const data = await response.json()
      setMemeUrl(data.memeUrl) // Assuming the backend returns the meme URL
    } catch (error) {
      setError('Failed to generate meme. Please try again.')
      console.error(error)
    } finally {
      setLoading(false)
    }
  }

  if (!imageUrl) {
    return null // Or a loading spinner
  }

  return (
    <main className={styles.main}>
      <div className={styles.container}>
        <h2>Create a Pothole Meme</h2>
        <div className={styles.imagePreview}>
          <img src={imageUrl} alt="Pothole" />
        </div>

        {memeUrl && (
          <div className={styles.memeResult}>
            <h3>Your Pothole Meme!</h3>
            <img src={memeUrl} alt="Generated Pothole Meme" />
          </div>
        )}

        {loading ? (
          <div className={styles.loadingContainer}>
            <p>{joke}</p>
            <div className={styles.spinner}></div>
          </div>
        ) : (
          !memeUrl && (
            <>
              <textarea
                className={styles.textarea}
                placeholder="Optional: Add a description or a funny caption"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
              />
              <button onClick={handleGenerateMeme} className={styles.button}>
                Generate Meme
              </button>
            </>
          )
        )}
        {error && <p className={styles.error}>{error}</p>}
      </div>
    </main>
  )
}
