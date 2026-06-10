const BASE = 'http://localhost:8000'

export const listFiles = async (filters = {}) => {
  const query = new URLSearchParams(filters).toString()
  const res = await fetch(`${BASE}/files?${query}`)
  return res.json()
}

export const moveFile = async (filename, newLabel) => {
  const res = await fetch(`${BASE}/move`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ filename, new_label: newLabel })
  })
  return res.json()
}

export const downloadFile = async (filename) => {
  const res = await fetch(`${BASE}/export/download/${filename}`)
  return res.blob()
}
