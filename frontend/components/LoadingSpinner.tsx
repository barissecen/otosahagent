'use client';

export default function LoadingSpinner() {
  return (
    <div className="flex flex-col items-center justify-center space-y-4 py-12">
      <div className="relative w-16 h-16">
        <div className="absolute top-0 left-0 w-16 h-16 border-4 border-blue-200 
                      dark:border-blue-800 rounded-full"></div>
        <div className="absolute top-0 left-0 w-16 h-16 border-4 border-blue-600 
                      dark:border-blue-400 border-t-transparent rounded-full 
                      animate-spin"></div>
      </div>
      <p className="text-gray-600 dark:text-gray-400 text-lg font-medium">
        Analyzing and searching...
      </p>
    </div>
  );
}

