import React from 'react';
import type { BacktestOverallResponse } from '../types';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, Cell } from 'recharts';
import { Award, Zap } from 'lucide-react';

interface BacktestPanelProps {
  data: BacktestOverallResponse | null;
}

export const BacktestPanel: React.FC<BacktestPanelProps> = ({ data }) => {
  if (!data) return null;

  const { overall, by_product } = data;

  const chartData = Object.entries(by_product).map(([prod, m]) => ({
    name: prod.replace(/ (1L|1kg|5kg|500g|1.5L|2kg|250g|100s|12-pack|2L)/g, ''),
    fullName: prod,
    improvement: m.improvement_pct,
    mae_lstm: m.mae_lstm,
    mae_naive: m.mae_naive
  })).sort((a, b) => b.improvement - a.improvement);

  return (
    <div className="glass-card rounded-2xl p-5 sm:p-6 border border-slate-800 shadow-xl space-y-5">
      
      {/* Top Banner Headline */}
      <div className="bg-gradient-to-r from-emerald-950/60 via-slate-900 to-slate-900 border border-emerald-500/30 rounded-xl p-4 sm:p-5 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div className="flex items-center gap-3.5">
          <div className="p-3 bg-emerald-500/20 text-emerald-400 rounded-xl border border-emerald-500/30">
            <Award className="w-6 h-6" />
          </div>
          <div>
            <span className="text-xs font-semibold text-emerald-400 uppercase tracking-wider">Walk-Forward Backtest Verified</span>
            <h3 className="text-lg sm:text-xl font-bold text-white mt-0.5">
              +{overall.improvement_pct}% More Accurate Than Last-Week-Same-Day Guessing
            </h3>
            <p className="text-xs text-slate-400 mt-1">
              Evaluated over 60-day out-of-sample walk-forward test period across all 15 SKUs.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-4 text-xs font-mono bg-slate-950/80 px-4 py-2.5 rounded-lg border border-slate-800 self-stretch sm:self-auto justify-around">
          <div>
            <span className="text-slate-500 block text-[10px]">LSTM MAE</span>
            <span className="text-emerald-400 font-bold text-sm">{overall.mae_lstm}</span>
          </div>
          <div className="h-6 w-px bg-slate-800"></div>
          <div>
            <span className="text-slate-500 block text-[10px]">Naive (t-7) MAE</span>
            <span className="text-slate-400 font-bold text-sm">{overall.mae_naive}</span>
          </div>
        </div>
      </div>

      {/* Bar Chart breakdown per product */}
      <div>
        <div className="flex items-center justify-between mb-3">
          <h4 className="text-sm font-semibold text-slate-200 flex items-center gap-2">
            <Zap className="w-4 h-4 text-emerald-400" /> % MAE Improvement over Naive per Product
          </h4>
          <span className="text-xs text-slate-400">Higher is better</span>
        </div>

        <div className="h-[220px] w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 25 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.4} />
              <XAxis
                dataKey="name"
                stroke="#64748b"
                fontSize={10}
                interval={0}
                angle={-25}
                textAnchor="end"
              />
              <YAxis stroke="#64748b" fontSize={11} unit="%" />
              <Tooltip
                content={({ active, payload }) => {
                  if (active && payload && payload.length) {
                    const d = payload[0].payload;
                    return (
                      <div className="bg-slate-900 border border-slate-700 p-2.5 rounded-lg shadow-lg text-xs space-y-1">
                        <p className="font-bold text-white">{d.fullName}</p>
                        <p className="text-emerald-400 font-mono">Accuracy Gain: +{d.improvement}%</p>
                        <p className="text-slate-400 font-mono text-[11px]">LSTM MAE: {d.mae_lstm} vs Naive: {d.mae_naive}</p>
                      </div>
                    );
                  }
                  return null;
                }}
              />
              <Bar dataKey="improvement" radius={[4, 4, 0, 0]}>
                {chartData.map((entry, index) => (
                  <Cell
                    key={`cell-${index}`}
                    fill={entry.improvement > 25 ? '#10b981' : '#059669'}
                  />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

    </div>
  );
};
