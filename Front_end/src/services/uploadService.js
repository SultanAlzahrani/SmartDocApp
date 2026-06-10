const BASE = 'http://localhost:8000'

export const uploadFiles = async (formData) => {
  const res = await fetch(`${BASE}/upload`, {
    method: 'POST',
    body: formData,
    credentials: 'include', // 👈 necessary if backend validates session
  });
  return res.json();
};

export const scanGmailAttachments = async (from, to) => {
  const res = await fetch(`${BASE}/gmail/scan?from_date=${from}&to_date=${to}`, {
    method: 'GET',
    credentials: 'include', // ✅ fixes 401 issue
  });
  if (!res.ok) {
    throw new Error("Unauthorized or failed to scan Gmail");
  }
  return res.json();
};

export const classifyAll = async () => {
  const res = await fetch(`${BASE}/classify`, {
    method: 'POST',
    credentials: 'include',
  });
  return res.json();
};

export const storeFiles = async (destination) => {
  const res = await fetch(`${BASE}/store?destination=${destination}`, {
    method: 'POST',
    credentials: 'include',
  });
  return res.json();
};
