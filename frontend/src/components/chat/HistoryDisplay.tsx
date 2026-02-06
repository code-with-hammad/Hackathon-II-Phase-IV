import React, { useState, useEffect } from 'react';
import { Message } from './Messaging';

interface Conversation {
  id: string;
  title: string;
  createdAt: string;
  updatedAt: string;
}

interface HistoryDisplayProps {
  userId: string;
}

export const HistoryDisplay: React.FC<HistoryDisplayProps> = ({ userId }) => {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [selectedConversation, setSelectedConversation] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Fetch conversation history
  useEffect(() => {
    const fetchConversations = async () => {
      try {
        setIsLoading(true);

        const response = await fetch(`/api/${userId}/conversations`, {
          method: 'GET',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${localStorage.getItem('token')}`,
          },
        });

        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        setConversations(data);
      } catch (err) {
        console.error('Error fetching conversations:', err);
        setError('Failed to load conversation history');
      } finally {
        setIsLoading(false);
      }
    };

    fetchConversations();
  }, [userId]);

  const handleConversationSelect = async (conversationId: string) => {
    setSelectedConversation(conversationId);
  };

  if (isLoading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded relative" role="alert">
        <strong className="font-bold">Error: </strong>
        <span className="block sm:inline">{error}</span>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full">
      <h3 className="text-lg font-semibold mb-4">Conversation History</h3>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mb-6">
        {conversations.length === 0 ? (
          <p className="text-gray-500 col-span-full">No conversations found</p>
        ) : (
          conversations.map((conversation) => (
            <div
              key={conversation.id}
              className={`border rounded-lg p-3 cursor-pointer transition-all duration-200 ${
                selectedConversation === conversation.id
                  ? 'border-blue-500 bg-blue-50'
                  : 'border-gray-200 hover:bg-gray-50'
              }`}
              onClick={() => handleConversationSelect(conversation.id)}
            >
              <h4 className="font-medium truncate">{conversation.title || `Conversation ${conversation.id.substring(0, 8)}...`}</h4>
              <p className="text-xs text-gray-500 mt-1">
                {new Date(conversation.updatedAt).toLocaleDateString()}
              </p>
            </div>
          ))
        )}
      </div>

      {selectedConversation && (
        <div className="mt-4">
          <h4 className="font-medium mb-2">Messages in this conversation:</h4>
          <div className="h-64 overflow-y-auto border rounded-lg p-2 bg-white">
            {/* In a real implementation, we would fetch and display messages for the selected conversation */}
            <p className="text-gray-500 text-center pt-10">Messages for conversation {selectedConversation} would appear here</p>
          </div>
        </div>
      )}
    </div>
  );
};

export default HistoryDisplay;