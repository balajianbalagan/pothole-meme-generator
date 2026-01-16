import Link from 'next/link'
import styles from './Header.module.css'

export default function Header() {
  return (
    <header className={styles.header}>
      <div className={styles.container}>
        <Link href="/" className={styles.logo}>
          <span className={styles.logoIcon}>🚨</span>
          <span className={styles.logoText}>PotholeMemer</span>
        </Link>

        <nav className={styles.nav}>
          <Link href="/" className={styles.navLink}>
            Home
          </Link>
          {/* DISABLED - Leaderboard temporarily disabled */}
          {/* <Link href="/leaderboard" className={styles.navLink}>
            🏆 Leaderboard
          </Link> */}
          {/* DISABLED - Gallery temporarily disabled */}
          {/* <Link href="/gallery" className={styles.navLink}>
            Gallery
          </Link> */}
          <Link href="/about" className={styles.navLink}>
            About
          </Link>
          <a href="#faq" className={styles.navLink}>
            FAQ
          </a>
        </nav>

        <div className={styles.headerActions}>
          {/* <a
            href="https://github.com/balajianbalagan/potholememer"
            target="_blank"
            rel="noopener noreferrer"
            className={styles.githubLink}
          >
            GitHub
          </a> */}
        </div>
      </div>
    </header>
  )
}
