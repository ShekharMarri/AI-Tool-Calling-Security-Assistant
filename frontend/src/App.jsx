import React, { useState } from 'react';

function App() {
  const [prompt, setPrompt] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [response, setResponse] = useState(null);

  const exampleQueries = [
    "What are the scan results for project_123?",
    "Tell me about CVE-2024-12345",
    "Create a ticket for a high severity SQL injection in login.py"
  ];

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!prompt.trim()) return;

    setLoading(true);
    setError(null);
    setResponse(null);

    try {
      const res = await fetch('/api/ai-assistant', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ prompt }),
      });

      if (!res.ok) {
        throw new Error(`Error: ${res.status} ${res.statusText}`);
      }

      const data = await res.json();
      setResponse(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setPrompt('');
    setResponse(null);
    setError(null);
  };

  const useExample = (example) => {
    setPrompt(example);
  };

  return (
    <div className="app">
      <div className="header">
        <h1>🔒 AI Security Assistant</h1>
        <p>DevSecOps assistant powered by AI with function calling</p>
      </div>

      <div className="container">
        <form onSubmit={handleSubmit}>
          <div className="input-section">
            <label htmlFor="prompt">Ask a security question:</label>
            <textarea
              id="prompt"
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="e.g., What are the scan results for project_123?"
              disabled={loading}
            />
            <div className="example-queries">
              <strong>Example queries:</strong>
              <ul>
                {exampleQueries.map((example, idx) => (
                  <li key={idx}>
                    <a 
                      href="#" 
                      onClick={(e) => { e.preventDefault(); useExample(example); }}
                      style={{ color: '#667eea', textDecoration: 'none' }}
                    >
                      {example}
                    </a>
                  </li>
                ))}
              </ul>
            </div>
          </div>

          <div className="button-group">
            <button type="submit" className="btn btn-primary" disabled={loading || !prompt.trim()}>
              {loading ? 'Processing...' : 'Send'}
            </button>
            <button type="button" className="btn btn-secondary" onClick={handleClear}>
              Clear
            </button>
          </div>
        </form>

        {loading && (
          <div className="loading">
            <div className="spinner"></div>
            <div>AI is processing your request...</div>
          </div>
        )}

        {error && (
          <div className="error">
            <strong>Error:</strong> {error}
          </div>
        )}

        {response && (
          <div className="results">
            <h2>Response</h2>

            <div className="model-decision">
              <strong>Model Decision:</strong> <span>{response.model_decision}</span>
            </div>

            <div className="response-section">
              <h3>AI Response</h3>
              <p className="response-text">{response.response}</p>
            </div>

            {response.tool_calls && response.tool_calls.length > 0 && (
              <div className="tool-calls">
                <h3>Tool Calls ({response.tool_calls.length})</h3>
                {response.tool_calls.map((toolCall, idx) => (
                  <div key={idx} className="tool-call">
                    <div className="tool-call-header">
                      <span className="tool-name">{toolCall.name}</span>
                    </div>

                    <div className="tool-section">
                      <h4>Arguments</h4>
                      <div className="code-block">
                        <pre>{JSON.stringify(toolCall.arguments, null, 2)}</pre>
                      </div>
                    </div>

                    <div className="tool-section">
                      <h4>Result</h4>
                      <div className="code-block">
                        <pre>{JSON.stringify(toolCall.result, null, 2)}</pre>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
