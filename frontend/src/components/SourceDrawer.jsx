import React from 'react';
import { X, FileText, Bookmark } from 'lucide-react';

export default function SourceDrawer({ activeSources, onClose }) {
  if (!activeSources) return null;

  return (
    <div className="fixed inset-0 z-50 flex justify-end bg-slate-900/30 backdrop-blur-xs transition-opacity">
      <div className="w-full max-w-md bg-white h-full shadow-2xl flex flex-col border-l border-slate-200 animate-slideLeft">
        
        {/* Header */}
        <div className="p-4 border-b border-slate-200 flex items-center justify-between bg-slate-50/50">
          <div className="flex items-center gap-2">
            <Bookmark className="w-4 h-4 text-sky-600" />
            <h3 className="font-bold text-sm text-slate-800">Retrieved Evidence Documents</h3>
          </div>
          <button 
            onClick={onClose}
            className="p-1 rounded-lg hover:bg-slate-200 text-slate-500 transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Content List */}
        <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-slate-50/30">
          {activeSources.map((source, idx) => (
            <div key={idx} className="bg-white p-4 rounded-xl border border-slate-200 shadow-2xs space-y-2">
              <div className="flex items-center justify-between gap-2">
                <span className="flex items-center gap-1.5 text-xs font-bold text-sky-700 truncate">
                  <FileText className="w-3.5 h-3.5 shrink-0" />
                  {source.source}
                </span>
                <span className="text-[10px] font-bold bg-slate-100 text-slate-600 px-2 py-0.5 rounded-md shrink-0">
                  Page {source.page}
                </span>
              </div>
              <p className="text-xs text-slate-600 leading-relaxed bg-slate-50/60 p-2.5 rounded-lg border border-slate-100">
                "{source.text}"
              </p>
            </div>
          ))}
        </div>

      </div>
    </div>
  );
}