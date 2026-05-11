import { useState } from "react";
import "./App.css";

export default function App() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const handleFile = (e) => {
    const f = e.target.files[0];
    setFile(f);
    setResult(null);

    if (f) {
      setPreview(URL.createObjectURL(f));
    }
  };

  const analyze = async () => {
    if (!file) return;

    setLoading(true);
    setResult(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch("http://localhost:8000/analyze", {
        method: "POST",
        body: formData,
      });

      const data = await res.json();
      setResult(data);
    } catch {
      setResult({ error: "Failed to connect to backend" });
    }

    setLoading(false);
  };

  return (
    <div className="page">
      <div className="layout">

        {/* LEFT PANEL */}
        <div className="panel left">
          <div className="title">Film Breakdown</div>
          <div className="subtitle">Upload a clip or image for AI scouting</div>

          <input
            type="file"
            accept="video/*,image/*"
            onChange={handleFile}
            className="file"
          />

          <button onClick={analyze} disabled={!file || loading}>
            {loading ? "Analyzing..." : "Analyze Film"}
          </button>

          {preview && (
            <div className="previewBox">
              {file.type.startsWith("video") ? (
                <video src={preview} controls />
              ) : (
                <img src={preview} alt="preview" />
              )}
            </div>
          )}
        </div>

        {/* RIGHT PANEL */}
        <div className="panel right">
          <div className="resultTitle">Scouting Report</div>

          {!result && !loading && (
            <div className="placeholder">
              Upload a clip to generate breakdown
            </div>
          )}

          {loading && <div className="loading">Analyzing film...</div>}

          {result && (
            <div className="report">
              {result.error ? (
                <div className="error">{result.error}</div>
              ) : (
                <>
                  <div className="meta">
                    Frames: {result.frames_extracted}
                  </div>
                  <pre>{result.analysis}</pre>
                </>
              )}
            </div>
          )}
        </div>

      </div>
    </div>
  );
}