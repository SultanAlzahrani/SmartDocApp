import { useEffect, useState } from "react";
import { getUserSettings, updateUserSettings } from "../services/configService";
import "../styles/config.css";

const ConfigPage = () => {
  const [autoScan, setAutoScan] = useState(false);
  const [storageLocation, setStorageLocation] = useState("local");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");

  useEffect(() => {
    const loadSettings = async () => {
      try {
        const res = await getUserSettings();
        setAutoScan(res.auto_scan_enabled);
        setStorageLocation(res.storage_location);
      } catch (err) {
        console.error("Failed to load settings", err);
      } finally {
        setLoading(false);
      }
    };
    loadSettings();
  }, []);

  const handleSave = async () => {
    setSaving(true);
    setMessage("");
    try {
      await updateUserSettings({
        auto_scan_enabled: autoScan,
        storage_location: storageLocation,
      });
      setMessage("Settings saved successfully");
    } catch (err) {
      console.error(err);
      setMessage("Failed to save settings");
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <p>Loading settings...</p>;

  return (
    <div className="config-container">
      <h2>Scan Configuration</h2>

      <div className="config-section">
        <label>
          <input
            type="checkbox"
            checked={autoScan}
            onChange={(e) => setAutoScan(e.target.checked)}
          />
          Enable Auto Scan (every 20 minutes)
        </label>
      </div>

      <div className="config-section">
        <label>Storage Location:</label>
        <select
          value={storageLocation}
          onChange={(e) => setStorageLocation(e.target.value)}
        >
          <option value="local">Local</option>
          <option value="drive">Google Drive</option>
        </select>
      </div>

      <div className="config-section">
        <button onClick={handleSave} disabled={saving}>
          {saving ? "Saving..." : "Save Settings"}
        </button>
      </div>

      {message && <p className="status-message">{message}</p>}
    </div>
  );
};

export default ConfigPage;
