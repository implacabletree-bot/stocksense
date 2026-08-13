import React from 'react';
import { ShoppingBag, Brain, Sparkles, Upload, RefreshCw, BookOpen } from 'lucide-react';

interface HeaderProps {
  onOpenUpload: () => void;
  onRetrain: () => void;
  isRetraining: boolean;
  overallImprovement: number | null;
}

export const Header: React.FC<HeaderProps> = ({
  onOpenUpload,
  onRetrain,
  isRetraining,
  overallImprovement
}) => {
  return (
    <header className="border-b border-slate-800 bg-slate-950/80 backdrop-blur-md sticky top-0 z-30">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          
          {/* Brand & Citation */}
          <div className="flex items-start space-x-3">
            <div className="p-2.5 bg-gradient-to-tr from-emerald-600 to-teal-500 rounded-xl shadow-lg shadow-emerald-900/30 text-white">
              <ShoppingBag className="w-6 h-6" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-xl font-bold tracking-tight text-white">StockSense</h1>
                <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                  <Sparkles className="w-3 h-3" /> Shared-LSTM AI
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-1 max-w-2xl leading-relaxed">
                Smart restocking plans for small shopkeepers powered by a single neural network learning cross-product demand dynamics. Inspired by <a href="https://arxiv.org/abs/2008.08522" target="_blank" rel="noreferrer" className="text-emerald-400 hover:underline font-medium inline-flex items-center gap-0.5">Gołąbek, Senge & Neumann (2020) <BookOpen className="w-3 h-3" /></a>.
              </p>
            </div>
          </div>

          {/* Controls & Performance Badge */}
          <div className="flex items-center gap-3 self-end md:self-auto">
            {overallImprovement !== null && (
              <div className="hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-lg bg-slate-900/90 border border-slate-800 text-xs">
                <Brain className="w-4 h-4 text-emerald-400" />
                <span className="text-slate-400">LSTM vs Naive:</span>
                <span className="font-bold text-emerald-400">+{overallImprovement}% MAE</span>
              </div>
            )}

            <button
              onClick={onOpenUpload}
              className="inline-flex items-center gap-2 px-3.5 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-sm font-medium border border-slate-700 transition shadow-sm"
            >
              <Upload className="w-4 h-4 text-slate-400" />
              <span>Upload CSV</span>
            </button>

            <button
              onClick={onRetrain}
              disabled={isRetraining}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-sm font-medium shadow-lg shadow-emerald-900/40 transition disabled:opacity-50"
            >
              <RefreshCw className={`w-4 h-4 ${isRetraining ? 'animate-spin' : ''}`} />
              <span>{isRetraining ? 'Training...' : 'Retrain Model'}</span>
            </button>
          </div>

        </div>
      </div>
    </header>
  );
};
