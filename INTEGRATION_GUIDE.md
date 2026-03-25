# API Integration Examples

This guide shows how to integrate the chatbot with your frontend application.

## JavaScript/TypeScript Integration

### Basic Setup

```javascript
class ChatbotClient {
  constructor(baseURL = 'http://localhost:5000/api/v1/chatbot') {
    this.baseURL = baseURL;
    this.sessionId = null;
  }

  async createSession(userId = null) {
    const response = await fetch(`${this.baseURL}/sessions`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ user_id: userId }),
    });
    
    const data = await response.json();
    if (data.success) {
      this.sessionId = data.data.session_id;
      return this.sessionId;
    }
    throw new Error('Failed to create session');
  }

  async sendMessage(message, userId = null) {
    if (!this.sessionId) {
      await this.createSession(userId);
    }

    const response = await fetch(`${this.baseURL}/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        session_id: this.sessionId,
        message: message,
        user_id: userId,
      }),
    });

    const data = await response.json();
    if (data.success) {
      return data.data.message;
    }
    throw new Error(data.error?.message || 'Failed to send message');
  }

  async clearHistory() {
    if (!this.sessionId) return;

    await fetch(`${this.baseURL}/sessions/${this.sessionId}/clear`, {
      method: 'POST',
    });
  }

  async deleteSession() {
    if (!this.sessionId) return;

    await fetch(`${this.baseURL}/sessions/${this.sessionId}`, {
      method: 'DELETE',
    });
    this.sessionId = null;
  }
}

// Usage Example
const chatbot = new ChatbotClient();

async function chat() {
  try {
    // Create session
    await chatbot.createSession('user123');
    
    // Send messages
    const response1 = await chatbot.sendMessage('Show me laptops');
    console.log('Bot:', response1);
    
    const response2 = await chatbot.sendMessage('Under 50000 rupees');
    console.log('Bot:', response2);
    
  } catch (error) {
    console.error('Error:', error.message);
  }
}

chat();
```

### React Integration

```jsx
import React, { useState, useEffect, useRef } from 'react';

function Chatbot() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [sessionId, setSessionId] = useState(null);
  const [loading, setLoading] = useState(false);

  const API_BASE = 'http://localhost:5000/api/v1/chatbot';

  // Create session on mount
  useEffect(() => {
    async function initSession() {
      try {
        const response = await fetch(`${API_BASE}/sessions`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ user_id: 'user123' }),
        });
        const data = await response.json();
        if (data.success) {
          setSessionId(data.data.session_id);
        }
      } catch (error) {
        console.error('Failed to create session:', error);
      }
    }
    initSession();
  }, []);

  const sendMessage = async () => {
    if (!input.trim() || !sessionId) return;

    const userMessage = { role: 'user', content: input };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await fetch(`${API_BASE}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          message: input,
          user_id: 'user123',
        }),
      });

      const data = await response.json();
      if (data.success) {
        const botMessage = { role: 'assistant', content: data.data.message };
        setMessages(prev => [...prev, botMessage]);
      }
    } catch (error) {
      console.error('Failed to send message:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chatbot-container">
      <div className="messages">
        {messages.map((msg, idx) => (
          <div key={idx} className={`message ${msg.role}`}>
            <strong>{msg.role === 'user' ? 'You' : 'Bot'}:</strong>
            <p>{msg.content}</p>
          </div>
        ))}
        {loading && <div className="typing">Bot is typing...</div>}
      </div>
      
      <div className="input-container">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
          placeholder="Type your message..."
          disabled={loading}
        />
        <button onClick={sendMessage} disabled={loading || !input.trim()}>
          Send
        </button>
      </div>
    </div>
  );
}

export default Chatbot;
```

## Python Integration

```python
import requests
import json

class ChatbotClient:
    def __init__(self, base_url='http://localhost:5000/api/v1/chatbot'):
        self.base_url = base_url
        self.session_id = None
    
    def create_session(self, user_id=None):
        """Create a new chat session"""
        payload = {}
        if user_id:
            payload['user_id'] = user_id
        
        response = requests.post(
            f'{self.base_url}/sessions',
            json=payload
        )
        data = response.json()
        
        if data.get('success'):
            self.session_id = data['data']['session_id']
            return self.session_id
        raise Exception('Failed to create session')
    
    def send_message(self, message, user_id=None):
        """Send a message and get response"""
        if not self.session_id:
            self.create_session(user_id)
        
        payload = {
            'session_id': self.session_id,
            'message': message
        }
        if user_id:
            payload['user_id'] = user_id
        
        response = requests.post(
            f'{self.base_url}/chat',
            json=payload
        )
        data = response.json()
        
        if data.get('success'):
            return data['data']['message']
        raise Exception(data.get('error', {}).get('message', 'Failed to send message'))
    
    def clear_history(self):
        """Clear conversation history"""
        if not self.session_id:
            return
        
        requests.post(f'{self.base_url}/sessions/{self.session_id}/clear')
    
    def delete_session(self):
        """Delete the current session"""
        if not self.session_id:
            return
        
        requests.delete(f'{self.base_url}/sessions/{self.session_id}')
        self.session_id = None

# Usage Example
if __name__ == '__main__':
    chatbot = ChatbotClient()
    
    # Create session
    session_id = chatbot.create_session(user_id='owner123')
    print(f'Session created: {session_id}')
    
    # Chat conversation
    messages = [
        'Show me sales for last week',
        'Which products are low on stock?',
        'What should I stock for Diwali?'
    ]
    
    for msg in messages:
        print(f'\nYou: {msg}')
        response = chatbot.send_message(msg)
        print(f'Bot: {response}')
    
    # Cleanup
    chatbot.delete_session()
```

## cURL Examples

### Create Session
```bash
curl -X POST http://localhost:5000/api/v1/chatbot/sessions \
  -H "Content-Type: application/json" \
  -d '{"user_id": "customer123"}'
```

### Send Message
```bash
curl -X POST http://localhost:5000/api/v1/chatbot/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "your-session-id",
    "message": "Show me products under 5000",
    "user_id": "customer123"
  }'
```

### Get Session Info
```bash
curl http://localhost:5000/api/v1/chatbot/sessions/your-session-id
```

### Clear History
```bash
curl -X POST http://localhost:5000/api/v1/chatbot/sessions/your-session-id/clear
```

### Delete Session
```bash
curl -X DELETE http://localhost:5000/api/v1/chatbot/sessions/your-session-id
```

## Error Handling

```javascript
async function handleChatRequest(message) {
  try {
    const response = await fetch(API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ session_id, message }),
    });

    const data = await response.json();

    if (!data.success) {
      // Handle error
      console.error('Error:', data.error.message);
      
      // Check error type
      if (data.error.code === 404) {
        console.log('Session expired, creating new one...');
        await createNewSession();
      } else if (data.error.code === 429) {
        console.log('Rate limit exceeded, please wait...');
      } else {
        console.log('Server error:', data.error.message);
      }
      
      return null;
    }

    return data.data.message;
  } catch (error) {
    console.error('Network error:', error);
    return null;
  }
}
```

## WebSocket (Future Enhancement)

For real-time streaming responses, consider adding WebSocket support:

```python
# Future enhancement - not yet implemented
from flask_socketio import SocketIO, emit

socketio = SocketIO(app, cors_allowed_origins="*")

@socketio.on('chat_message')
async def handle_message(data):
    session_id = data['session_id']
    message = data['message']
    
    # Stream response chunks
    async for chunk in chatbot_service.stream_message(session_id, message):
        emit('chat_chunk', {'chunk': chunk})
    
    emit('chat_complete', {'done': True})
```
