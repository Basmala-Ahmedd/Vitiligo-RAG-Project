import React from 'react';
import { Sparkles, Stethoscope, HeartHandshake } from 'lucide-react';

export default function Header({ mode, setMode }) {
  return (
    <header className="px-6 py-3 border-b border-slate-200 flex items-center justify-between bg-white sticky top-0 z-10 shrink-0">
      {/* Brand Title */}
      <div className="flex items-center space-x-3">
        <div className="w-9 h-9 rounded-xl bg-sky-500/10 text-sky-600 flex items-center justify-center font-bold shadow-xs">
          <Sparkles className="w-5 h-5 text-sky-600" />
        </div>
        <div>
          <h1 className="font-bold text-base text-slate-900 leading-tight">Vitiligo Clinical Decision Support</h1>
          <p className="text-[11px] font-medium text-slate-400">Multimodal RAG & Epidemiological Intelligence</p>
        </div>
      </div>

      {/* Mode Switcher */}
      <div className="flex bg-slate-100 p-1 rounded-xl border border-slate-200">
        <button
          onClick={() => setMode('clinical')}
          className={`flex items-center px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
            mode === 'clinical' 
              ? 'bg-white text-slate-900 shadow-xs' 
              : 'text-slate-500 hover:text-slate-700'
          }`}
        >
          <Stethoscope className="w-3.5 h-3.5 text-sky-600 mr-1.5" />
          <span>Clinical Mode</span>
        </button>
        <button
          onClick={() => setMode('patient')}
          className={`flex items-center px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
            mode === 'patient' 
              ? 'bg-white text-emerald-700 shadow-xs' 
              : 'text-slate-500 hover:text-slate-700'
          }`}
        >
          <HeartHandshake className="w-3.5 h-3.5 text-emerald-600 mr-1.5" />
          <span>Patient Mode</span>
        </button>
      </div>
    </header>
  );
}