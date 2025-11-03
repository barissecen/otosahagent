'use client';

import { useState, useEffect } from 'react';
import QueryInput from '@/components/QueryInput';
import ResponseDisplay from '@/components/ResponseDisplay';
import LoadingSpinner from '@/components/LoadingSpinner';
import { api } from '@/lib/api';

interface QueryResult {
  response: string;
  query: string;
  sources: {
    qdrant: any[];
    tavily: any[];
  };
}

export default function Home() {
  const [query, setQuery] = useState('');
  const [result, setResult] = useState<QueryResult | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isHealthy, setIsHealthy] = useState(true);

  useEffect(() => {
    // Check backend health on mount
    api.healthCheck()
      .then(() => setIsHealthy(true))
      .catch(() => setIsHealthy(false));
  }, []);

  const handleQuery = async (queryText: string) => {
    setIsLoading(true);
    setError(null);
    setQuery(queryText);
    setResult(null);

    try {
      const response = await api.query({ query: queryText });
      setResult(response);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to process query. Please try again.');
      console.error('Query error:', err);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 
                     dark:from-gray-900 dark:to-gray-800
                     py-12 px-4 sm:px-6 lg:px-8">
      <div className="flex flex-col items-center space-y-8">
        {/* Header */}
        <div className="text-center space-y-4">
          <h1 className="text-5xl font-bold text-gray-900 dark:text-white">
            Otosaha Agent
          </h1>
          <p className="text-xl text-gray-600 dark:text-gray-400">
            AI-Powered Search with Knowledge Base & Web Search
          </p>
          {!isHealthy && (
            <div className="inline-block px-4 py-2 bg-red-100 dark:bg-red-900/30 
                          text-red-800 dark:text-red-200 rounded-lg">
              Backend service unavailable
            </div>
          )}
        </div>

        {/* Query Input */}
        <QueryInput onQuery={handleQuery} isLoading={isLoading} />

        {/* Loading State */}
        {isLoading && <LoadingSpinner />}

        {/* Error State */}
        {error && (
          <div className="w-full max-w-3xl bg-red-50 dark:bg-red-900/20 
                        border border-red-200 dark:border-red-800 
                        rounded-lg p-4">
            <p className="text-red-800 dark:text-red-200">{error}</p>
          </div>
        )}

        {/* Results */}
        {result && !isLoading && (
          <ResponseDisplay response={result.response} sources={result.sources} />
        )}
      </div>
    </main>
  );
}

