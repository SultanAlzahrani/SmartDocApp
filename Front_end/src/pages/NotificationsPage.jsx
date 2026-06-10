export async function fetchNotifications() {
  const res = await fetch("http://localhost:8000/notifications", {
    credentials: "include",
  });
  return res.json();
}
