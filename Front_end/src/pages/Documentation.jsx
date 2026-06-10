// src/pages/Documentation.jsx
import React from "react";
import "../styles/documentation.css";

const Documentation = () => {
  return (
    <div className="documentation-container">
      <header className="doc-header">
        <h1>SmartDocApp Documentation</h1>
        <p>Your complete reference to how SmartDocApp works under the hood.</p>
      </header>

      <section className="doc-section">
        <h2>Model Overview</h2>
        <p>
          SmartDocApp uses a fine-tuned <strong>ResNet50</strong> model trained
          on the <strong>RVL-CDIP dataset</strong>. Input images are
          grayscale-converted and resized to 224×224. The model predicts 16
          document classes, achieving over <strong>91% accuracy</strong>.
        </p>
      </section>

      <section className="doc-section">
        <h2>Inference Pipeline</h2>
        <ol>
          <li>Accepts .pdf, .tif, .jpg, .png file types</li>
          <li>
            PDFs are processed using <code>pdf2image</code> (first page only)
          </li>
          <li>All files are converted to grayscale → RGB for consistency</li>
          <li>Images resized to 224×224 and normalized with ImageNet stats</li>
          <li>Prediction runs on GPU (if available), otherwise CPU</li>
        </ol>
      </section>

      <section className="doc-section">
        <h2>Sample Output</h2>
        <p>Classification returns the top prediction and confidence:</p>
        <pre className="doc-code">
          {`{
  "class": "Advertisement",
  "confidence": 0.9123
}`}
        </pre>
      </section>

      <section className="doc-section">
        <h2>Backend Stack</h2>
        <ul>
          <li>
            <strong>FastAPI</strong> for serving the API
          </li>
          <li>
            <strong>PyTorch</strong> for inference
          </li>
          <li>
            <strong>pdf2image</strong> + <strong>Pillow</strong> for
            preprocessing
          </li>
        </ul>
      </section>

      <section className="doc-section">
        <h2>Frontend Stack</h2>
        <ul>
          <li>
            <strong>React.js</strong> (SPA)
          </li>
          <li>Modern CSS with a clean, minimal layout</li>
          <li>Pages include: Upload, Stored Files, Dashboard, Documentation</li>
        </ul>
      </section>

      <section className="doc-section">
        <h2>Supported Files</h2>
        <p>Supported input types:</p>
        <ul>
          <li>
            <code>.pdf</code> – First page only
          </li>
          <li>
            <code>.tif</code>, <code>.jpg</code>, <code>.png</code> – All
            handled natively
          </li>
        </ul>
      </section>

      <section className="doc-section">
        <h2>Notes & Limitations</h2>
        <ul>
          <li>Only single-page PDFs are supported for now</li>
          <li>Input files must be under 10MB</li>
          <li>
            Trained on grayscale documents; colored documents may reduce
            accuracy
          </li>
        </ul>
      </section>
    </div>
  );
};

export default Documentation;
