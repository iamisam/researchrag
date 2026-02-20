import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Upload PDF
export const uploadPDF = async (file, onProgress) => {
  const formData = new FormData();
  formData.append('file', file);

  return apiClient.post('/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    onUploadProgress: (progressEvent) => {
      if (onProgress) {
        const percentCompleted = Math.round(
          (progressEvent.loaded * 100) / progressEvent.total
        );
        onProgress(percentCompleted);
      }
    },
  });
};

// Get all documents
export const getDocuments = async () => {
  return apiClient.get('/documents');
};

// Delete document
export const deleteDocument = async (fileHash) => {
  return apiClient.delete(`/documents/${fileHash}`);
};

// Query RAG
export const queryRAG = async (query, fileHash = null) => {
  return apiClient.post('/query', {
    query,
    file_hash: fileHash,
    top_k: 20,
    top_n: 5,
  });
};

// Health check
export const checkHealth = async () => {
  return apiClient.get('/health');
};

export default apiClient;
