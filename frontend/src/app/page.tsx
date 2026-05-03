"use client";

import { useState, useRef, useEffect } from 'react';

type Message = {
  role: 'user' | 'ai';
  content: string;
};

export default function Home() {
  const [isUploaded, setIsUploaded] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputText, setInputText] = useState("");
  const [isGenerating, setIsGenerating] = useState(false);
  
  const fileInputRef = useRef<HTMLInputElement>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleUpload = async (file: File) => {
    setIsUploading(true);
    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch("http://localhost:8000/upload-pdf", {
        method: "POST",
        body: formData,
      });
      
      if (!res.ok) throw new Error("Upload failed");
      
      setIsUploaded(true);
      setMessages([{ role: 'ai', content: 'PDF processed successfully! Ask me anything about it.' }]);
    } catch (error) {
      alert("Error uploading file. Make sure backend is running.");
      console.error(error);
    } finally {
      setIsUploading(false);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      handleUpload(e.target.files[0]);
    }
  };

  const handleAsk = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputText.trim() || isGenerating) return;

    const userQ = inputText.trim();
    setInputText("");
    setMessages(prev => [...prev, { role: 'user', content: userQ }]);
    setIsGenerating(true);

    try {
      const res = await fetch("http://localhost:8000/ask", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ question: userQ }),
      });
      
      if (!res.ok) throw new Error("Failed to get answer");
      
      const data = await res.json();
      setMessages(prev => [...prev, { role: 'ai', content: data.answer }]);
    } catch (error) {
      setMessages(prev => [...prev, { role: 'ai', content: 'Sorry, I encountered an error while trying to answer that.' }]);
    } finally {
      setIsGenerating(false);
    }
  };

  return (
    <main className="app-container">
      <h1>Document Chat</h1>
      
      {!isUploaded ? (
        <section className="upload-section">
          <div className="dropzone">
            <div className="upload-icon">📄</div>
            <h2>Upload your PDF</h2>
            <p style={{ color: 'var(--text-muted)', margin: '1rem 0' }}>
              Drag and drop or click to select a file
            </p>
            <input 
              type="file" 
              accept=".pdf" 
              className="file-input" 
              ref={fileInputRef}
              onChange={handleFileChange}
            />
            <button 
              className="upload-btn"
              onClick={() => fileInputRef.current?.click()}
              disabled={isUploading}
            >
              {isUploading ? "Processing..." : "Select File"}
            </button>
            {isUploading && (
              <div style={{ marginTop: '1rem' }}>
                <span className="loader" style={{ width: '15px', height: '15px', borderTopColor: 'var(--primary)' }}></span>
              </div>
            )}
          </div>
        </section>
      ) : (
        <section className="chat-section">
          <div className="messages">
            {messages.map((msg, idx) => (
              <div key={idx} className={`message ${msg.role}`}>
                {msg.content}
              </div>
            ))}
            {isGenerating && (
              <div className="message ai">
                <span className="loader"></span>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>
          
          <form className="input-area" onSubmit={handleAsk}>
            <input 
              type="text" 
              className="chat-input"
              placeholder="Ask a question about your PDF..."
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              disabled={isGenerating}
            />
            <button type="submit" className="send-btn" disabled={!inputText.trim() || isGenerating}>
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z" />
              </svg>
            </button>
          </form>
        </section>
      )}
    </main>
  );
}
