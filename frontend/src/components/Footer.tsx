import Link from 'next/link'
import styles from './Footer.module.css'

export default function Footer() {
  const currentYear = new Date().getFullYear()

  return (
    <footer className={styles.footer}>
      <div className={styles.container}>
        <div className={styles.section}>
          <h4>PotholeMemer</h4>
          <p>Report potholes and connect with your ward councillors for faster road repairs.</p>
        </div>

        <div className={styles.section}>
          <h4>Quick Links</h4>
          <ul>
            <li>
              <Link href="/">Home</Link>
            </li>
            <li>
              <Link href="/about">About Us</Link>
            </li>
            <li>
              <a href="#faq">FAQ</a>
            </li>
            <li>
              <a href="#contact">Contact</a>
            </li>
          </ul>
        </div>

        <div className={styles.section}>
          <h4>Follow Us</h4>
          <div className={styles.socialLinks}>
            <a href="https://twitter.com" target="_blank" rel="noopener noreferrer" title="Twitter">
              𝕏
            </a>
            <a href="https://facebook.com" target="_blank" rel="noopener noreferrer" title="Facebook">
              f
            </a>
            {/* <a href="https://github.com/balajianbalagan/potholememer" target="_blank" rel="noopener noreferrer" title="GitHub">
              ⚙
            </a> */}
          </div>
        </div>
      </div>

      <div className={styles.bottom}>
        <p>&copy; {currentYear} PotholeMemer. All rights reserved.</p>
        <p>Built with ❤️ for better roads</p>
      </div>
    </footer>
  )
}
