import type {
  ProductForecastSummary,
  ProductDetailResponse,
  BacktestOverallResponse
} from '../types';

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000/api';

export async function fetchAllForecasts(): Promise<ProductForecastSummary[]> {
  const res = await fetch(`${API_BASE}/forecast`);
  if (!res.ok) throw new Error('Failed to fetch forecasts');
  return res.json();
}

export async function fetchProductDetail(product: string): Promise<ProductDetailResponse> {
  const encoded = encodeURIComponent(product);
  const res = await fetch(`${API_BASE}/forecast/${encoded}`);
  if (!res.ok) throw new Error(`Failed to fetch detail for ${product}`);
  return res.json();
}

export async function updateProductStock(product: string, current_stock: number) {
  const encoded = encodeURIComponent(product);
  const res = await fetch(`${API_BASE}/stock/${encoded}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ current_stock })
  });
  if (!res.ok) throw new Error(`Failed to update stock for ${product}`);
  return res.json();
}

export async function retrainModel(): Promise<BacktestOverallResponse> {
  const res = await fetch(`${API_BASE}/train`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to retrain model');
  return res.json();
}

export async function uploadSalesCsv(file: File) {
  const formData = new FormData();
  formData.append('file', file);
  const res = await fetch(`${API_BASE}/upload`, {
    method: 'POST',
    body: formData
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Failed to upload CSV');
  }
  return res.json();
}
