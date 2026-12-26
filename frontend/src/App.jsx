import { useState } from "react";
import "./App.css";

// Backend URL
const API_BASE_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

function App() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [question, setQuestion] = useState("");
  const [chatHistory, setChatHistory] = useState([]);
  const [asking, setAsking] = useState(false);
  const [chatError, setChatError] = useState("");

  // Upload PDF
  async function uploadPDF() {
    if (!file) {
      setError("Please select a PDF first.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);
    setChatHistory([]);
    setChatError("");

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch(
        `${API_BASE_URL}/upload-pdf`,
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

  // Ask question
  async function askQuestion() {
    if (!question.trim()) {
      setChatError("Please enter a question.");
      return;
    }

    if (asking) return;

    const currentQuestion = question.trim();

    setAsking(true);
    setChatError("");
    setQuestion("");

    try {
      const response = await fetch(
        `${API_BASE_URL}/ask`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            question: currentQuestion,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not generate answer.");
      }

      setChatHistory((previousHistory) => [
        ...previousHistory,
        {
          question: currentQuestion,
          answer: data.answer,
          sourcePages: data.source_pages || [],
          sources: data.sources || [],
        },
      ]);

    } catch (err) {
      setChatError(err.message);
      setQuestion(currentQuestion);
    } finally {
      setAsking(false);
    }
  }

  // Clear chat history
  function clearChat() {
    setChatHistory([]);
    setChatError("");
  }

  return (
    <div className="App">

      <h1>Chat with Your PDF</h1>

      <p>
        Upload a PDF and ask questions about its content.
      </p>

      {/* PDF Upload Section */}

      <div className="upload-section">

        <input
          type="file"
          accept=".pdf,application/pdf"
          onChange={(e) => {
            setFile(e.target.files[0]);
            setResult(null);
            setChatHistory([]);
            setError("");
            setChatError("");
          }}
        />

        <button
          onClick={uploadPDF}
          disabled={loading}
        >
          {loading ? "Uploading..." : "Upload PDF"}
        </button>

        {error && (
          <p className="error">{error}</p>
        )}

      </div>

      {/* PDF Details */}

      {result && (
        <div className="result">

          <h2>PDF Uploaded Successfully!</h2>

          <p>
            <strong>Filename:</strong> {result.filename}
          </p>

          <p>
            <strong>Total Pages:</strong> {result.total_pages}
          </p>

          <p>
            <strong>Pages Containing Text:</strong>{" "}
            {result.pages_with_text}
          </p>

          <h3>Extracted Text Preview</h3>

          <pre>
            {result.text_preview || "No readable text found."}
          </pre>

        </div>
      )}

      {/* Chat Section */}

      {result && (
        <div className="chat">

          <h2>Chat with Your PDF</h2>

          <button
            className="clear-button"
            onClick={clearChat}
            disabled={chatHistory.length === 0 || asking}
          >
            Clear Chat
          </button>

          {/* Chat History */}

          {chatHistory.map((chat, index) => (

            <div className="chat-message" key={index}>

              <div className="user-message">

                <strong>You:</strong>

                <p>{chat.question}</p>

              </div>

              <div className="answer">

                <strong>AI Assistant:</strong>

                <p>{chat.answer}</p>

                <h4>Source Pages:</h4>

                <p>
                  {chat.sourcePages.length > 0
                    ? chat.sourcePages.join(", ")
                    : "No source pages returned."}
                </p>

                <h4>Source Passages:</h4>

                {chat.sources.length > 0 ? (

                  chat.sources.map((source, sourceIndex) => (

                    <div
                      className="source-card"
                      key={sourceIndex}
                    >

                      <strong>
                        Page {source.page}
                      </strong>

                      <p>{source.text}</p>

                    </div>

                  ))

                ) : (

                  <p>No source passages available.</p>

                )}

              </div>

            </div>

          ))}

          {/* Loading Message */}

          {asking && (
            <p className="loading-message">
              AI is thinking...
            </p>
          )}

          {/* Error Message */}

          {chatError && (
            <p className="error">{chatError}</p>
          )}

          {/* Question Input */}

          <div className="question-input">

            <input
              type="text"
              placeholder="Ask something about your PDF..."
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !asking) {
                  askQuestion();
                }
              }}
            />

            <button
              onClick={askQuestion}
              disabled={asking}
            >
              {asking ? "Thinking..." : "Ask"}
            </button>

          </div>

        </div>
      )}

    </div>
  );
}

export default App;