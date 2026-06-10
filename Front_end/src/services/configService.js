export async function getUserSettings() {
    const res = await fetch("http://localhost:8000/config", {
      credentials: "include",
    });
    if (!res.ok) throw new Error("Failed to fetch settings");
    return res.json();
  }
  
  export async function updateUserSettings(payload) {
    const res = await fetch("http://localhost:8000/config", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "include",
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error("Failed to update settings");
    return res.json();
  }
  