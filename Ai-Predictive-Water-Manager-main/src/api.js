export const API_BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api/v1";
export const DEVICE_ID = import.meta.env.VITE_DEVICE_ID || "esp32-01";

export async function fetchJson(path, options) {
    const response = await fetch(`${API_BASE_URL}${path}`, options);
    if (!response.ok) {
        const detail = await response.text();
        throw new Error(detail || `Request failed with status ${response.status}`);
    }
    return response.json();
}
