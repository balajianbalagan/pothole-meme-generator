import { create } from 'zustand'

interface PotholeState {
  image: File | null
  lat: number | null
  lng: number | null
  imageUrl: string | null
  setImage: (image: File | null) => void
  setLocation: (lat: number, lng: number) => void
  setImageUrl: (url: string | null) => void
}

export const usePotholeStore = create<PotholeState>((set) => ({
  image: null,
  lat: null,
  lng: null,
  imageUrl: null,
  setImage: (image) => set({ image }),
  setLocation: (lat, lng) => set({ lat, lng }),
  setImageUrl: (imageUrl) => set({ imageUrl }),
}))
