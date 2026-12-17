"use client";

import { ChangeEvent, useEffect, useRef, useState } from "react";
import {
  Document,
  getDocuments,
  deleteDocument,
  uploadDocument,
} from "@/services/documentService";

export default function DocumentManager() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [deletingId, setDeletingId] = useState<number | null>(null);
  const [uploading, setUploading] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  async function loadDocuments() {
    try {
      setLoading(true);
      setError("");
      const data = await getDocuments();
      setDocuments(data);
    } catch {
      setError("Unable to load documents. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDocuments();
  }, []);

  async function handleFileChange(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;

    try {
      setUploading(true);
      setError("");
      setSuccess("");

      const result = await uploadDocument(file);

      setSuccess(
        `"${result.filename}" uploaded (${result.chunks_created} chunks created).`
      );
      await loadDocuments();
    } catch {
      setError("Unable to upload document. Please try again.");
    } finally {
      setUploading(false);
      // Reset so the same file can be selected again
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  }

  async function handleDelete(id: number) {
    const confirmed = window.confirm(
      "Are you sure you want to delete this document?"
    );
    if (!confirmed) return;

    try {
      setDeletingId(id);
      setError("");
      setSuccess("");
      await deleteDocument(id);
      setDocuments((previous) => previous.filter((doc) => doc.id !== id));
    } catch {
      setError("Unable to delete document. Please try again.");
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <section className="docs-card">
      <div className="docs-card-top">
        <div>
          <h2>Uploaded documents</h2>
          <p>
            {loading
              ? "Loading..."
              : `${documents.length} document${documents.length === 1 ? "" : "s"} in your knowledge base`}
          </p>
        </div>

        <div className="docs-toolbar">
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,.doc,.docx,.txt,.md"
            onChange={handleFileChange}
            hidden
          />

          <button
            type="button"
            className="docs-btn"
            onClick={loadDocuments}
            disabled={loading || uploading}
          >
            {loading ? "Refreshing..." : "Refresh"}
          </button>

          <button
            type="button"
            className="docs-btn docs-btn-primary"
            onClick={() => fileInputRef.current?.click()}
            disabled={uploading}
          >
            {uploading ? (
              <>
                <span className="docs-spinner" /> Uploading...
              </>
            ) : (
              "+ Upload document"
            )}
          </button>
        </div>
      </div>

      {error && <p className="docs-error">{error}</p>}
      {success && <p className="docs-success">{success}</p>}

      {loading ? (
        <p className="docs-empty">Loading documents...</p>
      ) : documents.length === 0 ? (
        <p className="docs-empty">
          No documents found. Upload a document to get started.
        </p>
      ) : (
        <div className="docs-table-wrap">
          <table className="docs-table">
            <thead>
              <tr>
                <th>Filename</th>
                <th>Type</th>
                <th>Department</th>
                <th>Uploaded by</th>
                <th>Status</th>
                <th>Uploaded at</th>
                <th aria-label="Actions" />
              </tr>
            </thead>
            <tbody>
              {documents.map((doc) => (
                <tr key={doc.id}>
                  <td className="docs-filename">{doc.filename}</td>
                  <td>
                    <span className="docs-tag">
                      {doc.document_type.toUpperCase()}
                    </span>
                  </td>
                  <td>{doc.department}</td>
                  <td>{doc.uploaded_by}</td>
                  <td>
                    <span className="docs-status">{doc.status}</span>
                  </td>
                  <td>{new Date(doc.created_at).toLocaleDateString()}</td>
                  <td className="docs-actions">
                    <button
                      type="button"
                      className="docs-delete"
                      onClick={() => handleDelete(doc.id)}
                      disabled={deletingId === doc.id}
                    >
                      {deletingId === doc.id ? "Deleting..." : "Delete"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}