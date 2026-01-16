import type { Metadata } from 'next'
import Header from '../components/Header'
import Footer from '../components/Footer'
import './globals.css'
import styles from './page.module.css'

export const metadata: Metadata = {
  title: 'PotholeMemer - Report Potholes, Fix Roads, Demand Accountability',
  description:
    'Empower Indian citizens to hold elected representatives accountable. Report potholes in Chennai with GPS precision and share memes to demand action from your ward councillor.',
  keywords: [
    'pothole reporting',
    'Chennai roads',
    'civic engagement',
    'GCC wards',
    'road complaints',
    'councillor accountability',
    'India infrastructure',
    'Chennai potholes',
    'ward councillor',
    'road safety India',
  ],
  authors: [{ name: 'PotholeMemer Team' }],
  creator: 'PotholeMemer Team',
  publisher: 'PotholeMemer',
  icons: {
    icon: '/assets/logo.svg',
  },
  openGraph: {
    type: 'website',
    locale: 'en_IN',
    url: 'https://potholememer.com',
    siteName: 'PotholeMemer',
    title: 'PotholeMemer - Report Potholes, Fix Roads, Demand Accountability',
    description:
      'Empower Indian citizens to hold elected representatives accountable. Report potholes in Chennai with GPS precision and share memes to demand action from your ward councillor.',
    images: [
      {
        url: 'https://potholememer.com/assets/example.jpg',
        secureUrl: 'https://potholememer.com/assets/example.jpg',
        width: 1200,
        height: 630,
        alt: 'PotholeMemer - Councillor Accountability Card Example showing pothole location and ward councillor details',
        type: 'image/jpeg',
      },
    ],
  },
  twitter: {
    card: 'summary_large_image',
    site: '@chennaicorp',
    creator: '@chennaicorp',
    title: 'PotholeMemer - Report Potholes, Fix Roads, Demand Accountability',
    description:
      'Empower Indian citizens to hold elected representatives accountable. Report potholes in Chennai with GPS precision and share accountability memes.',
    images: {
      url: 'https://potholememer.com/assets/example.jpg',
      alt: 'PotholeMemer - Councillor Accountability Card Example',
    },
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      'max-video-preview': -1,
      'max-image-preview': 'large',
      'max-snippet': -1,
    },
  },
  viewport: {
    width: 'device-width',
    initialScale: 1,
    maximumScale: 1,
  },
  category: 'Civic Tech',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body>
        <div className={styles.pageWrapper}>
          <Header />
          <main className={styles.main}>{children}</main>
          <Footer />
        </div>
      </body>
    </html>
  )
}
