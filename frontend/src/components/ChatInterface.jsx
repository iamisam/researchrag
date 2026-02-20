import { useState, useRef, useEffect } from 'react';
import { Send } from 'lucide-react';
import { queryRAG } from '../api/client';
import Message from './Message';

export default function ChatInterface({ selectedDocument }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Clear chat when document changes
  useEffect(() => {
    setMessages([]);
  }, [selectedDocument]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const userMessage = {
      role: 'user',
      content: input.trim(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await queryRAG(
        userMessage.content,
        selectedDocument?.file_hash
      );

      const assistantMessage = {
        role: 'assistant',
        content: response.data.answer,
        sources: response.data.sources,
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error) {
      const errorMessage = {
        role: 'assistant',
        content: 'Sorry, I encountered an error processing your question.',
        error: error.response?.data?.detail || error.message,
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-interface">
      <div className="chat-header">
        <h2>
          {selectedDocument
            ? `Chat with ${selectedDocument.file_name}`
            : 'Chat with your documents'}
        </h2>
        {selectedDocument && (
          <span className="doc-badge">{selectedDocument.file_name}</span>
        )}
      </div>

      <div className="messages-container">
        {messages.length === 0 ? (
          <div className="empty-chat">
            <h3>👋 Hi! I'm your research assistant</h3>
            <p>
              {selectedDocument
                ? `Ask me anything about ${selectedDocument.file_name}`
                : 'Upload a PDF and ask me questions about it'}
            </p>
            <div className="example-queries">
              <p>Try asking:</p>
              <ul>
                <li>"What are the main findings?"</li>
                <li>"Summarize the methodology"</li>
                <li>"What datasets were used?"</li>
              </ul>
            </div>
          </div>
        ) : (
          <>
            {messages.map((msg, idx) => (
              <Message key={idx} message={msg} />
            ))}
            {loading && (
              <div className="message assistant">
                <div className="message-icon">
                  <div className="thinking-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                </div>
                <div className="message-content">
                  <p className="thinking-text">Thinking...</p>
                </div>
              </div>
            )}
          </>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSubmit} className="chat-input-form">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask a question..."
          disabled={loading}
          className="chat-input"
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="send-btn"
        >
          <Send size={20} />
        </button>
      </form>
    </div>
  );
}
