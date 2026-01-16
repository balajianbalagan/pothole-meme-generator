/**
 * Client-side Meme Generator
 * Generates pothole report memes using canvas and template image
 */

import type { CouncillorData } from './councillorData'

interface MemeGeneratorOptions {
  templateUrl: string
  councillor: CouncillorData
  wardNo: string
  potholeImageData: string | Blob
  phoneNumber?: string // Used for the 3rd box (Outstanding Complaints/Phone)
}

/* -----------------------------------------------------
 * Utilities
 * --------------------------------------------------- */

function loadImage(src: string | Blob): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const img = new Image()
    img.crossOrigin = 'anonymous'

    let objectUrl: string | null = null

    img.onload = () => {
      console.log('Image loaded:', {
        src: src instanceof Blob ? 'Blob' : src,
        width: img.width,
        height: img.height,
      })
      if (objectUrl) URL.revokeObjectURL(objectUrl)
      resolve(img)
    }

    img.onerror = (err) => {
      console.error('Image load error:', {
        src: src instanceof Blob ? 'Blob' : src,
        error: err,
      })
      if (objectUrl) URL.revokeObjectURL(objectUrl)
      reject(new Error(`Failed to load image: ${src instanceof Blob ? 'Blob' : src}`))
    }

    if (src instanceof Blob) {
      try {
        objectUrl = URL.createObjectURL(src)
        img.src = objectUrl
      } catch (err) {
        console.error('Failed to create object URL from Blob:', err)
        reject(new Error(`Failed to create object URL: ${err instanceof Error ? err.message : String(err)}`))
      }
    } else {
      img.src = src
    }
  })
}

function cropImageToDimensions(
  img: HTMLImageElement,
  targetWidth: number,
  targetHeight: number,
  bias: 'center' | 'top' = 'center'
): HTMLCanvasElement {
  const canvas = document.createElement('canvas')
  const ctx = canvas.getContext('2d')!

  // Calculate scale to cover the target area
  const scale = Math.max(targetWidth / img.width, targetHeight / img.height)
  const scaledWidth = img.width * scale
  const scaledHeight = img.height * scale

  const offsetX = (scaledWidth - targetWidth) / 2
  const offsetY =
    bias === 'top'
      ? (scaledHeight - targetHeight) / 5 // Higher bias for faces
      : (scaledHeight - targetHeight) / 2

  canvas.width = targetWidth
  canvas.height = targetHeight

  ctx.drawImage(img, -offsetX, -offsetY, scaledWidth, scaledHeight)
  return canvas
}

function drawCenteredText(
  ctx: CanvasRenderingContext2D,
  text: string,
  x: number,
  y: number,
  font: string,
  maxWidth?: number
) {
  ctx.font = font
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'
  ctx.fillStyle = '#000000' // Bold Black
  
  if (maxWidth) {
    const words = text.split(' ')
    let line = ''
    const lines: string[] = []
    
    for (const word of words) {
      const test = line ? `${line} ${word}` : word
      if (ctx.measureText(test).width > maxWidth) {
        lines.push(line)
        line = word
      } else {
        line = test
      }
    }
    if (line) lines.push(line)
    
    // Line height multiplier
    const fontSize = parseInt(font, 10)
    const lineHeight = fontSize * 1.15
    let currentY = y - ((lines.length - 1) * lineHeight) / 2
    
    for (const l of lines) {
      ctx.fillText(l, x, currentY)
      currentY += lineHeight
    }
  } else {
    ctx.fillText(text, x, y)
  }
}

/* -----------------------------------------------------
 * Meme Generator
 * --------------------------------------------------- */

export async function generateMeme(
  options: MemeGeneratorOptions
): Promise<Blob> {
  console.log('🎬 Starting meme generation with options:', {
    templateUrl: options.templateUrl,
    councillor: options.councillor.name,
    wardNo: options.wardNo,
    phoneNumber: options.phoneNumber,
    potholeImageDataType: options.potholeImageData instanceof Blob ? 'Blob' : 'string',
  })

  const templateImg = await loadImage(options.templateUrl)
  console.log('✓ Template image loaded')

  const canvas = document.createElement('canvas')
  const ctx = canvas.getContext('2d')!
  if (!ctx) throw new Error('Failed to get canvas context')

  canvas.width = templateImg.width
  canvas.height = templateImg.height
  console.log('✓ Canvas created:', { width: canvas.width, height: canvas.height })

  // 1. Draw Template Background
  ctx.drawImage(templateImg, 0, 0)

  /* ---------- Layout Configuration ---------- */

  // IMAGE AREA (Expanded height, narrower width - cropped on sides)
  const frameW = canvas.width * 0.61   // Narrower width (was 0.68)
  const frameH = canvas.height * 0.42  // Taller height (was 0.34)
  const frameX = (canvas.width - frameW) / 2 // Centered horizontally
  const frameY = canvas.height * 0.29  // Adjusted position (was 0.33)
  
  // Seamless Split: 50% Councillor, 50% Pothole
  const halfW = frameW / 2
  
  /* ---------- Councillor Image (Left Half) ---------- */

  try {
    if (options.councillor.image_url) {
      const councillorImg = await loadImage(options.councillor.image_url)
      const cropped = cropImageToDimensions(
        councillorImg,
        halfW,
        frameH,
        'top'
      )
      ctx.drawImage(cropped, frameX, frameY)
    } else {
      throw new Error('No image URL')
    }
  } catch {
    ctx.fillStyle = '#f0f0f0'
    ctx.fillRect(frameX, frameY, halfW, frameH)
    drawCenteredText(
      ctx,
      'No Photo',
      frameX + halfW / 2,
      frameY + frameH / 2,
      `bold ${canvas.height * 0.02}px Arial`
    )
  }

  /* ---------- Pothole Image (Right Half) ---------- */

  let potholeImg: HTMLImageElement
  try {
    potholeImg = await loadImage(options.potholeImageData)
    console.log('✓ Pothole image loaded successfully:', {
      width: potholeImg.width,
      height: potholeImg.height,
      naturalWidth: potholeImg.naturalWidth,
      naturalHeight: potholeImg.naturalHeight,
    })
  } catch (err) {
    console.error('✗ Failed to load pothole image:', err)
    throw new Error(`Failed to load pothole image: ${err instanceof Error ? err.message : String(err)}`)
  }

  const croppedPothole = cropImageToDimensions(
    potholeImg,
    halfW,
    frameH,
    'center'
  )
  ctx.drawImage(croppedPothole, frameX + halfW, frameY)

  // Inner Border for clarity
  ctx.strokeStyle = 'rgba(0,0,0,0.8)'
  ctx.lineWidth = 2
  ctx.strokeRect(frameX, frameY, frameW, frameH)

  /* ---------- Text Fields ---------- */

  const baseFontSize = Math.max(canvas.height * 0.035, 16)

  // Text position
  const textBoxY = canvas.height * 0.82

  // 1. Ward Number (Left Box) - Blue Color
  ctx.font = `bold ${baseFontSize * 1.3}px Arial`
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'
  ctx.fillStyle = '#0070f3' // Brand Blue
  ctx.fillText(options.wardNo, canvas.width * 0.27, textBoxY)

  // 2. Councillor Name (Center Box) - Red/Dark Color
  const nameMaxWidth = canvas.width * 0.15
  const words = options.councillor.name.split(' ')
  let line = ''
  const nameLines: string[] = []

  // Calculate dynamic font size multiplier based on name length
  const nameLength = options.councillor.name.length
  let nameFontMultiplier = 0.9
  if (nameLength > 25) {
    nameFontMultiplier = 0.55
  } else if (nameLength > 20) {
    nameFontMultiplier = 0.65
  } else if (nameLength > 15) {
    nameFontMultiplier = 0.75
  }

  // Measure text with calculated font size
  ctx.font = `bold ${baseFontSize * nameFontMultiplier}px Arial`
  for (const word of words) {
    const test = line ? `${line} ${word}` : word
    if (ctx.measureText(test).width > nameMaxWidth) {
      if (line) nameLines.push(line)
      line = word
    } else {
      line = test
    }
  }
  if (line) nameLines.push(line)

  // Draw councillor name with dynamic font size
  ctx.font = `bold ${baseFontSize * nameFontMultiplier}px Arial`
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'
  ctx.fillStyle = '#d32f2f' // Red Color

  const lineHeight = baseFontSize * nameFontMultiplier * 1.15
  let currentNameY = textBoxY - ((nameLines.length - 1) * lineHeight) / 2
  for (const nameText of nameLines) {
    ctx.fillText(nameText, canvas.width * 0.50, currentNameY)
    currentNameY += lineHeight
  }

  // 3. Phone / Complaints (Right Box) - Dark Green Color
  const rightBoxText = options.phoneNumber || '0'
  const rightBoxX = canvas.width * 0.73

  if (rightBoxText.includes('/')) {
    const parts = rightBoxText.split('/').map((p: string) => p.trim())
    const smallFont = baseFontSize * 0.65
    const phoneLineHeight = smallFont * 1.2
    let currentPhoneY = textBoxY - ((parts.length - 1) * phoneLineHeight) / 2

    ctx.font = `bold ${smallFont}px Arial`
    ctx.textAlign = 'center'
    ctx.textBaseline = 'middle'
    ctx.fillStyle = '#1b5e20' // Dark Green

    parts.forEach((part: string) => {
      ctx.fillText(part, rightBoxX, currentPhoneY)
      currentPhoneY += phoneLineHeight
    })
  } else {
    ctx.font = `bold ${baseFontSize * 0.8}px Arial`
    ctx.textAlign = 'center'
    ctx.textBaseline = 'middle'
    ctx.fillStyle = '#1b5e20' // Dark Green
    ctx.fillText(rightBoxText, rightBoxX, textBoxY)
  }

  /* ---------- Export ---------- */

  console.log('✓ Meme rendering complete, converting to Blob...')

  return new Promise((resolve, reject) => {
    canvas.toBlob(
      (blob) => {
        if (blob) {
          console.log('✓ Meme generation successful! Blob size:', blob.size, 'bytes')
          resolve(blob)
        } else {
          console.error('✗ toBlob returned null')
          reject(new Error('Failed to convert canvas to blob'))
        }
      },
      'image/jpeg',
      0.90
    )
  })
}

/* -----------------------------------------------------
 * Helpers
 * --------------------------------------------------- */

export async function generateMemeDataUrl(
  options: MemeGeneratorOptions
): Promise<string> {
  const blob = await generateMeme(options)
  return URL.createObjectURL(blob)
}

export async function downloadMeme(
  options: MemeGeneratorOptions,
  filename = 'pothole-meme.jpg'
): Promise<void> {
  const blob = await generateMeme(options)
  const url = URL.createObjectURL(blob)

  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)

  URL.revokeObjectURL(url)
}