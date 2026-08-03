"use client";

import { useState, useEffect, useRef } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/services/api"
export default function Home() {
  const router = useRouter();
  const [isUploading, setIsUploading] = useState(false)
  const [isProcessingAI, setIsProcessingAI] = useState(false)
  const [activeDocId, setActiveDocId] = useState<string | null>(null);
  const [question, setQuestion] = useState("");
  const [chats, setChats] = useState<Record<string, {role: "user" | "assistant", content: string}[]>>({});
  const [isAsking, setIsAsking] = useState(false);
  const [documents, setDocuments] = useState<any[]>([]);
  const [user, setUser] = useState<any>(null);
  const [serverStatus, setServerStatus] = useState<"checking" | "waking" | "ready" | "error">("checking");

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const chatContainerRef = useRef<HTMLDivElement>(null);
  const [showScrollButton, setShowScrollButton] = useState(false);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  const handleScroll = () => {
    if (!chatContainerRef.current) return;
    const { scrollTop, scrollHeight, clientHeight } = chatContainerRef.current;
    // Show button if we are scrolled up by more than 100px
    const isScrolledUp = scrollHeight - scrollTop - clientHeight > 100;
    setShowScrollButton(isScrolledUp);
  };

  // Auto-scroll when new messages are added or during streaming
  useEffect(() => {
    if (!showScrollButton) {
      scrollToBottom();
    }
  }, [chats, isAsking, showScrollButton]);

  const fetchDocuments = async () => {
    try {
      // If the request takes longer than 1.5s, assume the free-tier server is waking up
      const timeoutId = setTimeout(() => {
        setServerStatus(prev => prev === "checking" ? "waking" : prev);
      }, 1500);

      const docs = await api.getDocuments();
      clearTimeout(timeoutId);
      setDocuments(docs);
      setServerStatus("ready");
    } catch (error) {
      console.error("Failed to fetch documents", error);
      setServerStatus("error");
    }
  };

  useEffect(() => {
    const token = localStorage.getItem("token");
    const storedUser = localStorage.getItem("user");
    if (!token) {
      router.push("/login");
      return;
    }
    if (storedUser) setUser(JSON.parse(storedUser));
    fetchDocuments();
  }, []);

  useEffect(() => {
    if (activeDocId) {
      api.getSingleDocument(activeDocId).then(doc => {
         setChats(prev => ({...prev, [activeDocId]: doc.chats || []}));
      }).catch(err => console.error("Failed to load chat history", err));
    }
  }, [activeDocId]);

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    
    if(!file) return;

    setIsUploading(true);
    try{
      const newDoc = await api.createDocument({
        title: file.name,
        description: "Uploaded from frontend UI",
        department:"QA",
        document_type:"SOP",
        version:"1.0",
      });

      await api.uploadFile(newDoc.id,file);
      setActiveDocId(newDoc.id);
      setIsUploading(false); // HTTP upload is done
      setIsProcessingAI(true);
      
      const checkStatus = async () => {
         try {
            const doc = await api.getSingleDocument(newDoc.id);
            if (doc.is_processed) {
               alert("Document processed successfully!");
               setIsProcessingAI(false);
               fetchDocuments();
            } else {
               setTimeout(checkStatus, 3000);
            }
         } catch(e) {
            setTimeout(checkStatus, 3000);
         }
      };
      
      checkStatus();
      fetchDocuments();
    }
    catch (error){
      console.error(error);
      alert("Upload failed. The server might be asleep or unavailable. Please wait a moment and try again.");
      setIsUploading(false);
    }
  };
  const handleAskQuestion = async () => {
        if (!activeDocId || !question.trim()) return;
        
        const userQuestion = question;
        setQuestion(""); // clear input box early
        setIsAsking(true);
        
        const currentChat = chats[activeDocId] || [];
        const updatedChatWithUser = [...currentChat, { role: "user" as const, content: userQuestion }];
        
        setChats(prev => ({ ...prev, [activeDocId]: updatedChatWithUser }));
        
        try {
          const response = await api.askQuestion(activeDocId, userQuestion);
          
          if (!response.body) throw new Error("No response body");
          
          const reader = response.body.getReader();
          const decoder = new TextDecoder();
          let aiResponse = "";
          
          // Add empty assistant message that we will append to
          setChats(prev => ({
            ...prev, 
            [activeDocId]: [...updatedChatWithUser, { role: "assistant" as const, content: "" }]
          }));

          while (true) {
            const { done, value } = await reader.read();
            if (done) break;
            
            const chunk = decoder.decode(value, { stream: true });
            // Split into smaller chunks (like words/spaces) to simulate typing delay
            const tokens = chunk.split(/( )/);
            for (const token of tokens) {
              if (!token) continue;
              aiResponse += token;
              
              setChats(prev => {
                const chatList = [...(prev[activeDocId] || [])];
                // Update the last message (the assistant one)
                chatList[chatList.length - 1] = { role: "assistant" as const, content: aiResponse };
                return { ...prev, [activeDocId]: chatList };
              });
              
              // Small delay to simulate word-by-word streaming
              await new Promise(r => setTimeout(r, 20));
            }
          }
        } catch (error) {
          setChats(prev => ({
            ...prev, 
            [activeDocId]: [...updatedChatWithUser, { role: "assistant" as const, content: "Sorry, something went wrong asking the AI." }]
          }));
        } finally {
          setIsAsking(false);
        }
      };
      return (
        <main className="min-h-screen bg-slate-950 text-slate-200 selection:bg-indigo-500/30 font-sans">
          
          {/* Premium Header / Hero Section */}
          <div className="relative overflow-hidden border-b border-slate-800/50 bg-slate-900/20 backdrop-blur-xl">
            <div className="absolute inset-0 bg-gradient-to-r from-indigo-500/10 via-purple-500/10 to-transparent" />
            <div className="max-w-6xl mx-auto px-6 py-20 relative z-10 flex items-end justify-between">
              <div>
                <h1 className="text-5xl font-extrabold tracking-tight text-white mb-4">
                  Document <span className="text-transparent bg-clip-text bg-gradient-to-r from-indigo-400 to-cyan-400">Intelligence</span>
                </h1>
                <p className="text-lg text-slate-400 max-w-2xl">
                  Upload your PDFs, manuals, and standard operating procedures. Our RAG engine extracts the knowledge, and our AI answers your questions instantly.
                </p>
              </div>
              <div className="flex items-center gap-4 pb-1">
                {user && <span className="text-slate-400 text-sm">Hi, <span className="text-white font-medium">{user.name}</span></span>}
                <button
                  onClick={() => {
                    localStorage.removeItem("token");
                    localStorage.removeItem("user");
                    router.push("/login");
                  }}
                  className="px-4 py-2 rounded-lg border border-slate-700 text-slate-400 hover:text-white hover:border-slate-500 text-sm transition-colors"
                >
                  Sign Out
                </button>
              </div>
            </div>
          </div>
    
          {/* Main Content Area */}
          <div className="max-w-6xl mx-auto px-6 py-12"/>
            
            {/* Server Status Banners */}
            {serverStatus === "waking" && (
              <div className="bg-amber-500/10 border border-amber-500/30 text-amber-200 px-4 py-3 rounded-lg mb-8 flex items-center gap-3 animate-pulse">
                <span className="text-xl">⏳</span>
                <p><strong>Waking up the server...</strong> This is the first request in a while, so it might take up to a minute. Please be patient!</p>
              </div>
            )}
            {serverStatus === "error" && (
              <div className="bg-red-500/10 border border-red-500/30 text-red-200 px-4 py-3 rounded-lg mb-8 flex items-center gap-3">
                <span className="text-xl">⚠️</span>
                <p><strong>Connection Error:</strong> Cannot reach the server. Please check your connection or try refreshing.</p>
              </div>
            )}

            <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            
            {/* Left Column: Upload & List */}
            <div className="md:col-span-1 space-y-6">
              <div className="p-6 rounded-2xl bg-slate-900/50 border border-slate-800 backdrop-blur-sm shadow-xl">
                <h2 className="text-xl font-semibold text-white mb-4">Upload Document</h2>
                <label className="w-full py-3 rounded-lg bg-indigo-500 hover:bg-indigo-400 transition-all font-medium text-white shadow-[0_0_15px_rgba(99,102,241,0.3)] hover:shadow-[0_0_25px_rgba(99,102,241,0.5)] flex items-center justify-center cursor-pointer">
                  {isUploading ? "Processing AI... 🧠" : "+ Select File"}
                  <input 
                    type="file" 
                    accept=".pdf,.docx,.xlsx,.pptx,.txt"
                    className="hidden" 
                    onChange={handleFileUpload} 
                    disabled={isUploading}
                  />
                </label>
              </div>

              {/* Document List */}
              <div className="p-6 rounded-2xl bg-slate-900/50 border border-slate-800 backdrop-blur-sm shadow-xl flex flex-col h-[400px]">
                <h2 className="text-xl font-semibold text-white mb-4">Your Documents</h2>
                <div className="flex-1 overflow-y-auto space-y-3 pr-2 scrollbar-thin scrollbar-thumb-slate-700 scrollbar-track-transparent">
                  {serverStatus === "checking" || serverStatus === "waking" ? (
                    <div className="flex justify-center items-center h-full">
                      <p className="text-slate-500 text-sm animate-pulse">Loading documents...</p>
                    </div>
                  ) : documents.length === 0 ? (
                    <p className="text-slate-500 text-sm italic">No documents uploaded yet.</p>
                  ) : (
                    documents.map((doc) => (
                          <div 
                            key={doc.id}
                            className={`p-4 rounded-xl transition-all border relative group ${
                              activeDocId === doc.id 
                                ? "bg-indigo-500/20 border-indigo-500 shadow-[0_0_15px_rgba(99,102,241,0.15)] text-white" 
                                : "bg-slate-950/50 border-slate-800 text-slate-300 hover:bg-slate-800 hover:border-slate-700 hover:text-white"
                            }`}
                          >
                            {/* Clickable Area for Selection */}
                            <div className="cursor-pointer pr-8" onClick={() => setActiveDocId(doc.id)}>
                              <p className="font-medium truncate" title={doc.title}>{doc.title}</p>
                              <p className="text-xs text-slate-500 mt-2 flex items-center justify-between">
                                <span>{doc.created_at ? new Date(doc.created_at).toLocaleDateString() : 'Today'}</span>
                                {doc.is_processed ? (
                                  <span className="text-emerald-400 font-medium">Ready</span>
                                ) : (
                                  <span className="text-amber-400 font-medium animate-pulse">Processing...</span>
                                )}
                              </p>
                            </div>
    
                            {/* Hover Delete Button */}
                            <button 
                              onClick={async (e) => {
                                e.stopPropagation(); // prevent clicking the background
                                if (confirm("Are you sure you want to delete this document?")) {
                                    try {
                                        await api.deleteDocument(doc.id);
                                        if (activeDocId === doc.id) setActiveDocId(null);
                                        fetchDocuments();
                                    } catch (error) {
                                        alert("Failed to delete document");
                                    }
                                }
                              }}
                              className="absolute top-3 right-3 text-slate-500 hover:text-red-400 opacity-0 group-hover:opacity-100 transition-opacity p-2"
                              title="Delete Document"
                            >
                              ✕
                            </button>
                          </div>
                        ))
                  )}
                </div>
              </div>
            </div>
    
            {/* Right Column: Chat Interface */}
            <div className="md:col-span-2">
              <div className="h-[600px] p-6 flex flex-col rounded-2xl bg-slate-900/50 border border-slate-800 backdrop-blur-sm shadow-xl">
                
                {/* The Chat Box */}
                <div className="relative flex-1 flex flex-col mb-6 min-h-0">
                  <div 
                    className="flex-1 overflow-y-auto p-4 rounded-xl bg-slate-950/50 border border-slate-800 space-y-4 scrollbar-thin scrollbar-thumb-slate-700 scrollbar-track-transparent min-h-0"
                    ref={chatContainerRef}
                    onScroll={handleScroll}
                  >
                    {!activeDocId ? (
                      <p className="text-slate-500 text-center mt-20">Upload or select a document on the left to start chatting.</p>
                    ) : isProcessingAI ? (
                      <p className="text-indigo-400 animate-pulse text-center mt-20">Extracting knowledge... This might take a few minutes. 🧠</p>
                    ) : (chats[activeDocId] || []).length === 0 ? (
                      <p className="text-slate-500 text-center mt-20">Ask a question about your uploaded document!</p>
                    ) : (
                      (chats[activeDocId] || []).map((msg, idx) => (
                        <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                          <div className={`max-w-[85%] p-4 rounded-xl shadow-md ${
                            msg.role === 'user' 
                            ? 'bg-indigo-600 text-white rounded-br-sm' 
                            : 'bg-slate-800 text-slate-200 rounded-bl-sm whitespace-pre-wrap'
                          }`}>
                            {msg.content}
                          </div>
                        </div>
                      ))
                    )}
                    {isAsking && (
                      <div className="flex justify-start">
                        <div className="max-w-[85%] p-4 rounded-xl bg-slate-800 text-indigo-400 animate-pulse rounded-bl-sm shadow-md">
                          The AI is thinking... 🧠
                        </div>
                      </div>
                    )}
                    <div ref={messagesEndRef} />
                  </div>
                  
                  {/* Hover Scroll Button */}
                  {showScrollButton && (
                    <button
                      onClick={scrollToBottom}
                      className="absolute bottom-4 left-1/2 -translate-x-1/2 p-2 rounded-full bg-slate-800/80 backdrop-blur-sm border border-slate-700 text-slate-300 shadow-[0_0_15px_rgba(0,0,0,0.5)] hover:bg-slate-700 hover:text-white transition-all z-10 flex items-center justify-center animate-bounce"
                      title="Scroll to bottom"
                    >
                      <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 14l-7 7m0 0l-7-7m7 7V3" />
                      </svg>
                    </button>
                  )}
                </div>
    
                {/* The Input Box */}
                <div className="flex gap-4">
                  <input 
                    type="text"
                    disabled={!activeDocId || isAsking || isProcessingAI}
                    value={question}
                    onChange={(e) => setQuestion(e.target.value)}
                    onKeyDown={(e) => e.key === 'Enter' && handleAskQuestion()}
                    placeholder={!activeDocId ? "Upload a document first..." : isProcessingAI ? "Processing document, please wait..." : "E.g. What is the summary of this document?"}
                    className="flex-1 px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 focus:outline-none focus:border-indigo-500 disabled:opacity-50 text-white"
                  />
                  <button 
                    onClick={handleAskQuestion}
                    disabled={!activeDocId || isAsking || isProcessingAI || !question.trim()}
                    className="px-6 py-3 rounded-lg bg-indigo-500 hover:bg-indigo-400 font-medium text-white disabled:opacity-50 transition-colors"
                  >
                    Ask
                  </button>
                </div>

              </div>
            </div>
          </div>
        </div>
      </main>
    );
  }