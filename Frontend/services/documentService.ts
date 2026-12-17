const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export type Document = {
  id: number;
  filename: string;
  uploaded_by: string | null;
  department: string | null;
  document_type: string;
  created_at: string;
  status: string;
};

export type UploadResponse = {
  message: string;
  document_id: string;
  filename: string;
  chunks_created: number;
  vectors_stored: number;
};

export async function uploadDocument(file: File): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file); // must match the `file` parameter in FastAPI

  // Don't set Content-Type manually, the browser adds the multipart boundary
  const response = await fetch("http://127.0.0.1:8000/document/upload", {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    throw new Error("Upload failed");
  }

  return response.json();
}

// Fetch all documents
export async function getDocuments(): Promise<Document[]> {
  const response = await fetch(`${API_BASE_URL}/document/`);

  if (!response.ok) {
    throw new Error("Failed to fetch documents");
  }

  return response.json();
}

// Delete a document
export async function deleteDocument(id: number) {
  const response = await fetch(
    `${API_BASE_URL}/document/${id}`,
    {
      method: "DELETE",
    }
  );

  if (!response.ok) {
    throw new Error("Failed to delete document");
  }

  return response.json();
}
