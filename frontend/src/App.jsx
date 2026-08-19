import React, { useState } from 'react';
import Header from './components/Header';
import ChatBox from './components/ChatBox';
import SourceDrawer from './components/SourceDrawer';
import Dashboard from './components/Dashboard';
import { fetchChatStream } from './Services/api';

const SUGGESTIONS = [
  { label: "Topical First-Line", text: "What is the recommended first-line treatment for facial vitiligo according to guidelines?" },
  { label: "Opzelura Protocol", text: "What is the dosing and safety profile for Ruxolitinib 1.5% cream?" },
  { label: "Active Disease", text: "What are the stabilization strategies for active, rapidly progressive vitiligo?" }
];

export default function App() {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: 'Welcome! I am your AI clinical decision support assistant specialized in vitiligo protocols, epidemiology, and therapeutics. You can ask queries in English or Arabic.',
      citations: []
    }
  ]);
  const [input, setInput] = useState('');
  const [mode, setMode] = useState('clinical');
  const [isLoading, setIsLoading] = useState(false);
  const [activeSources, setActiveSources] = useState(null);

  const handleSubmit = async (e, textOverride = null) => {
    if (e) e.preventDefault();
    const queryText = textOverride || input;
    if (!queryText.trim() || isLoading) return;

    setMessages((prev) => [
      ...prev,
      { role: 'user', content: queryText },
      { role: 'assistant', content: '', citations: [] }
    ]);
    setInput('');
    setIsLoading(true);

    await fetchChatStream(
      queryText,
      mode,
      (token) => {
        setMessages((prev) => {
          const updated = [...prev];
          const last = updated[updated.length - 1];
          if (last && last.role === 'assistant') last.content += token;
          return updated;
        });
      },
      (citations) => {
        setMessages((prev) => {
          const updated = [...prev];
          const last = updated[updated.length - 1];
          if (last && last.role === 'assistant') last.citations = citations;
          return updated;
        });
      },
      (err) => {
        console.error(err);
        setMessages((prev) => {
          const updated = [...prev];
          const last = updated[updated.length - 1];
          if (last && last.role === 'assistant') {
            last.content = 'An error occurred while communicating with the backend gateway.';
          }
          return updated;
        });
      }
    );

    setIsLoading(false);
  };

  return (
    <div className="flex flex-col h-screen w-screen bg-slate-100 text-slate-800 overflow-hidden">
      {/* Header */}
      <Header mode={mode} setMode={setMode} />

      {/* Main Split Grid (Dashboard on Left | Chat on Right) */}
      <main className="flex-1 grid grid-cols-1 lg:grid-cols-12 gap-0 overflow-hidden bg-white border-t border-slate-200">
        
        {/* Left Side: Clinical Intelligence Dashboard (7 cols) */}
        <section className="lg:col-span-7 flex flex-col h-full overflow-y-auto border-r border-slate-200">
          <Dashboard />
        </section>

        {/* Right Side: AI Consultation & Chat (5 cols) */}
        <section className="lg:col-span-5 flex flex-col h-full overflow-hidden bg-slate-50/40">
          <ChatBox
            messages={messages}
            input={input}
            setInput={setInput}
            handleSubmit={handleSubmit}
            isLoading={isLoading}
            mode={mode}
            suggestions={SUGGESTIONS}
            onViewSources={(sources) => setActiveSources(sources)}
          />
        </section>

      </main>

      {/* Citations Drawer */}
      <SourceDrawer 
        activeSources={activeSources} 
        onClose={() => setActiveSources(null)} 
      />
    </div>
  );
}
