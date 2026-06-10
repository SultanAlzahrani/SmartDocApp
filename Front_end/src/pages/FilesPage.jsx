import React, { useEffect, useState } from "react";
import "../styles/files.css";

const FilesPage = () => {
  const [files, setFiles] = useState([]);
  const [folders, setFolders] = useState([]);
  const [selectedFolder, setSelectedFolder] = useState("all");
  const [allLabels, setAllLabels] = useState([]);
  const [search, setSearch] = useState("");
  const [label, setLabel] = useState("");
  const [storage, setStorage] = useState("");

  const [filterFromDate, setFilterFromDate] = useState("");
  const [filterToDate, setFilterToDate] = useState("");
  const [deleteFromDate, setDeleteFromDate] = useState("");
  const [deleteToDate, setDeleteToDate] = useState("");

  const [loading, setLoading] = useState(false);
  const [popupMessage, setPopupMessage] = useState("");
  const [showPopup, setShowPopup] = useState(false);
  const [confirmData, setConfirmData] = useState(null);
  const [showRangePopup, setShowRangePopup] = useState(false);

  useEffect(() => {
    fetchFolders();
  }, []);

  useEffect(() => {
    fetchFiles();
  }, [selectedFolder]);

  const fetchFolders = async () => {
    try {
      const res = await fetch("http://localhost:8000/files/folders");
      const data = await res.json();
      setFolders(["all", ...data]);
    } catch (err) {
      console.error("Error fetching folders:", err);
    }
  };

  const fetchFiles = async () => {
    try {
      setLoading(true);
      let url = "http://localhost:8000/files/folder-files";
      const params = new URLSearchParams();
      if (selectedFolder !== "all") params.append("folder", selectedFolder);
      url += "?" + params.toString();

      const res = await fetch(url);
      const data = await res.json();
      setFiles(data);

      const uniqueLabels = [...new Set(data.map((f) => f.label))].sort();
      setAllLabels(uniqueLabels);
    } catch (err) {
      console.error("Error fetching files:", err);
    } finally {
      setLoading(false);
    }
  };

  const showSuccess = (msg) => {
    setPopupMessage(msg);
    setShowPopup(true);
    setTimeout(() => setShowPopup(false), 3000);
  };

  const showError = (msg) => {
    setPopupMessage(`❌ ${msg}`);
    setShowPopup(true);
    setTimeout(() => setShowPopup(false), 4000);
  };

  const confirmDelete = (filePath) => {
    setConfirmData({
      mode: "delete-single",
      payload: { mode: "single", path: filePath },
      onConfirm: async () => {
        await deleteFiles({ mode: "single", path: filePath });
        showSuccess("File deleted.");
      },
    });
  };

  const deleteRange = (mode, days = null) => {
    const payload = { mode };
    if (mode === "older_than") payload.days = days;
    if (mode === "range") {
      if (!deleteFromDate || !deleteToDate) {
        showError("Please select both From and To dates.");
        return;
      }
      payload.from_date = deleteFromDate;
      payload.to_date = deleteToDate;
    }

    setConfirmData({
      mode: "bulk-delete",
      payload,
      onConfirm: async () => {
        const success = await deleteFiles(payload);
        if (success) showSuccess("Deletion successful");
      },
    });
  };

  const deleteFiles = async (payload) => {
    try {
      const res = await fetch("http://localhost:8000/files/delete", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      if (!res.ok) throw new Error("Server error");

      fetchFiles();
      return true;
    } catch (err) {
      showError("Failed to delete files.");
      return false;
    }
  };

  const handleSearchFilter = (file) => {
    const matchSearch = file.filename
      .toLowerCase()
      .includes(search.toLowerCase());
    const matchLabel = label ? file.label === label : true;
    const matchStorage = storage ? file.storage === storage : true;

    let matchDate = true;
    const fileDate = new Date(file.added_at);
    if (filterFromDate) matchDate = fileDate >= new Date(filterFromDate);
    if (filterToDate) {
      const endDate = new Date(filterToDate);
      endDate.setDate(endDate.getDate() + 1);
      matchDate = matchDate && fileDate < endDate;
    }

    return matchSearch && matchLabel && matchStorage && matchDate;
  };

  const renderFileRow = (file, index) => (
    <tr key={index}>
      <td>{file.filename}</td>
      <td>{file.label}</td>
      <td>{file.source}</td>
      <td>{file.storage}</td>
      <td>{file.added_at}</td>
      <td className="files-btns">
        <a
          href={`http://localhost:8000/files/download/${file.path}?view=true`}
          target="_blank"
          rel="noreferrer"
        >
          👁 View
        </a>{" "}
        |{" "}
        <a href={`http://localhost:8000/files/download/${file.path}`} download>
          Download
        </a>{" "}
        |{" "}
        <button className="delete-btn" onClick={() => confirmDelete(file.path)}>
          🗑 Del.
        </button>
      </td>
    </tr>
  );

  const handleConfirmYes = async () => {
    if (confirmData?.onConfirm) {
      await confirmData.onConfirm();
    }
    setConfirmData(null);
  };

  const handleConfirmCancel = () => {
    setConfirmData(null);
  };

  const filteredFiles = files.filter(handleSearchFilter);

  return (
    <div className="files-page">
      {loading && <div className="loading-bar"></div>}
      <h2>📁 Stored Files</h2>

      <div className="folder-list">
        {folders.map((f, i) => (
          <button
            key={i}
            className={selectedFolder === f ? "active" : ""}
            onClick={() => setSelectedFolder(f)}
          >
            📂 {f}
          </button>
        ))}
      </div>

      <div className="actions-bar">
        <button onClick={fetchFiles}>🔄 Refresh</button>
      </div>

      <div className="filters">
        <input
          type="text"
          placeholder="🔍 Search by filename"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />

        <select value={label} onChange={(e) => setLabel(e.target.value)}>
          <option value="">All Labels</option>
          {allLabels.map((l, i) => (
            <option key={i} value={l}>
              📁 {l}
            </option>
          ))}
        </select>

        <select value={storage} onChange={(e) => setStorage(e.target.value)}>
          <option value="">All Storage</option>
          <option value="local">Local</option>
        </select>

        {/* 🔍 Table filter by date range */}
        <div className="date-filter-range-container">
          <label className="filter-date-label">
            From:
            <input
              type="date"
              value={filterFromDate}
              onChange={(e) => setFilterFromDate(e.target.value)}
            />
          </label>
          <label className="filter-date-label">
            To:
            <input
              type="date"
              value={filterToDate}
              onChange={(e) => setFilterToDate(e.target.value)}
            />
          </label>
        </div>

        <button
          className="reset-btn"
          onClick={() => {
            setFilterFromDate("");
            setFilterToDate("");
            setSearch("");
            setLabel("");
            setStorage("");
          }}
        >
          Reset Filters
        </button>
      </div>

      <div className="scrollable-table">
        <table>
          <thead>
            <tr>
              <th>Filename</th>
              <th>Label</th>
              <th>Source</th>
              <th>Storage</th>
              <th>Date Added</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {filteredFiles.length === 0 ? (
              <tr>
                <td colSpan="6">No files found.</td>
              </tr>
            ) : (
              filteredFiles.map(renderFileRow)
            )}
          </tbody>
        </table>
      </div>

      <div className="bulk-delete-container">
        <div className="bulk-delete-dropdown">
          <button className="dropdown-toggle">🗑 Bulk Delete Options ▼</button>
          <div className="dropdown-menu">
            <button onClick={() => deleteRange("all")}>
              🧨 Delete All Files
            </button>
            <button onClick={() => deleteRange("older_than", 7)}>
              🗑 Older than 1 Week
            </button>
            <button onClick={() => deleteRange("older_than", 30)}>
              🗑 Older than 1 Month
            </button>
            <button onClick={() => deleteRange("older_than", 365)}>
              🗑 Older than 1 Year
            </button>
            <button onClick={() => setShowRangePopup(true)}>
              🗓 Delete by Date Range
            </button>
          </div>
        </div>
      </div>

      {showPopup && (
        <div className="popup-modal">
          <div className="popup-content">{popupMessage}</div>
        </div>
      )}

      {confirmData && (
        <div className="confirm-modal">
          <div className="confirm-box">
            <p>Are you sure you want to proceed with this delete?</p>
            <div className="confirm-actions">
              <button onClick={handleConfirmYes}>✅ Yes</button>
              <button onClick={handleConfirmCancel}>❌ Cancel</button>
            </div>
          </div>
        </div>
      )}

      {showRangePopup && (
        <div className="confirm-modal">
          <div className="confirm-box-delete-range">
            <p>Select a custom date range for deletion:</p>
            <div className="range-divider">
              <label>
                From:
                <input
                  type="date"
                  value={deleteFromDate}
                  onChange={(e) => setDeleteFromDate(e.target.value)}
                />
              </label>
              <label>
                To:
                <input
                  type="date"
                  value={deleteToDate}
                  onChange={(e) => setDeleteToDate(e.target.value)}
                />
              </label>
            </div>

            <div className="confirm-actions">
              <button
                onClick={() => {
                  setShowRangePopup(false);
                  deleteRange("range");
                }}
              >
                ✅ OK
              </button>
              <button onClick={() => setShowRangePopup(false)}>
                ❌ Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default FilesPage;
