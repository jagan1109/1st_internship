import React, { useState, useRef, useEffect } from 'react';

function App() {
  const [activeTab, setActiveTab] = useState("chat");
  const [messages, setMessages] = useState([
    { text: "Hello! I am your PESU HR Assistant. Ask me anything about onboarding, department rules, or requirements.", isBot: true }
  ]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  // Dashboard states for your MongoDB data
  const [employees, setEmployees] = useState([]);
  const [candidates, setCandidates] = useState([]);
  const [dbLoading, setDbLoading] = useState(false);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    if (activeTab === "chat") scrollToBottom();
  }, [messages, activeTab]);

  // Fetch from MongoDB when the user clicks the dashboard tab
  useEffect(() => {
    if (activeTab === "dashboard") {
      fetchDashboardData();
    }
  }, [activeTab]);

  const fetchDashboardData = async () => {
    setDbLoading(true);
    try {
      const empRes = await fetch("http://127.0.0.1:8000/api/employees");
      if (empRes.ok) setEmployees(await empRes.json());
      
      const candRes = await fetch("http://127.0.0.1:8000/api/candidates");
      if (candRes.ok) setCandidates(await candRes.json());
    } catch (error) {
      console.error("Database fetch error:", error);
    } finally {
      setDbLoading(false);
    }
  };

  const handleSend = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMessage = input;
    setMessages((prev) => [...prev, { text: userMessage, isBot: false }]);
    setInput("");
    setIsLoading(true);

    try {
      const response = await fetch("http://127.0.0.1:8000/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: userMessage }),
      });

      if (!response.ok) throw new Error("Network response was not ok");
      const data = await response.json();
      setMessages((prev) => [...prev, { text: data.reply, isBot: true }]);
    } catch (error) {
      setMessages((prev) => [...prev, { text: "Server connection error.", isBot: true }]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div style={{ fontFamily: 'Segoe UI, sans-serif', backgroundColor: '#f3f4f6', height: '100vh', display: 'flex', justifyContent: 'center', alignItems: 'center', margin: 0 }}>
      <div style={{ width: '700px', height: '600px', backgroundColor: 'white', borderRadius: '12px', boxShadow: '0 4px 20px rgba(0,0,0,0.1)', display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
        
        {/* Header with Navigation Tabs */}
        <div style={{ backgroundColor: '#0076f7', color: 'white', display: 'flex', flexDirection: 'column' }}>
          <div style={{ padding: '20px', textAlign: 'center', fontWeight: 'bold', fontSize: '1.2rem' }}>
            PESU AI HR Portal
          </div>
          <div style={{ display: 'flex', cursor: 'pointer' }}>
            <div 
              onClick={() => setActiveTab("chat")} 
              style={{ flex: 1, padding: '12px', textAlign: 'center', backgroundColor: activeTab === "chat" ? '#005bb5' : 'transparent', fontWeight: 'bold' }}
            >
              AI Assistant
            </div>
            <div 
              onClick={() => setActiveTab("dashboard")} 
              style={{ flex: 1, padding: '12px', textAlign: 'center', backgroundColor: activeTab === "dashboard" ? '#005bb5' : 'transparent', fontWeight: 'bold' }}
            >
              Database Dashboard
            </div>
          </div>
        </div>

        {/* Tab 1: Chat Window */}
        {activeTab === "chat" && (
          <>
            <div style={{ flex: 1, padding: '20px', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '12px' }}>
              {messages.map((msg, index) => (
                <div key={index} style={{ maxWidth: '75%', padding: '12px 16px', borderRadius: '16px', fontSize: '0.95rem', lineHeight: '1.4', alignSelf: msg.isBot ? 'flex-start' : 'flex-end', backgroundColor: msg.isBot ? '#f0f0f0' : '#0076f7', color: msg.isBot ? '#333' : 'white', borderBottomLeftRadius: msg.isBot ? '4px' : '16px', borderBottomRightRadius: msg.isBot ? '16px' : '4px' }}>
                  {msg.text}
                </div>
              ))}
              {isLoading && (
                <div style={{ alignSelf: 'flex-start', backgroundColor: '#f0f0f0', color: '#666', padding: '12px 16px', borderRadius: '16px', fontSize: '0.95rem', fontStyle: 'italic' }}>
                  AI is typing...
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
            <form onSubmit={handleSend} style={{ display: 'flex', borderTop: '1px solid #e5e7eb', padding: '10px' }}>
              <input type="text" value={input} onChange={(e) => setInput(e.target.value)} placeholder="Ask about guidelines, RAM specs, or orientations..." style={{ flex: 1, padding: '12px', border: '1px solid #d1d5db', borderRadius: '8px', outline: 'none', fontSize: '0.95rem', color: 'black' }} />
              <button type="submit" style={{ marginLeft: '10px', backgroundColor: '#0076f7', color: 'white', border: 'none', padding: '0 20px', borderRadius: '8px', cursor: 'pointer', fontWeight: 'bold' }}>Send</button>
            </form>
          </>
        )}

        {/* Tab 2: Dashboard Window */}
        {activeTab === "dashboard" && (
          <div style={{ flex: 1, padding: '20px', overflowY: 'auto' }}>
            <h2 style={{ marginTop: 0, color: '#333' }}>HR Database Viewer</h2>
            <p style={{ color: '#666', fontSize: '0.9rem', marginBottom: '20px' }}>Pulling live data from MongoDB Atlas...</p>
            
            {dbLoading ? (
              <p>Loading records...</p>
            ) : (
              <>
                <h3 style={{ color: '#0076f7', borderBottom: '2px solid #eee', paddingBottom: '5px' }}>Employees ({employees.length})</h3>
                {employees.length === 0 ? <p style={{color: 'gray'}}>No employees in database.</p> : (
                  <table style={{ width: '100%', borderCollapse: 'collapse', marginBottom: '20px', fontSize: '0.9rem', color: '#333' }}>
                    <thead>
                      <tr style={{ backgroundColor: '#f9fafb', textAlign: 'left' }}>
                        <th style={{ padding: '8px', borderBottom: '1px solid #e5e7eb' }}>Name</th>
                        <th style={{ padding: '8px', borderBottom: '1px solid #e5e7eb' }}>Email</th>
                        <th style={{ padding: '8px', borderBottom: '1px solid #e5e7eb' }}>Department</th>
                      </tr>
                    </thead>
                    <tbody>
                      {employees.map((emp, i) => (
                         <tr key={i}>
                           <td style={{ padding: '8px', borderBottom: '1px solid #e5e7eb' }}>{emp.name}</td>
                           <td style={{ padding: '8px', borderBottom: '1px solid #e5e7eb' }}>{emp.email}</td>
                           <td style={{ padding: '8px', borderBottom: '1px solid #e5e7eb' }}>{emp.department}</td>
                         </tr>
                      ))}
                    </tbody>
                  </table>
                )}

                <h3 style={{ color: '#0076f7', borderBottom: '2px solid #eee', paddingBottom: '5px' }}>Candidates ({candidates.length})</h3>
                {candidates.length === 0 ? <p style={{color: 'gray'}}>No candidates in database.</p> : (
                  <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.9rem', color: '#333' }}>
                    <thead>
                      <tr style={{ backgroundColor: '#f9fafb', textAlign: 'left' }}>
                        <th style={{ padding: '8px', borderBottom: '1px solid #e5e7eb' }}>Name</th>
                        <th style={{ padding: '8px', borderBottom: '1px solid #e5e7eb' }}>Email</th>
                        <th style={{ padding: '8px', borderBottom: '1px solid #e5e7eb' }}>Role Applied</th>
                      </tr>
                    </thead>
                    <tbody>
                      {candidates.map((cand, i) => (
                         <tr key={i}>
                           <td style={{ padding: '8px', borderBottom: '1px solid #e5e7eb' }}>{cand.name}</td>
                           <td style={{ padding: '8px', borderBottom: '1px solid #e5e7eb' }}>{cand.email}</td>
                           <td style={{ padding: '8px', borderBottom: '1px solid #e5e7eb' }}>{cand.role_applied}</td>
                         </tr>
                      ))}
                    </tbody>
                  </table>
                )}
              </>
            )}
          </div>
        )}

      </div>
    </div>
  );
}

export default App;