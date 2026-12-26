import { useState } from "react";
import "./App.css";

function App() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function uploadPDF() {
    if (!file) {
      setError("Please select a PDF first.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/upload-pdf",
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Upload failed.");
      }

      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="App">
      <h1>Chat with Your PDF</h1>
      <p>Upload a PDF to get started.</p>

      <input
        type="file"
        accept=".pdf,application/pdf"
        onChange={(e) => {
          setFile(e.target.files[0]);
          setResult(null);
          setError("");
        }}
      />

      <br /><br />

      <button onClick={uploadPDF} disabled={loading}>
        {loading ? "Uploading..." : "Upload PDF"}
      </button>

      {error && <p className="error">{error}</p>}

      {result && (
        <div className="result">
          <h2>PDF Uploaded Successfully!</h2>
          <p>Filename: {result.filename}</p>
          <p>Total pages: {result.total_pages}</p>
          <p>Pages containing text: {result.pages_with_text}</p>

          <h3>Extracted Text Preview:</h3>
          <pre>{result.preview || "No readable text found."}</pre>
        </div>
      )}
    </div>
  );
}

export default App;