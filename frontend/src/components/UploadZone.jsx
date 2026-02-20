import { useState } from 'react';
import { Upload, FileText, X, CheckCircle, AlertCircle } from 'lucide-react';
import { uploadPDF } from '../api/client';

export default function UploadZone({ onUploadComplete }) {
  const [dragActive, setDragActive] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [status, setStatus] = useState(null); // { type: 'success' | 'error', message: '' }

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      handleFile(e.target.files[0]);
    }
  };

  const handleFile = async (file) => {
    // Validate file type
    if (!file.name.endsWith('.pdf')) {
      setStatus({ type: 'error', message: 'Only PDF files are allowed' });
      return;
    }

    // Validate file size (50MB)
    if (file.size > 50 * 1024 * 1024) {
      setStatus({ type: 'error', message: 'File too large (max 50MB)' });
      return;
    }

    setUploading(true);
    setStatus(null);
    setProgress(0);

    try {
      const response = await uploadPDF(file, setProgress);
      setStatus({
        type: 'success',
        message: `✓ ${file.name} processed successfully`,
      });
      setProgress(100);

      // Notify parent component
      if (onUploadComplete) {
        onUploadComplete(response.data);
      }

      // Clear status after 3 seconds
      setTimeout(() => {
        setStatus(null);
        setProgress(0);
      }, 3000);
    } catch (error) {
      setStatus({
        type: 'error',
        message: error.response?.data?.detail || 'Upload failed',
      });
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="upload-zone">
      <div
        className={`dropzone ${dragActive ? 'active' : ''} ${uploading ? 'uploading' : ''}`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
      >
        <input
          type="file"
          id="file-upload"
          accept=".pdf"
          onChange={handleChange}
          disabled={uploading}
          style={{ display: 'none' }}
        />

        {uploading ? (
          <div className="upload-progress">
            <div className="spinner"></div>
            <p>Processing... {progress}%</p>
            <div className="progress-bar">
              <div className="progress-fill" style={{ width: `${progress}%` }}></div>
            </div>
          </div>
        ) : (
          <label htmlFor="file-upload" className="upload-label">
            <Upload size={48} />
            <p className="upload-text">
              <strong>Click to upload</strong> or drag and drop
            </p>
            <p className="upload-hint">PDF files only (max 50MB)</p>
          </label>
        )}
      </div>

      {status && (
        <div className={`status-message ${status.type}`}>
          {status.type === 'success' ? (
            <CheckCircle size={20} />
          ) : (
            <AlertCircle size={20} />
          )}
          <span>{status.message}</span>
        </div>
      )}
    </div>
  );
}
