/**
 * Axios HTTP Client Configuration
 * Base URL: /api
 * Timeout: 5000ms
 */

import axios, { type AxiosError, type AxiosResponse } from 'axios';
import type { ErrorResponse, ApiError } from './types';

const client = axios.create({
  baseURL: '/api',
  timeout: 5000,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Response interceptor to unwrap the data from the response
 */
client.interceptors.response.use(
  (response: AxiosResponse) => {
    return response;
  },
  (error: AxiosError<ErrorResponse>) => {
    const apiError: ApiError = new Error(
      error.response?.data?.error?.message || error.message || 'Unknown error'
    );
    apiError.code = error.response?.data?.error?.code;
    apiError.response = error.response;

    return Promise.reject(apiError);
  }
);

export default client;