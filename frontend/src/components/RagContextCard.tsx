import React from 'react';
import { BookOpen, Sparkles } from 'lucide-react';
import { RetrievedChunk } from '../types';

interface RagContextCardProps {
  chunks: RetrievedChunk[];
}

const categoryBadgeColors: Record<string, string> = {
  investor: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  technical: 'bg-indigo-50 text-indigo-700 border-indigo-200',
  user: 'bg-amber-50 text-amber-700 border-amber-200',
  general: 'bg-slate-100 text-slate-700 border-slate-200',
};

export const RagContextCard: React.FC<RagContextCardProps> = ({ chunks }) => {
  if (!chunks || chunks.length === 0) return null;

  return (
    <div className="bg-white border border-slate-200 rounded-xl p-5 mb-6 shadow-sm">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center space-x-2">
          <div className="p-1.5 bg-blue-50 rounded-lg border border-blue-100">
            <BookOpen className="w-4 h-4 text-blue-600" />
          </div>
          <div>
            <h2 className="text-sm font-bold text-slate-900 flex items-center gap-1.5">
              <span>RAG Knowledge Context Retrieved</span>
              <Sparkles className="w-3.5 h-3.5 text-blue-500" />
            </h2>
            <p className="text-xs text-slate-500">
              Top {chunks.length} domain benchmarks injected into specialist agent prompts
            </p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        {chunks.map((chunk) => {
          const badgeClass =
            categoryBadgeColors[chunk.category] || categoryBadgeColors.general;
          const matchPct = Math.min(99, Math.max(1, Math.round(chunk.score * 100)));
          return (
            <div
              key={chunk.doc_id}
              className="border border-slate-200 rounded-lg p-3.5 bg-slate-50/60 flex flex-col justify-between"
            >
              <div>
                <div className="flex items-center justify-between gap-2 mb-1.5">
                  <span
                    className={`text-[10px] font-semibold uppercase tracking-wider px-2 py-0.5 rounded-full border ${badgeClass}`}
                  >
                    {chunk.category}
                  </span>
                  <span className="text-[11px] font-mono text-slate-500">
                    score {matchPct}%
                  </span>
                </div>
                <h3 className="text-xs font-bold text-slate-800 mb-1">
                  {chunk.title}
                </h3>
                <p className="text-xs text-slate-600 leading-relaxed line-clamp-4">
                  {chunk.snippet}
                </p>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
