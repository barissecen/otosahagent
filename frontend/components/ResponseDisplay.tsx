'use client';

interface Source {
  id?: string;
  score?: number;
  content?: string;
  metadata?: any;
  title?: string;
  url?: string;
  type?: string;
}

interface ResponseDisplayProps {
  response: string;
  sources: {
    qdrant: Source[];
    tavily: Source[];
  };
}

export default function ResponseDisplay({ response, sources }: ResponseDisplayProps) {
  return (
    <div className="w-full max-w-5xl space-y-6">
      {/* Main Response */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg p-6">
        <h2 className="text-2xl font-bold mb-4 text-gray-900 dark:text-white">
          Response
        </h2>
        <div className="prose prose-sm max-w-none 
                        dark:prose-invert 
                        prose-headings:text-gray-900 dark:prose-headings:text-white
                        prose-p:text-gray-700 dark:prose-p:text-gray-300">
          <p className="whitespace-pre-wrap leading-relaxed">{response}</p>
        </div>
      </div>

      {/* Sources */}
      {(sources.qdrant.length > 0 || sources.tavily.length > 0) && (
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg p-6">
          <h2 className="text-2xl font-bold mb-4 text-gray-900 dark:text-white">
            Sources
          </h2>
          <div className="space-y-4">
            {/* Qdrant Sources */}
            {sources.qdrant.length > 0 && (
              <div>
                <h3 className="text-lg font-semibold mb-3 text-blue-600 dark:text-blue-400">
                  Internal Knowledge Base ({sources.qdrant.length})
                </h3>
                <div className="space-y-3">
                  {sources.qdrant.map((source, idx) => (
                    <div
                      key={source.id || idx}
                      className="border-l-4 border-blue-500 pl-4 py-2 
                               bg-blue-50 dark:bg-blue-900/20 
                               rounded-r"
                    >
                      {source.score !== undefined && (
                        <span className="text-xs text-blue-600 dark:text-blue-400 font-medium">
                          Score: {source.score.toFixed(3)}
                        </span>
                      )}
                      <p className="text-sm text-gray-700 dark:text-gray-300 mt-1">
                        {source.content?.substring(0, 200)}
                        {source.content && source.content.length > 200 && '...'}
                      </p>
                      {source.metadata && (
                        <div className="mt-2 text-xs text-gray-500 dark:text-gray-400">
                          <span className="font-medium">Metadata:</span>{' '}
                          {JSON.stringify(source.metadata)}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Tavily Sources */}
            {sources.tavily.length > 0 && (
              <div className="mt-6">
                <h3 className="text-lg font-semibold mb-3 text-green-600 dark:text-green-400">
                  Web Search Results ({sources.tavily.length})
                </h3>
                <div className="space-y-3">
                  {sources.tavily.map((source, idx) => (
                    <div
                      key={idx}
                      className="border-l-4 border-green-500 pl-4 py-2 
                               bg-green-50 dark:bg-green-900/20 
                               rounded-r"
                    >
                      {source.title && (
                        <h4 className="font-semibold text-gray-900 dark:text-white">
                          {source.title}
                        </h4>
                      )}
                      {source.url && (
                        <a
                          href={source.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-sm text-green-600 dark:text-green-400 
                                   hover:underline break-all"
                        >
                          {source.url}
                        </a>
                      )}
                      {source.content && (
                        <p className="text-sm text-gray-700 dark:text-gray-300 mt-1">
                          {source.content.substring(0, 200)}
                          {source.content.length > 200 && '...'}
                        </p>
                      )}
                      {source.score !== undefined && (
                        <span className="text-xs text-gray-500 dark:text-gray-400">
                          Score: {source.score.toFixed(3)}
                        </span>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

