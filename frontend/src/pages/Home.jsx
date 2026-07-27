import { useState } from 'react'
import Navbar from '../components/Navbar'
import PredictionForm from '../components/PredictionForm'
import PredictionResult from '../components/PredictionResult'

export default function Home() {
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function handlePredict(formData) {
    setLoading(true)
    setError('')
    setResult(null)

    try {
      const response = await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/predict`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData),
      })
      const data = await response.json()
      if (!response.ok || data.error) throw new Error(data.error || 'Prediction request failed.')
      setResult(data.prediction)
    } catch (requestError) {
      setError(requestError.message || 'Unable to reach the prediction service.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app-shell">
      <Navbar />
      <main className="page-content">
        <section className="intro">
          <p className="eyebrow">Mental health assessment</p>
          <h1>Understand your digital wellbeing</h1>
          <p>Enter a few details about your routine to receive a predicted mental-health score.</p>
        </section>

        <section className="workspace" aria-label="Mental health prediction">
          <PredictionForm onSubmit={handlePredict} loading={loading} />
          <PredictionResult result={result} error={error} loading={loading} />
        </section>
      </main>
    </div>
  )
}
