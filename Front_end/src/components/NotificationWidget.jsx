import { useEffect, useState } from "react";
import "../styles/notifications.css";

const NotificationWidget = () => {
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchNotifications = async () => {
    try {
      const res = await fetch("http://localhost:8000/notifications", {
        credentials: "include",
      });
      const data = await res.json();
      setNotifications(data.slice(0, 10)); // show last 10 only
    } catch (err) {
      console.error("Failed to fetch notifications", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchNotifications();
    const interval = setInterval(fetchNotifications, 20000); // auto-refresh every 20s
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="notification-widget">
      <h3>Recent Activity</h3>
      {loading ? (
        <p>Loading...</p>
      ) : notifications.length === 0 ? (
        <p>No notifications</p>
      ) : (
        <ul>
          {notifications.map((notif, idx) => (
            <li key={idx}>
              <div className="notif-msg">{notif.message}</div>
              <div className="notif-time">
                {new Date(notif.timestamp).toLocaleString()}
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
};

export default NotificationWidget;
