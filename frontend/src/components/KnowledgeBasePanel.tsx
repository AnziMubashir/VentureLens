import React, { useEffect, useState } from 'react';
import { BookOpen, ChevronDown, ChevronUp, Plus } from 'lucide-react';
import { addKnowledgeDoc, fetchKnowledgeDocs } from '../api';
import { KnowledgeDocument } from '../types';

export const KnowledgeBasePanel: React.FC = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [docs, setDocs] = useState<KnowledgeDocument[]>([]);
  const [title, setTitle] = useState('');
  const [category, setCategory] = useState<'investor' | 'technical' | 'user' | 'general'>('general');
  const [content, setContent] = useState('');
  const [isAdding, setIsAdding] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (isOpen && docs.length === 0) {
      fetchKnowledgeDocs()
        .then(setDocs)
        .catch(() => setError('Could not load knowledge base documents.'));
    }
  }, [isOpen, docs.length]);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim() || !content.trim()) return;
    setIsAdding(true);
    setError(null);
    try {
      const created = await addKnowledgeDoc({ title, category, content });
      setDocs((prev) => [...prev, created]);
      setTitle('');
      setContent('');
    } catch (err: any) {
      setError(err.message || 'Failed to add document');
    } finally {
      setIsAdding(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto px-4 sm:px-6 pb-8">
      <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden">
        <button
          type="button"
          onClick={() => setIsOpen((v) => !v)}
          className="w-full px-5 py-3.5 flex items-center justify-between text-left hover:bg-slate-50 transition-colors"
        >
          <div className="flex items-center space-x-2.5">
            <BookOpen className="w-4 h-4 text-blue-600" />
            <div>
              <span className="text-sm font-semibold text-slate-800">
                RAG Knowledge Base
              </span>
              <span className="ml-2 text-xs text-slate-500">
                ({docs.length > 0 ? `${docs.length} indexed docs` : 'View or add custom context'})
              </span>
            </div>
          </div>
          {isOpen ? (
            <ChevronUp className="w-4 h-4 text-slate-400" />
          ) : (
            <ChevronDown className="w-4 h-4 text-slate-400" />
          )}
        </button>

        {isOpen && (
          <div className="border-t border-slate-200 p-5 space-y-5 bg-slate-50/50">
            {error && (
              <div className="text-xs text-red-700 bg-red-50 border border-red-200 rounded-lg px-3 py-2">
                {error}
              </div>
            )}

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 max-h-56 overflow-y-auto pr-1">
              {docs.map((doc) => (
                <div
                  key={doc.id}
                  className="bg-white border border-slate-200 rounded-lg p-3 text-xs"
                >
                  <div className="flex items-center justify-between gap-2 mb-1">
                    <span className="font-semibold text-slate-800 truncate">
                      {doc.title}
                    </span>
                    <span className="text-[10px] uppercase font-mono px-1.5 py-0.5 rounded bg-slate-100 text-slate-600 flex-shrink-0">
                      {doc.category}
                    </span>
                  </div>
                  <p className="text-slate-500 line-clamp-2">{doc.content}</p>
                </div>
              ))}
            </div>

            <form onSubmit={handleAdd} className="bg-white border border-slate-200 rounded-lg p-4 space-y-3">
              <div className="text-xs font-semibold text-slate-700 flex items-center gap-1.5">
                <Plus className="w-3.5 h-3.5 text-blue-600" />
                <span>Add Custom Reference Document (Optional)</span>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
                <input
                  type="text"
                  placeholder="Document title (e.g., EdTech Pricing Notes)"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  className="sm:col-span-2 text-xs px-3 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  required
                  minLength={3}
                />
                <select
                  value={category}
                  onChange={(e) => setCategory(e.target.value as any)}
                  className="text-xs px-3 py-2 border border-slate-300 rounded-lg bg-white focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="general">General</option>
                  <option value="investor">Investor</option>
                  <option value="technical">Technical</option>
                  <option value="user">User / UX</option>
                </select>
              </div>
              <textarea
                rows={2}
                placeholder="Paste market research, constraints, or domain benchmarks (min 15 chars)..."
                value={content}
                onChange={(e) => setContent(e.target.value)}
                className="w-full text-xs px-3 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                required
                minLength={15}
              />
              <div className="flex justify-end">
                <button
                  type="submit"
                  disabled={isAdding}
                  className="text-xs font-semibold px-3.5 py-1.5 bg-slate-900 hover:bg-slate-800 text-white rounded-lg disabled:opacity-50 transition-colors"
                >
                  {isAdding ? 'Indexing...' : 'Add to Knowledge Base'}
                </button>
              </div>
            </form>
          </div>
        )}
      </div>
    </div>
  );
};
