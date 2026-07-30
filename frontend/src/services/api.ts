const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// --- Token helpers ---
const getToken = (): string | null =>
  typeof window !== "undefined" ? localStorage.getItem("token") : null;

const authHeaders = () => ({
  "Content-Type": "application/json",
  Authorization: `Bearer ${getToken()}`,
});

export const api = {
  // --- Auth ---
  register: async (name: string, email: string, password: string) => {
    const res = await fetch(`${API_URL}/auth/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, email, password }),
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || "Registration failed");
    }
    return res.json();
  },

  login: async (email: string, password: string) => {
    const res = await fetch(`${API_URL}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || "Login failed");
    }
    return res.json();
  },

  // --- Documents ---
  getDocuments: async (page = 1, limit = 10) => {
    const res = await fetch(`${API_URL}/documents/?page=${page}&limit=${limit}`, {
      headers: authHeaders(),
    });
    if (!res.ok) throw new Error("Failed to fetch documents");
    return res.json();
  },

  getSingleDocument: async (id: string) => {
    const res = await fetch(`${API_URL}/documents/${id}`, {
      headers: authHeaders(),
    });
    if (!res.ok) throw new Error("Failed to fetch document");
    return res.json();
  },

  createDocument: async (data: any) => {
    const res = await fetch(`${API_URL}/documents/`, {
      method: "POST",
      headers: authHeaders(),
      body: JSON.stringify(data),
    });
    return res.json();
  },

  deleteDocument: async (id: string) => {
    const res = await fetch(`${API_URL}/documents/${id}`, {
      method: "DELETE",
      headers: authHeaders(),
    });
    if (!res.ok) throw new Error("Failed to delete document");
    return true;
  },

  uploadFile: async (id: string, file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    const res = await fetch(`${API_URL}/documents/${id}/upload`, {
      method: "POST",
      headers: { Authorization: `Bearer ${getToken()}` },
      body: formData,
    });
    return res.json();
  },

  askQuestion: async (id: string, question: string) => {
    const res = await fetch(`${API_URL}/documents/${id}/ask`, {
      method: "POST",
      headers: authHeaders(),
      body: JSON.stringify({ question }),
    });
    if (!res.ok) throw new Error("Failed to ask question");
    return res;
  },
};