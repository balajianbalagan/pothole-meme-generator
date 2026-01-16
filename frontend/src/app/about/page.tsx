'use client'

import styles from '../page.module.css'
import { FaLinkedin } from 'react-icons/fa6'

export default function About() {
  const teamMembers = [
    { name: 'Balaji', linkedIn: 'https://www.linkedin.com/in/balaji-anbalagan-477020179/' },
    { name: 'Kannan', linkedIn: 'https://www.linkedin.com/in/kannan-appadurai/' },
    { name: 'Praveen', linkedIn: 'https://www.linkedin.com/in/praveen-kumar-44a7811a9/' },
    { name: 'Akshaya Ganesh', linkedIn: 'https://www.linkedin.com/in/g-akshaya-sri' },
    { name: 'Rakshithasri K ', linkedIn: 'https://www.linkedin.com/m/in/rakshithasri-k' },
  ]

  return (
    <div className={styles.aboutContainer}>
      <h2>About PotholeMemer</h2>
      <p className={styles.aboutDescription}>
        PotholeMemer is a community-driven project built to empower citizens to report potholes
        and get them fixed. We believe that by making the process fun and engaging, we can
        encourage more people to participate in making our cities better. Our unique approach of
        generating troll memes of ward councillors adds a touch of humor to a serious problem,
        making it more likely to get noticed and addressed.
        <br />
        <br />
      
      </p>
      <div className={styles.imagePreview}>
        <img src="/assets/team_member.jpeg" alt="Team" />
      </div>
      <h3>Our Team</h3>
      <ul className={styles.teamList}>
        {teamMembers.map((member, index) => (
          <li key={`${member.name}-${index}`}>
            <strong>{member.name}</strong>
            {member.linkedIn && (
              <a
                href={member.linkedIn}
                target="_blank"
                rel="noopener noreferrer"
                className={styles.linkedinLink}
                title={`Connect with ${member.name} on LinkedIn`}
              >
                <FaLinkedin />
              </a>
            )}
          </li>
        ))}
      </ul>
    </div>
  )
}
