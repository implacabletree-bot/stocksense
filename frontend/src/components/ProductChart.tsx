import React from 'react';
import type { ProductDetailResponse } from '../types';
import {
  ResponsiveContainer,
  ComposedChart,
  Line,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Legend
} from 'recharts';
import { Calendar, Package, AlertCircle, TrendingUp, ShieldCheck } from 'lucide-react';

interface ProductChartProps {
  data: ProductDetailResponse | null;
  loading: boolean;
}

export const ProductChart: React.FC<ProductChartProps> = ({ data, loading }) => {
  if (loading) {
    return (
      <div className="glass-card rounded-2xl p-8 border border-slate-800 flex items-center justify-center min-h-[400px]">
        <div className="flex flex-col items-center space-y-3">
          <div className="w-8 h-8 border-4 border-emerald-500 border-t-transparent rounded-full animate-spin"></div>
          <p className="text-sm text-slate-400">Loading forecast data & historical series...</p>
        </div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="glass-card rounded-2xl p-8 border border-slate-800 flex items-center justify-center min-h-[400px] text-slate-500">
        Select a product from the inventory table to view demand history & 7-day forecast.
      </div>
    );
  }

  const { product, stock_plan, chart_data, metrics } = data;

  // Custom tooltip for Recharts
  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      const actualPt = payload.find((p: any) => p.dataKey === 'actual');
      const forecastPt = payload.find((p: any) => p.dataKey === 'forecast');
      const upperPt = payload.find((p: any) => p.dataKey === 'upper_bound');
      const lowerPt = payload.find((p: any) => p.dataKey === 'lower_bound');

      return (
        <div className="bg-slate-900 border border-slate-700 p-3 rounded-lg shadow-xl text-xs space-y-1">
          <p className="font-semibold text-slate-300 border-b border-slate-800 pb-1">{label}</p>
          {actualPt && actualPt.value !== null && (
            <p className="text-sky-400 font-mono">Actual Sales: <span className="font-bold">{actualPt.value}</span> units</p>
          )}
          {forecastPt && forecastPt.value !== null && (
            <p className="text-emerald-400 font-mono">Forecast: <span className="font-bold">{forecastPt.value}</span> units</p>
          )}
          {upperPt && lowerPt && (
            <p className="text-slate-400 font-mono text-[11px]">
              95% Conf Band: [{lowerPt.value} - {upperPt.value}]
            </p>
          )}
        </div>
      );
    }
    return null;
  };

  return (
    <div className="glass-card rounded-2xl p-5 sm:p-6 border border-slate-800 shadow-xl space-y-6">
      
      {/* Header Info */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800 pb-4">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-xl font-bold text-white">{product}</h2>
            <span className={`px-2.5 py-0.5 rounded text-xs font-bold ${
              stock_plan.risk_level === 'HIGH' ? 'bg-red-500/20 text-red-400 border border-red-500/30' :
              stock_plan.risk_level === 'MEDIUM' ? 'bg-amber-500/20 text-amber-400 border border-amber-500/30' :
              'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
            }`}>
              {stock_plan.risk_level} RISK ({stock_plan.days_of_stock_left}d Left)
            </span>
          </div>
          <p className="text-xs text-slate-400 mt-0.5">
            Historical 45-day sales timeline + 7-day PyTorch autoregressive forecast horizon with 95% service confidence band.
          </p>
        </div>

        {/* Accuracy badge for this product */}
        <div className="flex items-center gap-3 bg-slate-900/90 px-3.5 py-2 rounded-xl border border-slate-800 self-start sm:self-auto text-xs">
          <TrendingUp className="w-4 h-4 text-emerald-400" />
          <div>
            <span className="text-slate-400 block text-[10px]">Model Accuracy vs Naive</span>
            <span className="font-bold text-emerald-400">+{metrics.improvement_pct}% Improvement</span>
            <span className="text-slate-500 text-[10px] ml-1">(MAE: {metrics.mae_lstm} vs {metrics.mae_naive})</span>
          </div>
        </div>
      </div>

      {/* Stock Plan Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <div className="bg-slate-900/80 p-3.5 rounded-xl border border-slate-800">
          <span className="text-xs text-slate-400 flex items-center gap-1.5">
            <Package className="w-3.5 h-3.5 text-sky-400" /> On-Hand Stock
          </span>
          <p className="text-xl font-bold font-mono text-white mt-1">{stock_plan.current_stock}</p>
        </div>

        <div className="bg-slate-900/80 p-3.5 rounded-xl border border-slate-800">
          <span className="text-xs text-slate-400 flex items-center gap-1.5">
            <Calendar className="w-3.5 h-3.5 text-emerald-400" /> 7-Day Demand
          </span>
          <p className="text-xl font-bold font-mono text-emerald-400 mt-1">{stock_plan.total_forecast_7d} <span className="text-xs font-sans text-slate-500">units</span></p>
        </div>

        <div className="bg-slate-900/80 p-3.5 rounded-xl border border-slate-800">
          <span className="text-xs text-slate-400 flex items-center gap-1.5">
            <ShieldCheck className="w-3.5 h-3.5 text-amber-400" /> Safety Buffer (95%)
          </span>
          <p className="text-xl font-bold font-mono text-amber-400 mt-1">+{stock_plan.safety_stock}</p>
        </div>

        <div className="bg-slate-900/80 p-3.5 rounded-xl border border-slate-800">
          <span className="text-xs text-slate-400 flex items-center gap-1.5">
            <AlertCircle className="w-3.5 h-3.5 text-emerald-400" /> Recommended Order
          </span>
          <p className="text-xl font-bold font-mono text-emerald-300 mt-1">
            {stock_plan.recommended_reorder_qty > 0 ? `+${stock_plan.recommended_reorder_qty} units` : '0 (Stocked)'}
          </p>
        </div>
      </div>

      {/* Recharts Interactive Chart */}
      <div className="h-[340px] w-full pt-2">
        <ResponsiveContainer width="100%" height="100%">
          <ComposedChart data={chart_data} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.5} />
            <XAxis
              dataKey="date"
              stroke="#64748b"
              fontSize={11}
              tickFormatter={(val) => val.slice(5)}
            />
            <YAxis stroke="#64748b" fontSize={11} />
            <Tooltip content={<CustomTooltip />} />
            <Legend
              wrapperStyle={{ fontSize: '12px', paddingTop: '10px' }}
            />

            {/* Confidence Band Shading */}
            <Area
              type="monotone"
              dataKey="upper_bound"
              stroke="none"
              fill="#10b981"
              fillOpacity={0.15}
              name="95% Confidence Band"
            />
            <Area
              type="monotone"
              dataKey="lower_bound"
              stroke="none"
              fill="#0f172a"
              fillOpacity={1.0}
              legendType="none"
            />

            {/* Historical Actual Sales Line */}
            <Line
              type="monotone"
              dataKey="actual"
              stroke="#38bdf8"
              strokeWidth={2.5}
              dot={false}
              activeDot={{ r: 5 }}
              name="Actual Sales (Past 45 Days)"
            />

            {/* 7-Day Autoregressive Forecast Line */}
            <Line
              type="monotone"
              dataKey="forecast"
              stroke="#10b981"
              strokeWidth={3}
              strokeDasharray="4 4"
              dot={{ r: 4, fill: '#10b981' }}
              name="7-Day LSTM Forecast"
            />
          </ComposedChart>
        </ResponsiveContainer>
      </div>

    </div>
  );
};
