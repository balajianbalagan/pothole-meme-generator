'use client'

import Link from 'next/link'
import styles from './page.module.css'

export default function Home() {
  return (
    <>
      {/* Hero Section */}
      <section className={styles.hero}>
        <div className={styles.heroContent}>
          <h1>Report Potholes. Fix Roads. Troll Your Councillors.</h1>
          <p>
            Empower Indian citizens to hold elected representatives accountable. Report potholes in Chennai
            with GPS precision and share memes to demand action from your ward councillor.
          </p>
          <div className={styles.gccNotice}>
            <span className={styles.badge}>📍 Currently Available</span>
            <p>Greater Chennai Corporation (GCC) wards only</p>
          </div>
          <div className={styles.stats}>
            <div className={styles.stat}>
              <span className={styles.statNumber}>1000+</span>
              <span className={styles.statLabel}>Potholes Reported</span>
            </div>
            <div className={styles.stat}>
              <span className={styles.statNumber}>50+</span>
              <span className={styles.statLabel}>Wards Covered</span>
            </div>
            <div className={styles.stat}>
              <span className={styles.statNumber}>100%</span>
              <span className={styles.statLabel}>Civic Engagement</span>
            </div>
          </div>

          {/* CTA Button */}
          <Link href="/report" className={styles.ctaButton}>
            🚀 Report a Pothole Now
          </Link>
        </div>
      </section>

      {/* Example Showcase */}
      <section className={styles.exampleSection}>
        <h2>See It In Action</h2>
        <p className={styles.exampleDescription}>
          Report a pothole with GPS coordinates, and we'll automatically create a shareable meme
          featuring your ward councillor to demand action!
        </p>
        <div className={styles.exampleImageContainer}>
          <img
            src="/assets/example.jpg"
            alt="Example of generated councillor accountability meme"
            className={styles.exampleImage}
          />
          <p className={styles.imageCaption}>
            Example: Automatically generated accountability card with pothole location and councillor details
          </p>
        </div>
      </section>

      {/* How It Works Section */}
      <section className={styles.howItWorks} id="about">
        <h2>How It Works</h2>
        <div className={styles.steps}>
          <div className={styles.step}>
            <div className={styles.stepNumber}>1</div>
            <h3>📸 Capture</h3>
            <p>Take a photo of the pothole using your mobile device with GPS enabled</p>
          </div>
          <div className={styles.step}>
            <div className={styles.stepNumber}>2</div>
            <h3>📍 Auto-Locate</h3>
            <p>We use official GCC boundary data to identify your exact ward and zone</p>
          </div>
          <div className={styles.step}>
            <div className={styles.stepNumber}>3</div>
            <h3>🎨 Generate</h3>
            <p>AI creates a shareable accountability card featuring your ward councillor</p>
          </div>
          <div className={styles.step}>
            <div className={styles.stepNumber}>4</div>
            <h3>📤 Share & Tag</h3>
            <p>Share on social media and tag @chennaicorp to demand civic action</p>
          </div>
        </div>
      </section>

      {/* Official Channels Section */}
      <section className={styles.officialChannelsSection}>
        <h2>📢 File Official Complaints</h2>
        <p className={styles.officialIntro}>
          While our memes create awareness and social pressure, formal complaints through official
          TN Government channels are essential for actual road repairs. Use both for maximum impact!
        </p>
        <div className={styles.officialCards}>
          <a
            href="https://frs.tnhw.pmis.cloud/#/register"
            target="_blank"
            rel="noopener noreferrer"
            className={styles.officialCard}
          >
            <span className={styles.cardIcon}>🏛️</span>
            <h3>TN Highway Portal</h3>
            <p>Official Government Complaint Registration System</p>
            <span className={styles.cardLink}>Register Complaint →</span>
          </a>
          <a
            href="https://play.google.com/store/apps/details?id=com.nammasaalai&hl=en_IN"
            target="_blank"
            rel="noopener noreferrer"
            className={styles.officialCard}
          >
            <span className={styles.cardIcon}>📱</span>
            <h3>Namma Salai App</h3>
            <p>Download Official Road Complaint Mobile Application</p>
            <span className={styles.cardLink}>Download App →</span>
          </a>
        </div>
        <div className={styles.officialTip}>
          <strong>💡 Maximum Impact Strategy:</strong> Share meme on social media for awareness + File
          official complaint for formal action = Roads get fixed faster!
        </div>
      </section>

      {/* Responsible Use Section */}
      <section className={styles.responsibleUse}>
        <h2>🇮🇳 Use Responsibly - A Tool for Civic Engagement</h2>
        <div className={styles.responsibleContent}>
          <div className={styles.responsibleText}>
            <h3>Why This Matters in India</h3>
            <p>
              This platform empowers Indian citizens to exercise their democratic right to demand
              accountability from elected representatives. However, great power comes with great responsibility.
            </p>

            <h4>Guidelines for Responsible Use:</h4>
            <ul className={styles.guidelinesList}>
              <li>
                <strong>🎯 Report Real Issues:</strong> Only submit genuine pothole complaints with
                accurate GPS locations. False reports undermine civic trust.
              </li>
              <li>
                <strong>🤝 Be Respectful:</strong> While humor is powerful, avoid abusive language or
                personal attacks. Focus on the issue, not the individual.
              </li>
              <li>
                <strong>📱 Share Constructively:</strong> Use social media to raise awareness and demand
                action, not to harass or defame councillors.
              </li>
              <li>
                <strong>⚖️ Know Your Rights:</strong> You have the right to demand better infrastructure,
                but councillors also deserve fair treatment and reasonable time to address issues.
              </li>
              <li>
                <strong>🚫 No Spam:</strong> Don't abuse the system with multiple reports for the same
                location. Quality over quantity helps everyone.
              </li>
            </ul>

            <div className={styles.reminder}>
              <p>
                <strong>Remember:</strong> This tool is designed to strengthen democracy by enabling
                citizen participation in governance. The goal is to fix roads and improve Chennai, not to
                bully individuals. Use it wisely to make our city better for everyone.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* FAQ Section */}
      <section className={styles.faq} id="faq">
        <h2>Frequently Asked Questions</h2>
        <div className={styles.faqItems}>
          <div className={styles.faqItem}>
            <h4>Is my location data safe?</h4>
            <p>We only use your GPS coordinates for reverse geocoding. No location data is stored.</p>
          </div>
          <div className={styles.faqItem}>
            <h4>Can I remain anonymous?</h4>
            <p>Yes! We only collect location and image data, no personal information is required.</p>
          </div>
          <div className={styles.faqItem}>
            <h4>What if no councillor is found?</h4>
            <p>You'll still get the complaint registered with your ward details for manual follow-up.</p>
          </div>
          <div className={styles.faqItem}>
            <h4>Can I download the meme?</h4>
            <p>Absolutely! Download, share, and embarrass your councillors on social media.</p>
          </div>
        </div>
      </section>
    </>
  )
}
