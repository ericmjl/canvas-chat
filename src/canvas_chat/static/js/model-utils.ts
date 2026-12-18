/**
 * Model utilities for API key and base URL lookup.
 * Thin wrappers over the canonical implementations in storage.js,
 * kept for plugin reusability and test compatibility.
 */

import { storage } from './storage.js';
import { apiUrl as apiUrlUtil } from './utils.js';

/**
 * Get API key for a model.
 * @param model - Model ID (e.g., "gpt-4o", "dall-e-3")
 * @returns API key or null if not found
 */
export function getApiKeyForModel(model: string | null | undefined): string | null {
    return storage.getApiKeyForModel(model);
}

/**
 * Get base URL for a specific model.
 * @param modelId - The model ID
 * @returns Base URL to use, or null if none configured
 */
export function getBaseUrlForModel(modelId: string): string | null {
    return storage.getBaseUrlForModel(modelId);
}

/**
 * Get the full API URL for an endpoint.
 * Re-exported from utils.js for test compatibility.
 * @param endpoint - The API endpoint (e.g., '/api/chat' or 'api/chat')
 * @returns The full API URL with base path (always starts with /)
 */
export const apiUrl = (endpoint: string): string => {
    return apiUrlUtil(endpoint);
};
