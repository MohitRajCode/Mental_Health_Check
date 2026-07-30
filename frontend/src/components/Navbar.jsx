export default function Navbar() {
  return (
    <header className="navbar">
      <a className="brand" href="#top">
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="28" height="28" style={{ verticalAlign: 'middle', marginRight: '8px', borderRadius: '6px' }}>
          <defs>
            <linearGradient id="brand-brain-grad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#6366f1" />
              <stop offset="50%" stopColor="#8b5cf6" />
              <stop offset="100%" stopColor="#d946ef" />
            </linearGradient>
          </defs>
          <rect width="100" height="100" rx="22" fill="url(#brand-brain-grad)" />
          <path d="M50 20 C42 20 35 24 32 30 C27 28 20 30 17 37 C13 41 12 48 15 54 C12 60 13 67 18 72 C23 77 30 79 37 77 C43 82 50 82 50 82 M50 20 C58 20 65 24 68 30 C73 28 80 30 83 37 C87 41 88 48 85 54 C88 60 87 67 82 72 C77 77 70 79 63 77 C57 82 50 82 50 82 M50 20 V82" fill="none" stroke="#ffffff" strokeWidth="5.5" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M28 44 C34 44 38 38 38 38 M72 44 C66 44 62 38 62 38 M26 62 C33 62 38 56 38 56 M74 62 C67 62 62 56 62 56" fill="none" stroke="#ffffff" strokeWidth="4.5" strokeLinecap="round" strokeLinejoin="round" opacity="0.9"/>
        </svg>
        <span>Mansik Santulan</span>
      </a>
      <span className="nav-label">Mental Health Predictor</span>
    </header>
  )
}
