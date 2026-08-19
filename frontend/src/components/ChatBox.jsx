import React, { useRef, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import { Send, BookOpen, Bot, User, ArrowRight } from 'lucide-react';

export default function ChatBox({
  messages,
  input,
  setInput,
  handleSubmit,
  isLoading,
  mode,
  suggestions,
  onViewSources
}) {
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  return (
    <div className="flex-1 flex flex-col h-full overflow-hidden bg-slate-50/50">
      
      {/* Messages Scroll Area */}
      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`flex items-start gap-3.5 max-w-3xl ${
              msg.role === 'user' ? 'ml-auto flex-row-reverse' : 'mr-auto'
            }`}
          >
            <div
              className={`w-8 h-8 rounded-xl flex items-center justify-center shrink-0 shadow-xs ${
                msg.role === 'user'
                  ? 'bg-slate-900 text-white'
                  : mode === 'clinical' ? 'bg-sky-600 text-white' : 'bg-emerald-600 text-white'
              }`}
            >
              {msg.role === 'user' ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
            </div>

            <div className="space-y-2 flex-1">
              <div
                className={`p-4 rounded-2xl text-sm leading-relaxed ${
                  msg.role === 'user'
                    ? 'bg-slate-900 text-white rounded-tr-none'
                    : 'bg-white border border-slate-200/80 text-slate-800 rounded-tl-none shadow-xs'
                }`}
              >
                <ReactMarkdown className="prose prose-sm max-w-none prose-slate">
                  {msg.content}
                </ReactMarkdown>
              </div>

              {/* Citations Badge Button */}
              {msg.role === 'assistant' && msg.citations && msg.citations.length > 0 && (
                <button
                  onClick={() => onViewSources(msg.citations)}
                  className="flex items-center gap-1.5 text-xs font-semibold text-sky-700 bg-sky-50 border border-sky-200 px-3 py-1 rounded-lg hover:bg-sky-100 transition-colors shadow-2xs"
                >
                  <BookOpen className="w-3.5 h-3.5 text-sky-600" />
                  <span>View {msg.citations.length} Clinical Citations</span>
                </button>
              )}
            </div>
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>

      {/* Suggested Prompt Chips */}
      {messages.length === 1 && (
        <div className="px-6 pb-2">
          <div className="text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-2">Suggested Inquiries</div>
          <div className="flex flex-wrap gap-2">
            {suggestions.map((s, idx) => (
              <button
                key={idx}
                onClick={(e) => handleSubmit(e, s.text)}
                className="text-xs bg-white border border-slate-200/90 text-slate-700 px-3 py-1.5 rounded-xl hover:border-sky-500 hover:text-sky-700 hover:shadow-xs transition-all flex items-center gap-1.5"
              >
                <span>{s.label}</span>
                <ArrowRight className="w-3 h-3 text-slate-400" />
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Input Box */}
      <div className="p-4 bg-white border-t border-slate-200">
        <form onSubmit={handleSubmit} className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={isLoading}
            placeholder={
              mode === 'clinical'
                ? "Ask a clinical question (e.g. dosing, progression, stabilizing active vitiligo)..."
                : "Ask about sun protection, psychological well-being, or daily care..."
            }
            className="flex-1 px-4 py-3 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 transition-all placeholder:text-slate-400"
          />
          <button
            type="submit"
            disabled={isLoading || !input.trim()}
            className="px-5 py-3 bg-slate-900 hover:bg-slate-800 disabled:opacity-50 text-white rounded-xl font-medium text-sm transition-all flex items-center gap-1.5 shadow-xs"
          >
            <Send className="w-4 h-4" />
          </button>
        </form>
      </div>

    </div>
  );
}