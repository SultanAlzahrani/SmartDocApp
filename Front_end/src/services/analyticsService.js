const BASE_URL = 'http://localhost:8000/analytics'

export const getClassStats = async () => {
  const res = await fetch(`${BASE_URL}/class-distribution`)
  return res.json()
}

export const getSourceStats = async () => {
  const res = await fetch(`${BASE_URL}/source-distribution`)
  return res.json()
}

export const getConfidenceStats = async () => {
  const res = await fetch(`${BASE_URL}/confidence-stats`)
  return res.json()
}

export const getTimelineStats = async () => {
  const res = await fetch(`${BASE_URL}/timeline`)
  return res.json()
}
