import React, { useState, useEffect, useRef } from 'react';

// Import ChatScope components
import {
  MainContainer,
  ChatContainer,
  MessageList,
  Message as CSMessage,
  MessageInput,
  TypingIndicator
} from '@chatscope/chat-ui-kit-react';
import '@chatscope/chat-ui-kit-styles/dist/default/styles.min.css';

interface ChatMessage {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: Date;
}

interface ChatUIProps {
  userId: string;
  onTasksModified?: () => void;  // Callback to notify parent when tasks are modified
}

// Robot SVG Logo Component
const RobotLogo = () => (
  <svg
    width="32"
    height="32"
    viewBox="0 0 24 24"
    className="mr-2"
    fill="none"
    xmlns="http://www.w3.org/2000/svg"
  >
    <path d="M12 2C8.13 2 5 5.13 5 9V11H3V14H5V22H19V14H21V11H19V9C19 5.13 15.87 2 12 2Z"
          stroke="#374151"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round"
          fill="#6366F1" />
    <circle cx="8.5" cy="10.5" r="1.5" fill="#374151" />
    <circle cx="15.5" cy="10.5" r="1.5" fill="#374151" />
    <path d="M16 15L14 17L12 15L10 17L8 15"
          stroke="#374151"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round" />
    <path d="M9 6H9.01"
          stroke="#374151"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round" />
    <path d="M15 6H15.01"
          stroke="#374151"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round" />
  </svg>
);

const ChatUI: React.FC<ChatUIProps> = ({ userId, onTasksModified }) => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const messagesEndRef = useRef<null | HTMLDivElement>(null);

  // Track if a chat request is currently in flight to prevent race conditions
  const [isChatRequestInFlight, setIsChatRequestInFlight] = useState(false);

  // Get the auth token from localStorage
  const getAuthToken = (): string | null => {
    return localStorage.getItem('auth_token');
  };

  // Load conversation history if available
  useEffect(() => {
    // In a real implementation, you would fetch the conversation history
    // from the backend API
    // fetchConversationHistory();
  }, []);

  // Scroll to bottom of messages when new messages arrive
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSendMessage = async (text: string) => {
    if (!text.trim() || isLoading || isChatRequestInFlight) return;

    // Add user message to the chat
    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      role: 'user',
      content: text,
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);
    setIsChatRequestInFlight(true); // Lock to prevent concurrent requests
    // Also update localStorage for cross-component communication
    if (typeof window !== 'undefined') {
      window.localStorage.setItem('isChatRequestInFlight', 'true');
    }

    try {
      // Get the auth token
      const token = getAuthToken();
      if (!token) {
        throw new Error('Authentication token not found');
      }

      // Call the backend API
      const response = await fetch(`/api/${userId}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({
          conversation_id: conversationId,
          message: text,
        }),
      });

      if (!response.ok) {
        const errorData = await response.text();
        throw new Error(`HTTP error! status: ${response.status}, message: ${errorData}`);
      }

      const data = await response.json();

      // Update conversation ID if new conversation was created
      if (data.conversation_id && !conversationId) {
        setConversationId(data.conversation_id);
      }

      // Add AI response to the chat
      const aiMessage: ChatMessage = {
        id: Date.now().toString(),
        role: 'assistant',
        content: data.response,
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, aiMessage]);

      // Check if the response indicates tasks were modified and trigger callback if provided
      const responseText = data.response.toLowerCase();
      const hasTaskOperations = data.tool_calls && Array.isArray(data.tool_calls) &&
        data.tool_calls.some((tool: any) =>  // Changed from string to any to handle potential object format
          ['add_task', 'complete_task', 'delete_task', 'update_task', 'list_tasks'].includes(typeof tool === 'string' ? tool : tool.name));

      if (onTasksModified && (hasTaskOperations ||
          responseText.includes('task created') ||
          responseText.includes('task added') ||
          responseText.includes('task deleted') ||
          responseText.includes('task removed') ||
          responseText.includes('task completed') ||
          responseText.includes('task marked as complete') ||
          responseText.includes('task updated'))) {
        // Add a small delay to ensure the backend has processed the changes
        setTimeout(() => {
          onTasksModified();
          // Also dispatch the custom event for broader notification
          window.dispatchEvent(new CustomEvent('tasksModified'));
        }, 1500); // Increased delay to ensure backend commits
      }
    } catch (error) {
      console.error('Error sending message:', error);

      // Add error message to the chat
      const errorMessage: ChatMessage = {
        id: Date.now().toString(),
        role: 'system',
        content: error instanceof Error ? error.message : 'Sorry, I encountered an error processing your request.',
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
      setIsChatRequestInFlight(false); // Release the lock
      // Also update localStorage for cross-component communication
      if (typeof window !== 'undefined') {
        window.localStorage.setItem('isChatRequestInFlight', 'false');
      }
    }
  };

  return (
    <div className="flex flex-col h-full bg-gradient-to-br from-gray-900 to-gray-800" style={{ height: '500px' }}>
      <MainContainer>
        <ChatContainer>
          {/* Chat Header with Robotic Theme */}
          <div className="p-4 border-b bg-gradient-to-r from-indigo-700 to-purple-700 text-white">
            <div className="flex items-center">
              <RobotLogo />
              <h2 className="text-xl font-bold">RoboTask Assistant</h2>
            </div>
            <p className="text-indigo-200 text-sm">AI-powered task management with robotic precision</p>
          </div>

          {/* Messages Container */}
          <MessageList
            scrollBehavior="smooth"
            typingIndicator={isLoading ? <TypingIndicator content="RoboTask Assistant is thinking..." /> : undefined}
          >
            {messages.length === 0 ? (
              <div className="flex flex-col items-center justify-center h-full text-center text-gray-300 p-8 bg-gradient-to-b from-gray-800 to-gray-900">
                <div className="mb-6 flex justify-center">
                  <div className="p-4 bg-indigo-600 rounded-full">
                    <RobotLogo />
                  </div>
                </div>
                <h3 className="text-lg font-semibold mb-2 text-white">Welcome to RoboTask Assistant!</h3>
                <p className="max-w-md">Send a message to start managing your tasks with robotic precision.</p>
                <p className="text-sm mt-4 text-indigo-300">Try: "Add a task to buy groceries" or "Show me my pending tasks"</p>

                <div className="mt-6 grid grid-cols-2 gap-3 w-full max-w-xs">
                  <button
                    onClick={() => setInputValue("Add a task to buy groceries")}
                    className="text-xs bg-indigo-600 hover:bg-indigo-700 text-white py-2 px-3 rounded-lg transition-colors"
                  >
                    Add Task
                  </button>
                  <button
                    onClick={() => setInputValue("Show me my pending tasks")}
                    className="text-xs bg-purple-600 hover:bg-purple-700 text-white py-2 px-3 rounded-lg transition-colors"
                  >
                    View Tasks
                  </button>
                  <button
                    onClick={() => setInputValue("Mark task 1 as complete")}
                    className="text-xs bg-indigo-600 hover:bg-indigo-700 text-white py-2 px-3 rounded-lg transition-colors"
                  >
                    Complete Task
                  </button>
                  <button
                    onClick={() => setInputValue("Delete task 2")}
                    className="text-xs bg-purple-600 hover:bg-purple-700 text-white py-2 px-3 rounded-lg transition-colors"
                  >
                    Delete Task
                  </button>
                </div>
              </div>
            ) : (
              messages.map((message) => (
                <CSMessage
                  key={message.id}
                  model={{
                    message: message.content,
                    sentTime: message.timestamp.toLocaleTimeString(),
                    sender: message.role === 'user' ? 'You' : 'RoboTask Assistant',
                    direction: message.role === 'user' ? 'outgoing' : 'incoming',
                    position: message.role === 'user' ? 'single' : 'first',
                  }}
                  avatarPosition={message.role === 'user' ? 'tr' : 'tl'}
                />
              ))
            )}
            <div ref={messagesEndRef} />
          </MessageList>

          {/* Input Area */}
          <MessageInput
            placeholder="Message RoboTask Assistant..."
            onSend={handleSendMessage}
            attachButton={false}
            disabled={isLoading}
            value={inputValue}
            onChange={(val) => setInputValue(val)}
          />
        </ChatContainer>
      </MainContainer>
    </div>
  );
};

export default ChatUI;