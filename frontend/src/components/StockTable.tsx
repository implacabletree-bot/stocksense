import React, { useState } from 'react';
import type { ProductForecastSummary } from '../types';
import { ArrowUpDown, AlertTriangle, ShieldCheck, Clock, Edit2, Check, X } from 'lucide-react';

interface StockTableProps {
  products: ProductForecastSummary[];
  selectedProduct: string | null;
  onSelectProduct: (product: string) => void;
  onUpdateStock: (product: string, newStock: number) => Promise<void>;
}

type SortField = 'product' | 'current_stock' | 'total_forecast_7d' | 'recommended_reorder_qty' | 'days_of_stock_left' | 'risk_level' | 'improvement_pct';

export const StockTable: React.FC<StockTableProps> = ({
  products,
  selectedProduct,
  onSelectProduct,
  onUpdateStock
}) => {
  const [sortField, setSortField] = useState<SortField>('days_of_stock_left');
  const [sortAsc, setSortAsc] = useState<boolean>(true);
  const [editingProduct, setEditingProduct] = useState<string | null>(null);
  const [editValue, setEditValue] = useState<string>('');
  const [isSaving, setIsSaving] = useState<boolean>(false);

  const handleSort = (field: SortField) => {
    if (sortField === field) {
      setSortAsc(!sortAsc);
    } else {
      setSortField(field);
      setSortAsc(true);
    }
  };

  const startEditing = (prod: ProductForecastSummary, e: React.MouseEvent) => {
    e.stopPropagation();
    setEditingProduct(prod.product);
    setEditValue(prod.current_stock.toString());
  };

  const saveEditing = async (product: string, e?: React.FormEvent) => {
    if (e) e.preventDefault();
    const val = parseFloat(editValue);
    if (isNaN(val) || val < 0) {
      setEditingProduct(null);
      return;
    }

    setIsSaving(true);
    try {
      await onUpdateStock(product, val);
    } catch (err) {
      console.error(err);
    } finally {
      setIsSaving(false);
      setEditingProduct(null);
    }
  };

  const sortedProducts = [...products].sort((a, b) => {
    let aVal: any = a[sortField];
    let bVal: any = b[sortField];

    if (sortField === 'risk_level') {
      const riskOrder = { HIGH: 1, MEDIUM: 2, LOW: 3 };
      aVal = riskOrder[a.risk_level];
      bVal = riskOrder[b.risk_level];
    }

    if (aVal < bVal) return sortAsc ? -1 : 1;
    if (aVal > bVal) return sortAsc ? 1 : -1;
    return 0;
  });

  const getRiskBadge = (risk: 'HIGH' | 'MEDIUM' | 'LOW') => {
    switch (risk) {
      case 'HIGH':
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-semibold bg-red-500/10 text-red-400 border border-red-500/20">
            <AlertTriangle className="w-3.5 h-3.5" /> High Risk (&lt;3d)
          </span>
        );
      case 'MEDIUM':
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-semibold bg-amber-500/10 text-amber-400 border border-amber-500/20">
            <Clock className="w-3.5 h-3.5" /> Medium (3-7d)
          </span>
        );
      case 'LOW':
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
            <ShieldCheck className="w-3.5 h-3.5" /> Stocked (&ge;7d)
          </span>
        );
    }
  };

  return (
    <div className="glass-card rounded-2xl overflow-hidden border border-slate-800 shadow-xl">
      <div className="p-4 sm:p-5 border-b border-slate-800 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h2 className="text-lg font-semibold text-white flex items-center gap-2">
            Inventory Stock & Restock Plan
          </h2>
          <p className="text-xs text-slate-400">
            Click any product row to view 45-day history & confidence bands. Edit current stock directly inline.
          </p>
        </div>
        <div className="text-xs text-slate-400 bg-slate-900/80 px-3 py-1.5 rounded-lg border border-slate-800 self-start sm:self-auto">
          Total Products: <span className="text-white font-semibold">{products.length}</span>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm text-slate-300">
          <thead className="bg-slate-900/90 text-xs font-medium text-slate-400 uppercase tracking-wider border-b border-slate-800">
            <tr>
              <th className="py-3.5 px-4 cursor-pointer hover:text-white" onClick={() => handleSort('product')}>
                <div className="flex items-center gap-1">Product <ArrowUpDown className="w-3 h-3" /></div>
              </th>
              <th className="py-3.5 px-4 cursor-pointer hover:text-white text-right" onClick={() => handleSort('current_stock')}>
                <div className="flex items-center justify-end gap-1">On-Hand Stock <ArrowUpDown className="w-3 h-3" /></div>
              </th>
              <th className="py-3.5 px-4 cursor-pointer hover:text-white text-right" onClick={() => handleSort('total_forecast_7d')}>
                <div className="flex items-center justify-end gap-1">7-Day Forecast <ArrowUpDown className="w-3 h-3" /></div>
              </th>
              <th className="py-3.5 px-4 text-right">Safety Stock</th>
              <th className="py-3.5 px-4 cursor-pointer hover:text-white text-right" onClick={() => handleSort('recommended_reorder_qty')}>
                <div className="flex items-center justify-end gap-1">Reorder Qty <ArrowUpDown className="w-3 h-3" /></div>
              </th>
              <th className="py-3.5 px-4 cursor-pointer hover:text-white text-right" onClick={() => handleSort('days_of_stock_left')}>
                <div className="flex items-center justify-end gap-1">Days Left <ArrowUpDown className="w-3 h-3" /></div>
              </th>
              <th className="py-3.5 px-4 cursor-pointer hover:text-white" onClick={() => handleSort('risk_level')}>
                <div className="flex items-center gap-1">Stockout Risk <ArrowUpDown className="w-3 h-3" /></div>
              </th>
              <th className="py-3.5 px-4 cursor-pointer hover:text-white text-right" onClick={() => handleSort('improvement_pct')}>
                <div className="flex items-center justify-end gap-1">Accuracy Gain <ArrowUpDown className="w-3 h-3" /></div>
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60">
            {sortedProducts.map((p) => {
              const isSelected = selectedProduct === p.product;
              const isEditing = editingProduct === p.product;

              return (
                <tr
                  key={p.product}
                  onClick={() => onSelectProduct(p.product)}
                  className={`cursor-pointer transition-colors ${
                    isSelected ? 'bg-emerald-950/30 border-l-4 border-l-emerald-500' : 'hover:bg-slate-800/50'
                  }`}
                >
                  {/* Product Name */}
                  <td className="py-3.5 px-4 font-medium text-white flex items-center gap-2">
                    <span>{p.product}</span>
                  </td>

                  {/* Inline Editable Stock */}
                  <td className="py-3.5 px-4 text-right font-mono" onClick={(e) => e.stopPropagation()}>
                    {isEditing ? (
                      <form onSubmit={(e) => saveEditing(p.product, e)} className="flex items-center justify-end gap-1">
                        <input
                          type="number"
                          autoFocus
                          value={editValue}
                          onChange={(e) => setEditValue(e.target.value)}
                          className="w-20 px-2 py-1 bg-slate-950 text-white text-right text-xs rounded border border-emerald-500 focus:outline-none"
                        />
                        <button type="submit" disabled={isSaving} className="p-1 text-emerald-400 hover:text-emerald-300">
                          <Check className="w-4 h-4" />
                        </button>
                        <button type="button" onClick={() => setEditingProduct(null)} className="p-1 text-slate-400 hover:text-slate-200">
                          <X className="w-4 h-4" />
                        </button>
                      </form>
                    ) : (
                      <div className="inline-flex items-center gap-1.5 group">
                        <span className="text-slate-200 font-semibold">{p.current_stock}</span>
                        <button
                          onClick={(e) => startEditing(p, e)}
                          className="opacity-40 group-hover:opacity-100 p-1 text-slate-400 hover:text-emerald-400 transition"
                          title="Click to edit current stock"
                        >
                          <Edit2 className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    )}
                  </td>

                  {/* 7-Day Forecast */}
                  <td className="py-3.5 px-4 text-right font-mono font-semibold text-emerald-400">
                    {p.total_forecast_7d} <span className="text-xs text-slate-500 font-sans">units</span>
                  </td>

                  {/* Safety Stock */}
                  <td className="py-3.5 px-4 text-right font-mono text-slate-400">
                    +{p.safety_stock}
                  </td>

                  {/* Recommended Reorder Qty */}
                  <td className="py-3.5 px-4 text-right">
                    {p.recommended_reorder_qty > 0 ? (
                      <span className="inline-block font-mono font-bold text-xs px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                        Order +{p.recommended_reorder_qty}
                      </span>
                    ) : (
                      <span className="text-slate-500 text-xs">Sufficient</span>
                    )}
                  </td>

                  {/* Days of Stock Left */}
                  <td className="py-3.5 px-4 text-right font-mono">
                    <span className={p.days_of_stock_left < 3 ? 'text-red-400 font-bold' : p.days_of_stock_left < 7 ? 'text-amber-400 font-medium' : 'text-slate-300'}>
                      {p.days_of_stock_left}d
                    </span>
                  </td>

                  {/* Risk Badge */}
                  <td className="py-3.5 px-4">
                    {getRiskBadge(p.risk_level)}
                  </td>

                  {/* Accuracy Gain over Naive */}
                  <td className="py-3.5 px-4 text-right font-mono font-semibold text-emerald-400">
                    +{p.improvement_pct}%
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
};
