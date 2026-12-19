const PREFIX = '/api';
export const MAX_CSV_SIZE = 5 * 1024 * 1024;
export class ApiError extends Error {
  constructor(message, status = 0) { super(message); this.name = 'ApiError'; this.status = status; }
}
export function describeError(status, detail) {
  if (status === 503) return 'The research provider is temporarily unavailable. Wait a moment and try again.';
  if (status === 429) return 'A service rate limit was reached. Wait before trying again.';
  if (status === 500) return 'Research or report processing failed on the backend. Check the FastAPI terminal for the underlying error.';
  if (status === 502 || status === 504) return 'The backend is unavailable or taking too long. Check FastAPI and report history before retrying.';
  if (status === 501) return 'The selected execution mode is not configured yet.';
  if (Array.isArray(detail)) return detail.map(item => item.msg || 'Invalid input').join('; ');
  return typeof detail === 'string' && detail.trim() ? detail : 'Request failed (HTTP ' + status + ').';
}
export async function api(path, { method = 'GET', body, binary = false, timeout = 15000 } = {}) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeout);
  try {
    const form = body instanceof FormData;
    const response = await fetch(PREFIX + path, {
      method,
      headers: body && !form ? {'Content-Type':'application/json'} : undefined,
      body: body && !form ? JSON.stringify(body) : body,
      signal: controller.signal
    });
    if (!response.ok) {
      let detail;
      try { detail = (await response.json()).detail; } catch { /* response may be non-JSON */ }
      throw new ApiError(describeError(response.status, detail), response.status);
    }
    if (binary) {
      const blob = await response.blob();
      if (!(response.headers.get('content-type') || '').includes('application/pdf') || await blob.slice(0,5).text() !== '%PDF-') {
        throw new ApiError('The backend did not return a valid PDF.');
      }
      return blob;
    }
    try { return await response.json(); } catch { throw new ApiError('The server returned an invalid JSON response.'); }
  } catch (error) {
    if (error instanceof ApiError) throw error;
    if (error.name === 'AbortError') throw new ApiError('Request timed out. Research may still be running. Check report history before trying again.');
    throw new ApiError('Cannot reach FastAPI. Start the backend on port 8001 or check BACKEND_URL.');
  } finally { clearTimeout(timer); }
}
export const getHealth = () => api('/health', {timeout: 5000});
export const getReports = (limit=100, offset=0) => api('/reports?limit=' + limit + '&offset=' + offset);
export const getReport = id => api('/reports/' + encodeURIComponent(id));
export const removeReport = id => api('/reports/' + encodeURIComponent(id), {method:'DELETE'});
export const getPdf = id => api('/reports/' + encodeURIComponent(id) + '/pdf', {binary:true, timeout:30000});
export function startResearch(query, file) {
  query = query.trim();
  if (query.length < 10 || query.length > 5000) throw new ApiError('Enter a research question between 10 and 5,000 characters.');
  if (file) {
    if (!file.name.toLowerCase().endsWith('.csv')) throw new ApiError('Choose a CSV file.');
    if (!file.size) throw new ApiError('The CSV file is empty.');
    if (file.size > MAX_CSV_SIZE) throw new ApiError('CSV exceeds the 5 MB limit.');
    const body = new FormData();
    body.append('query',query); body.append('file',file);
    return api('/research/upload',{method:'POST',body,timeout:300000});
  }
  return api('/research',{method:'POST',body:{query,csv_data:null},timeout:300000});
}
export function safeUrl(value) {
  try { const url = new URL(value); return ['http:','https:'].includes(url.protocol) ? url.href : null; } catch { return null; }
}
export function saveDownload(blob, filename) {
  const url=URL.createObjectURL(blob);
  const a=document.createElement('a'); a.href=url; a.download=filename; a.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
}
