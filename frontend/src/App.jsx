import { useState } from 'react';
import UploadZone from './components/UploadZone';
import DocumentList from './components/DocumentList';
import ChatInterface from './components/ChatInterface';
import './App.css';

function App() {
  const [selectedDocument, setSelectedDocument] = useState(null);
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  const handleUploadComplete = (data) => {
    // Trigger document list refresh
    setRefreshTrigger((prev) => prev + 1);
  };

  const handleDocumentSelect = (doc) => {
    setSelectedDocument(doc);
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>📚 Research Paper RAG</h1>
        <p>Upload PDFs and chat with your research papers</p>
      </header>

      <div className="app-container">
        <aside className="sidebar">
          <UploadZone onUploadComplete={handleUploadComplete} />
          <DocumentList
            onDocumentSelect={handleDocumentSelect}
            refreshTrigger={refreshTrigger}
          />
        </aside>

        <main className="main-content">
          <ChatInterface selectedDocument={selectedDocument} />
        </main>
      </div>
    </div>
  );
}

export default App;
