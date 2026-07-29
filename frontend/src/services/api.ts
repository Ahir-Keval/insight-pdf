const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export const api = {
    getDocuments: async (page = 1, limit = 10) => {
        const res = await fetch(`${API_URL}/documents/?page=${page}&limit=${limit}`);
        if (!res.ok) throw new Error("Failed to fetch documents");
        return res.json();
    },

    getSingleDocument: async (id: string) => {
        const res = await fetch(`${API_URL}/documents/${id}`);
        if (!res.ok) throw new Error("Failed to fetch document");
        return res.json();
    },

    createDocument: async (data:any) => {
        const res = await fetch(`${API_URL}/documents/`,{
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body:JSON.stringify(data),
        });
        return res.json();
    },
    deleteDocument: async (id:string) => {
        const res = await fetch(`${API_URL}/documents/${id}`,{
            method:"DELETE"
        });
        if (!res.ok) throw new Error("Failed to delete document");
        return true;
    },

    uploadFile: async (id:string,file: File) => {
        const formData = new FormData();
        formData.append("file",file);

        const res = await fetch(`${API_URL}/documents/${id}/upload`,{
            method: "POST",
            body: formData,
        });
        return res.json();
    },
     askQuestion: async (id:string, question:string) => {
        const res = await fetch(`${API_URL}/documents/${id}/ask`,{
            method : "POST",
            headers : {"Content-Type": "application/json"},
            body: JSON.stringify({question}),
        });
        return res.json();
     }

};