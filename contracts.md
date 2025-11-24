# RakshakAI API Contracts

## Mock Data Location
- `/app/frontend/src/mock.js` contains:
  - `featuresData`: Feature cards data
  - `mockChatMessages`: Initial chat messages
  - `investigationOptions`: Sidebar investigation options

## API Endpoints to Implement

### 1. Chat/Investigation Endpoints

#### POST /api/chat/investigate
**Purpose**: Process investigation queries using Cerebras AI
**Request Body**:
```json
{
  "message": "string",
  "session_id": "string (optional, auto-generated if not provided)",
  "investigation_type": "general|ip_scan|url_scan|message_analysis"
}
```

**Response**:
```json
{
  "id": "string",
  "role": "assistant",
  "content": "string",
  "session_id": "string",
  "timestamp": "ISO datetime",
  "metadata": {
    "risk_score": "number (0-10)",
    "intelligence_summary": "object (optional)"
  }
}
```

#### GET /api/chat/history/{session_id}
**Purpose**: Retrieve chat history for a session
**Response**:
```json
{
  "session_id": "string",
  "messages": [
    {
      "id": "string",
      "role": "user|assistant",
      "content": "string",
      "timestamp": "ISO datetime"
    }
  ]
}
```

### 2. Intelligence Gathering Endpoints

#### POST /api/intelligence/ip
**Purpose**: Analyze IP address (mock with threat intelligence data)
**Request Body**:
```json
{
  "ip_address": "string",
  "session_id": "string"
}
```

**Response**:
```json
{
  "ip": "string",
  "type": "public|private",
  "location": "string",
  "risk_score": "number",
  "reputation": "clean|suspicious|malicious",
  "threats": ["array of threat indicators"],
  "sources": {
    "virustotal": "mock data",
    "abuseipdb": "mock data"
  }
}
```

#### POST /api/intelligence/url
**Purpose**: Analyze URL (mock threat intelligence)
**Request Body**:
```json
{
  "url": "string",
  "session_id": "string"
}
```

**Response**:
```json
{
  "url": "string",
  "domain": "string",
  "risk_score": "number",
  "reputation": "clean|suspicious|malicious",
  "threats": ["array"],
  "dns_records": "mock data"
}
```

### 3. Graph Visualization Endpoints

#### GET /api/graph/mock-data
**Purpose**: Return mock Neo4j graph data for visualization
**Response**:
```json
{
  "nodes": [
    {
      "id": "string",
      "label": "IP|Domain|URL",
      "properties": {
        "name": "string",
        "risk_score": "number"
      }
    }
  ],
  "relationships": [
    {
      "source": "node_id",
      "target": "node_id",
      "type": "CONNECTS_TO|RESOLVES_TO"
    }
  ]
}
```

### 4. Report Generation

#### POST /api/reports/generate
**Purpose**: Generate investigation report (mock PDF generation)
**Request Body**:
```json
{
  "session_id": "string",
  "report_type": "summary|detailed"
}
```

**Response**:
```json
{
  "report_id": "string",
  "download_url": "string",
  "created_at": "ISO datetime",
  "status": "generated"
}
```

## MongoDB Collections

### 1. chat_sessions
```json
{
  "_id": "ObjectId",
  "session_id": "string (UUID)",
  "created_at": "datetime",
  "updated_at": "datetime",
  "investigation_type": "string",
  "status": "active|closed"
}
```

### 2. chat_messages
```json
{
  "_id": "ObjectId",
  "session_id": "string",
  "role": "user|assistant",
  "content": "string",
  "timestamp": "datetime",
  "metadata": "object (optional)"
}
```

### 3. investigations
```json
{
  "_id": "ObjectId",
  "session_id": "string",
  "investigation_type": "ip|url|domain|message",
  "target": "string (IP/URL/domain)",
  "results": "object",
  "risk_score": "number",
  "created_at": "datetime"
}
```

### 4. reports
```json
{
  "_id": "ObjectId",
  "report_id": "string (UUID)",
  "session_id": "string",
  "report_type": "summary|detailed",
  "file_path": "string",
  "created_at": "datetime"
}
```

## Frontend Integration Plan

### Remove Mock Data:
1. Remove mock chat message initialization from `Investigator.jsx`
2. Replace `handleSendMessage` mock response with API call to `/api/chat/investigate`
3. Add session management (generate session_id on component mount)
4. Fetch chat history on mount if session exists

### API Integration Points:
1. **Chat Interface**: 
   - Use `/api/chat/investigate` for all messages
   - Store session_id in component state
   - Auto-scroll on new messages

2. **Sidebar Options**:
   - "IP Scan" → trigger specific investigation_type
   - "URL Scan" → trigger specific investigation_type
   - "New Investigation" → generate new session_id

3. **Landing Page**:
   - No backend integration needed (static content)

## Cerebras AI Integration

### Configuration:
- API Key: Store in `/app/backend/.env` as `CEREBRAS_API_KEY`
- Model: Use latest Cerebras model for chat completions
- Base URL: Cerebras API endpoint

### Implementation:
- Use Cerebras SDK/API for chat completions
- System prompt: "You are RakshakAI, an expert cybersecurity investigator..."
- Context: Include investigation type and relevant intelligence data
- Response format: Structured threat analysis

## Testing Checklist

### Backend Tests:
- [ ] Chat endpoint processes messages with Cerebras
- [ ] Session management creates and retrieves sessions
- [ ] Mock intelligence endpoints return proper data structures
- [ ] Graph endpoint returns valid Neo4j-like data
- [ ] All endpoints handle errors gracefully

### Frontend Integration Tests:
- [ ] Chat sends messages to backend successfully
- [ ] Messages display in real-time
- [ ] Session persists across page refreshes
- [ ] Sidebar options trigger correct investigation types
- [ ] Error messages display properly

### End-to-End Tests:
- [ ] Complete investigation flow from landing → chat → response
- [ ] Multiple investigation types work correctly
- [ ] Session history loads correctly
- [ ] New investigation resets chat properly
