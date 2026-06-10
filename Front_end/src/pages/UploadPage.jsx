import { useState } from "react";
import {
  uploadFiles,
  scanGmailAttachments,
  classifyAll,
  storeFiles,
} from "../services/uploadService";
import "../styles/upload.css";

const UploadPage = () => {
  const [tab, setTab] = useState("drag");
  const [uploadedFiles, setUploadedFiles] = useState([]);
  const [classified, setClassified] = useState([]);
  const [fromDate, setFromDate] = useState("");
  const [toDate, setToDate] = useState("");
  const [storage, setStorage] = useState("local");
  const [loading, setLoading] = useState(false);
  const [showSuccessModal, setShowSuccessModal] = useState(false);
  const [showNoAttachmentsModal, setShowNoAttachmentsModal] = useState(false);

  const handleFileDrop = (e) => {
    e.preventDefault();
    handleFiles(e.dataTransfer.files);
  };

  const handleFileSelect = (e) => {
    handleFiles(e.target.files);
  };

  const handleFiles = (files) => {
    setLoading(true);
    const formData = new FormData();
    Array.from(files).forEach((file) => formData.append("files", file));
    uploadFiles(formData)
      .then((res) => {
        const files = Array.isArray(res?.files) ? res.files : [];
        setUploadedFiles(files);
        setClassified([]);
      })
      .finally(() => setLoading(false));
  };

  const handleScan = () => {
    if (!fromDate || !toDate) {
      setShowNoAttachmentsModal(true);
      return;
    }

    setLoading(true);
    scanGmailAttachments(fromDate, toDate)
      .then((res) => {
        const files = Array.isArray(res?.files) ? res.files : [];
        if (files.length > 0) {
          setUploadedFiles(files);
        } else {
          setUploadedFiles([]);
          setShowNoAttachmentsModal(true);
        }
        setClassified([]);
      })
      .catch(() => setShowNoAttachmentsModal(true))
      .finally(() => setLoading(false));
  };

  const handleClassify = () => {
    setLoading(true);
    classifyAll()
      .then((res) => {
        const results = Array.isArray(res?.results) ? res.results : [];
        setClassified(results);
      })
      .finally(() => setLoading(false));
  };

  const handleStore = () => {
    setLoading(true);
    storeFiles(storage)
      .then(() => {
        setShowSuccessModal(true);
      })
      .finally(() => setLoading(false));
  };

  const handleModalClose = () => {
    setShowSuccessModal(false);
    setUploadedFiles([]);
    setClassified([]);
  };

  return (
    <div className="upload-container">
      {loading && (
        <div className="loading-overlay">
          <div className="spinner"></div>
          <p>Loading...</p>
        </div>
      )}

      {showSuccessModal && (
        <div className="modal-overlay">
          <div className="modal-content">
            <h3>✅ Files saved successfully!</h3>
            <button className="primary-btn" onClick={handleModalClose}>
              OK
            </button>
          </div>
        </div>
      )}

      {showNoAttachmentsModal && (
        <div className="modal-overlay">
          <div className="modal-content">
            <h3>No new Gmail attachments found.</h3>
            <button
              className="primary-btn"
              onClick={() => setShowNoAttachmentsModal(false)}
            >
              Close
            </button>
          </div>
        </div>
      )}

      <h2>📤 Upload & Classify Documents</h2>

      <div className="tab-selector flat">
        <button
          className={tab === "drag" ? "active" : ""}
          onClick={() => setTab("drag")}
        >
          Drag & Drop / File Picker
        </button>
        <button
          className={tab === "gmail" ? "active" : ""}
          onClick={() => setTab("gmail")}
        >
          Gmail Attachment Scan
        </button>
      </div>

      {tab === "drag" && (
        <div className="upload-tab">
          <div
            className="dropzone big"
            onDrop={handleFileDrop}
            onDragOver={(e) => e.preventDefault()}
          >
            Drag & Drop files here or{" "}
            <label className="file-picker">
              click to select
              <input type="file" multiple onChange={handleFileSelect} />
            </label>
          </div>
        </div>
      )}

      {tab === "gmail" && (
        <div className="gmail-section">
          <h3>📩 Scan Gmail for PDF Attachments</h3>
          <p className="instruction-text">
            Enter the date range below and click <b>Scan Gmail</b>.
            <br />
            We'll fetch all PDF attachments from your inbox.
          </p>
          <div className="gmail-form">
            <label>
              From:{" "}
              <input
                type="date"
                value={fromDate}
                onChange={(e) => setFromDate(e.target.value)}
              />
            </label>
            <label>
              To:{" "}
              <input
                type="date"
                value={toDate}
                onChange={(e) => setToDate(e.target.value)}
                max={new Date().toISOString().split("T")[0]}
              />
            </label>
            <button className="primary-btn" onClick={handleScan}>
              🔍 Scan Gmail
            </button>
          </div>
        </div>
      )}

      {Array.isArray(uploadedFiles) && uploadedFiles.length > 0 && (
        <div className="preview-section">
          <h3>📂 Uploaded Files ({uploadedFiles.length})</h3>
          <div className="scrollable-table small">
            <table>
              <thead>
                <tr>
                  <th>#</th>
                  <th>Filename</th>
                </tr>
              </thead>
              <tbody>
                {uploadedFiles.map((f, i) => (
                  <tr key={i}>
                    <td>{i + 1}</td>
                    <td>{f}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="actions">
            <button className="primary-btn" onClick={handleClassify}>
              🔍 Classify Uploaded Files
            </button>
          </div>
        </div>
      )}

      {Array.isArray(classified) && classified.length > 0 && (
        <div className="results">
          <h3>🧠 Classification Results</h3>
          <div className="scrollable-table">
            <table>
              <thead>
                <tr>
                  <th>#</th>
                  <th>Filename</th>
                  <th>Class</th>
                  <th>Confidence</th>
                </tr>
              </thead>
              <tbody>
                {classified.map((f, i) => (
                  <tr key={i}>
                    <td>{i + 1}</td>
                    <td>{f.filename}</td>
                    <td>{f.class}</td>
                    <td>{(f.confidence * 100).toFixed(2)}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="actions save-block">
            <div className="storage-select-group">
              <label>📍 Save to:</label>
              <select
                className="storage-select"
                value={storage}
                onChange={(e) => setStorage(e.target.value)}
              >
                <option value="local">💾 Local Storage</option>
                <option value="drive">☁️ Google Drive</option>
              </select>
            </div>
            <button className="success-btn" onClick={handleStore}>
              ✅ Save Classified Files
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default UploadPage;
