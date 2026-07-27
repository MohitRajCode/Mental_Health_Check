export default function PredictionResult({ result, error, loading }) {
  let content = <p>Complete the form and submit it to see your score here.</p>
  if (loading) content = <p>Calculating your prediction…</p>
  if (error) content = <p className="error-message">{error}</p>
  if (result !== null) content = <>
    <strong className="score">{Number(result).toFixed(2)}</strong>
    <p>Your predicted mental-health score.</p>
    <div className="recommendation">
      <h3>Recommendation</h3>
      <p>Use this estimate as a wellbeing check-in. Keep a regular sleep routine, take screen breaks, make time for movement and connection, and speak with a qualified mental-health professional if you have ongoing concerns.</p>
    </div>
  </>

  return (
    <aside className="result-panel">
      <p className="eyebrow">Prediction result</p>
      <h2>Your score</h2>
      <div className="result-content">{content}</div>
      <p className="disclaimer">This tool provides a model estimate and is not medical advice.</p>
    </aside>
  )
}
