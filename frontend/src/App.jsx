import { useState, useEffect } from "react";
import Editor from "@monaco-editor/react";
import "./App.css";

function App() {
  const [code, setCode] = useState("");
  const [suggestion, setSuggestion] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!code.trim()) return;

    const timer = setTimeout(async () => {
      try {
        setLoading(true);

        const response = await fetch("http://127.0.0.1:8000/suggest", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            code,
          }),
        });

        const data = await response.json();
        setSuggestion(data.suggestion);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }, 1200);

    return () => clearTimeout(timer);
  }, [code]);

  return (
    <div className="app">
      <header>
        <h1>RepoCoder</h1>
        <p>Local AI Code Completion powered by DeepSeek</p>
      </header>

      <div className="editor-wrapper">
        <Editor
          height="60vh"
          defaultLanguage="python"
          theme="vs-dark"
          value={code}
          onChange={(value) => setCode(value || "")}
          options={{
            fontSize: 18,
            minimap: {
              enabled: false,
            },
            scrollBeyondLastLine: false,
            smoothScrolling: true,
            cursorBlinking: "smooth",
            wordWrap: "on",
          }}
        />
      </div>

      <div className="status">
        {loading ? "Thinking..." : ""}
      </div>

      <div className="suggestion">
        <h3>Latest Suggestion</h3>
        <code>{suggestion}</code>
      </div>
    </div>
  );
}

export default App;