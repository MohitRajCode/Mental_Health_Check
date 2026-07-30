import { useState } from 'react'

const initialValues = {
  Study_Hours: '', Age: '', Avg_Daily_Usage_Hours: '', Daily_Unlocks: '',
  Physical_Activity_Hours: '', Sleep_Hours_Per_Night: '', Stress_Level: 'Medium',
  Gender: 'Prefer not to say', Academic_Level: 'Undergraduate',
  Most_Used_Platform: 'Instagram', Purpose_Of_Use: 'Entertainment', Grouped_country: 'Other',
}

const numericFields = [
  ['Study_Hours', 'Study hours per day', 'e.g. 4.5'],
  ['Age', 'Age', 'e.g. 21'],
  ['Avg_Daily_Usage_Hours', 'Daily screen time (hours)', 'e.g. 5'],
  ['Daily_Unlocks', 'Phone unlocks per day', 'e.g. 45'],
  ['Physical_Activity_Hours', 'Physical activity (hours)', 'e.g. 1'],
  ['Sleep_Hours_Per_Night', 'Sleep per night (hours)', 'e.g. 7.5'],
]

const selectFields = [
  ['Stress_Level', 'Stress level', ['Low', 'Medium', 'High', 'Very High']],
  ['Gender', 'Gender', ['Female', 'Male', 'Non-binary', 'Prefer not to say']],
  ['Academic_Level', 'Academic level', ['School', 'Undergraduate', 'Postgraduate', 'Other']],
  ['Most_Used_Platform', 'Most used platform', ['Instagram', 'YouTube', 'TikTok', 'WhatsApp', 'Facebook', 'Other']],
  ['Purpose_Of_Use', 'Primary purpose of use', ['Entertainment', 'Education', 'Communication', 'Work', 'Other']],
  ['Grouped_country', 'Country / region', ['India', 'United States', 'United Kingdom', 'Canada', 'Other']],
]

const timeFieldNames = new Set([
  'Study_Hours',
  'Avg_Daily_Usage_Hours',
  'Physical_Activity_Hours',
  'Sleep_Hours_Per_Night',
])

const fieldMaximums = {
  Age: 100,
  Daily_Unlocks: 1000,
}

const fieldMinimums = {
  Age: 12,
  Sleep_Hours_Per_Night: 0.5,
}

export default function PredictionForm({ onSubmit, loading }) {
  const [values, setValues] = useState(initialValues)
  const [hoursError, setHoursError] = useState('')

  const usedHours = Object.entries(values).reduce(
    (total, [name, value]) => total + (timeFieldNames.has(name) ? Number(value || 0) : 0),
    0,
  )

  function updateValue(event) {
    const { name, value } = event.target

    if (timeFieldNames.has(name) && value !== '') {
      const enteredHours = Number(value)
      const otherHours = usedHours - Number(values[name] || 0)
      const availableHours = 24 - otherHours

      if (enteredHours > availableHours) {
        setHoursError(`Only ${Math.max(0, availableHours)} hour(s) remain in the daily 24-hour limit.`)
        return
      }
    }

    setHoursError('')
    setValues({ ...values, [name]: value })
  }

  function submit(event) {
    event.preventDefault()
    if (usedHours > 24) {
      setHoursError('Study, screen time, physical activity, and sleep cannot total more than 24 hours per day.')
      return
    }
    const payload = { ...values }
    numericFields.forEach(([name]) => { payload[name] = Number(payload[name]) })
    onSubmit(payload)
  }

  return (
    <form className="prediction-form" onSubmit={submit}>
      <div className="card-heading">
        <h2>Your details</h2>
        <p>All fields are required. Daily time activities must add up to no more than 24 hours.</p>
      </div>
      <div className="form-grid">
        {numericFields.map(([name, label, placeholder]) => (
          <label key={name} className="field">
            <span>{label}</span>
            <input
              name={name}
              type="number"
              min={fieldMinimums[name] ?? 0}
              max={timeFieldNames.has(name) ? 24 - (usedHours - Number(values[name] || 0)) : fieldMaximums[name]}
              step="any"
              placeholder={placeholder}
              value={values[name]}
              onChange={updateValue}
              aria-invalid={timeFieldNames.has(name) && Boolean(hoursError)}
              required
            />
          </label>
        ))}
        {selectFields.map(([name, label, options]) => (
          <label key={name} className="field">
            <span>{label}</span>
            <select name={name} value={values[name]} onChange={updateValue}>
              {options.map((option) => <option key={option}>{option}</option>)}
            </select>
          </label>
        ))}
      </div>
      <p className="daily-hours" aria-live="polite">Daily time used: {usedHours} / 24 hours</p>
      {hoursError && <p className="error-message" role="alert">{hoursError}</p>}
      <button className="primary-button" type="submit" disabled={loading}>
        {loading ? 'Calculating…' : 'Get prediction'}
      </button>
    </form>
    
  )
}
