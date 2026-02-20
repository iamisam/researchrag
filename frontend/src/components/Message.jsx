import { User, Bot, FileText } from 'lucide-react';
import ReactMarkdown from 'react-markdown';

export default function Message({ message }) {
  const isUser = message.role === 'user';

  return (
    <div className={`message ${message.role}`}>
      <div className="message-icon">
        {isUser ? <User size={20} /> : <Bot size={20} />}
      </div>

      <div className="message-content">
        <div className="message-text">
          {isUser ? (
            <p>{message.content}</p>
          ) : (
            <ReactMarkdown>{message.content}</ReactMarkdown>
          )}
        </div>

        {message.sources && message.sources.length > 0 && (
          <div className="message-sources">
            <div className="sources-header">
              <FileText size={14} />
              <span>Sources</span>
            </div>
            <div className="sources-list">
              {message.sources.map((source, idx) => (
                <span key={idx} className="source-tag">
                  {source}
                </span>
              ))}
            </div>
          </div>
        )}

        {message.error && (
          <div className="message-error">
            ⚠️ {message.error}
          </div>
        )}
      </div>
    </div>
  );
}
