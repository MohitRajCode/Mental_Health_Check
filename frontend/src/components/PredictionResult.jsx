export default function PredictionResult({ result, error, loading }) {
  let content = <p>Complete the form and submit it to see your score here.</p>

  if (loading) content = <p>Calculating your prediction…</p>
  if (error) content = <p className="error-message">{error}</p>

  if (result !== null && result !== undefined) {
    const numericScore = typeof result === 'object' ? result.prediction : Number(result)
    const riskText = typeof result === 'object' && result.risk_level
      ? result.risk_level
      : (numericScore >= 6.5 ? 'High Stress / Mental Risk' : numericScore >= 4.0 ? 'Moderate Stress / Risk' : 'Low Stress / Healthy Balance')

    const isHighRisk = numericScore >= 6.5
    const isModerateRisk = numericScore >= 4.0 && numericScore < 6.5

    const statusBg = isHighRisk ? '#fef2f2' : isModerateRisk ? '#fffbeb' : '#f0fdf4'
    const statusColor = isHighRisk ? '#991b1b' : isModerateRisk ? '#92400e' : '#166534'
    const borderColor = isHighRisk ? '#fca5a5' : isModerateRisk ? '#fde68a' : '#86efac'

    content = (
      <>
        <div style={{ display: 'flex', alignItems: 'baseline', gap: '6px' }}>
          <strong className="score">{numericScore.toFixed(2)}</strong>
          <span style={{ color: '#64748b', fontSize: '1.2rem', fontWeight: 600 }}>/ 10</span>
        </div>
        
        <div style={{
          display: 'inline-block',
          padding: '6px 12px',
          borderRadius: '20px',
          backgroundColor: statusBg,
          color: statusColor,
          border: `1px solid ${borderColor}`,
          fontWeight: 700,
          fontSize: '0.85rem',
          margin: '8px 0 16px',
        }}>
          {isHighRisk ? '🚨' : isModerateRisk ? '⚠️' : '✅'} {riskText}
        </div>

        <p style={{ color: '#475569', fontSize: '0.9rem', lineHeight: '1.5' }}>
          {isHighRisk
            ? 'The model detects high stress indicators in your routine (e.g. insufficient sleep, excessive screen time, or high workload).'
            : isModerateRisk
            ? 'Your routine shows a moderate level of daily stress. Small lifestyle tweaks can help improve your overall balance.'
            : 'Your routine indicates a healthy balance between sleep, activity, and digital usage.'}
        </p>

        <div className="recommendation">
          <h3>Recommendation</h3>
          <p>
            {isHighRisk
              ? 'Prioritize getting at least 7–8 hours of quality sleep, take frequent screen breaks, incorporate physical movement, and consider speaking with a professional if stress persists.'
              : isModerateRisk
              ? 'Maintain a consistent sleep schedule, set boundaries for daily screen time, and engage in daily physical exercise.'
              : 'Keep up your healthy routine! Maintain your regular sleep patterns and active lifestyle.'}
          </p>
        </div>
      </>
    )
  }

  return (
    <aside className="result-panel">
      <p className="eyebrow">Prediction result</p>
      <h2>Stress & Wellbeing Score</h2>
      <div className="result-content">{content}</div>
      <p className="disclaimer">This tool provides a machine learning estimate and is not medical advice.</p>
    </aside>
  )
}
