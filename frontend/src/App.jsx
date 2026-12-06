
import { useState } from "react";
import "./App.css";

const API_URL = "https://llm-service-m1-1.onrender.com";

function App() {
  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  async function sendMessage(e) {
    e.preventDefault();

    if (!message.trim() || loading) return;

    const userMessage = message.trim();

    setMessages((prev) => [
      ...prev,
      { role: "user", text: userMessage }
    ]);

    setMessage("");
    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ message: userMessage })
      });

      if (!response.ok) {
        throw new Error("Server request failed");
      }

      const answer = await response.text();

      setMessages((prev) => [
        ...prev,
        { role: "bot", text: answer }
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "bot",
          text: "Unable to connect to the AI server. Please try again."
        }
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app">
      <header className="header">
        <div>
          <h1>AI Assistant</h1>
          <p>Powered by Gemini, Groq & NVIDIA</p>
        </div>
        <span>● Online</span>
      </header>

      <main className="chat-box">
        {messages.length === 0 && (
          <div className="welcome">
            <h2>What can I help you with?</h2>
            <p>Your AI assistant is ready. Ask away.</p>
          </div>
        )}

        {messages.map((item, index) => (
          <div key={index} className={`message ${item.role}`}>
            {item.text}
          </div>
        ))}

        {loading && (
          <div className="message bot">
            Thinking...
          </div>
        )}
      </main>

      <form className="input-area" onSubmit={sendMessage}>
        <input
          type="text"
          placeholder="Ask me anything..."
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          disabled={loading}
        />
        <button type="submit" disabled={loading}>
          {loading ? "Sending..." : "Send"}
        </button>
      </form>
    </div>
  );
}

export default App;
