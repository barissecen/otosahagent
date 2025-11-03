'use client';

import { useState } from 'react';
import { MagnifyingGlassIcon } from '@radix-ui/react-icons';

interface QueryInputProps {
  onQuery: (query: string) => void;
  isLoading: boolean;
}

export default function QueryInput({ onQuery, isLoading }: QueryInputProps) {
  const [input, setInput] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (input.trim() && !isLoading) {
      onQuery(input.trim());
    }
  };

  return (
    <form onSubmit={handleSubmit} className="w-full max-w-3xl">
      <div className="relative">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask me anything..."
          disabled={isLoading}
          className="w-full px-4 py-3 pr-12 text-lg border border-gray-300 rounded-lg 
                     focus:outline-none focus:ring-2 focus:ring-blue-500 
                     disabled:opacity-50 disabled:cursor-not-allowed
                     dark:border-gray-600 dark:bg-gray-800 dark:text-white"
        />
        <button
          type="submit"
          disabled={isLoading || !input.trim()}
          className="absolute right-2 top-1/2 -translate-y-1/2 p-2 
                     text-gray-600 hover:text-blue-500 
                     disabled:opacity-50 disabled:cursor-not-allowed
                     dark:text-gray-400 dark:hover:text-blue-400"
        >
          <MagnifyingGlassIcon className="w-6 h-6" />
        </button>
      </div>
    </form>
  );
}

