import { useState, useEffect } from 'react';
import { FileText, Trash2, RefreshCw } from 'lucide-react';
import { getDocuments, deleteDocument } from '../api/client';

export default function DocumentList({ onDocumentSelect, refreshTrigger }) {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedDoc, setSelectedDoc] = useState(null);

  const fetchDocuments = async () => {
    setLoading(true);
    try {
      const response = await getDocuments();
      setDocuments(response.data.documents || []);
    } catch (error) {
      console.error('Failed to fetch documents:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDocuments();
  }, [refreshTrigger]);

  const handleDelete = async (e, fileHash) => {
    e.stopPropagation();
    
    if (!confirm('Delete this document? This cannot be undone.')) {
      return;
    }

    try {
      await deleteDocument(fileHash);
      setDocuments(docs => docs.filter(doc => doc.file_hash !== fileHash));
      if (selectedDoc === fileHash) {
        setSelectedDoc(null);
        onDocumentSelect(null);
      }
    } catch (error) {
      alert('Failed to delete document');
    }
  };

  const handleSelect = (doc) => {
    setSelectedDoc(doc.file_hash);
    onDocumentSelect(doc);
  };

  return (
    <div className="document-list">
      <div className="document-list-header">
        <h3>Documents ({documents.length})</h3>
        <button
          className="icon-btn"
          onClick={fetchDocuments}
          title="Refresh"
          disabled={loading}
        >
          <RefreshCw size={18} className={loading ? 'spinning' : ''} />
        </button>
      </div>

      <div className="documents">
        {loading ? (
          <div className="loading-state">
            <div className="spinner"></div>
            <p>Loading...</p>
          </div>
        ) : documents.length === 0 ? (
          <div className="empty-state">
            <FileText size={48} strokeWidth={1} />
            <p>No documents yet</p>
            <span>Upload a PDF to get started</span>
          </div>
        ) : (
          documents.map((doc) => (
            <div
              key={doc.file_hash}
              className={`document-item ${selectedDoc === doc.file_hash ? 'selected' : ''}`}
              onClick={() => handleSelect(doc)}
            >
              <FileText size={20} />
              <div className="doc-info">
                <span className="doc-name" title={doc.file_name}>
                  {doc.file_name}
                </span>
                <span className="doc-status">{doc.status}</span>
              </div>
              <button
                className="delete-btn"
                onClick={(e) => handleDelete(e, doc.file_hash)}
                title="Delete"
              >
                <Trash2 size={16} />
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
