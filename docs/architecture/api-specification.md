# API Specification


## REST API with Server-Sent Events

```yaml
openapi: 3.0.0
info:
  title: Customer Service AI API
  version: 1.0.0
  description: FastAPI backend for multi-agent customer service chat system
servers:
  - url: http://localhost:8000
    description: Local development server
  - url: https://api.example.com
    description: Production server (optional deployment)

paths:
  /health:
    get:
      summary: Health check endpoint
      responses:
        '200':
          description: Service is healthy
          content:
            application/json:
              schema:
                type: object
                properties:
                  status:
                    type: string
                    example: healthy
                  timestamp:
                    type: string
                    format: date-time

  /api/v1/chat:
    post:
      summary: Submit chat message and stream AI response
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required:
                - message
              properties:
                message:
                  type: string
                  maxLength: 2000
                  example: "How do I update my payment method?"
                session_id:
                  type: string
                  format: uuid
                  example: "a3f2b9c1-4d5e-6f7a-8b9c-0d1e2f3a4b5c"
      responses:
        '200':
          description: Server-Sent Events stream
          content:
            text/event-stream:
              schema:
                type: object
                oneOf:
                  - $ref: '#/components/schemas/RoutingEvent'
                  - $ref: '#/components/schemas/TokenEvent'
                  - $ref: '#/components/schemas/CompleteEvent'
        '400':
          description: Invalid request
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/Error'
        '429':
          description: Rate limit exceeded
        '500':
          description: Server error

  /api/v1/sessions/{session_id}:
    get:
      summary: Retrieve session conversation history
      parameters:
        - name: session_id
          in: path
          required: true
          schema:
            type: string
            format: uuid
      responses:
        '200':
          description: Session found
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/Session'
        '404':
          description: Session not found

  /api/v1/sessions:
    get:
      summary: List all sessions
      responses:
        '200':
          description: List of session summaries
          content:
            application/json:
              schema:
                type: array
                items:
                  type: object
                  properties:
                    session_id:
                      type: string
                      format: uuid
                    created_at:
                      type: string
                      format: date-time
                    updated_at:
                      type: string
                      format: date-time
                    message_count:
                      type: integer

  /api/v1/analytics/routing:
    get:
      summary: Routing analytics and statistics
      responses:
        '200':
          description: Aggregated routing stats
          content:
            application/json:
              schema:
                type: object
                properties:
                  total_queries:
                    type: integer
                  queries_by_agent:
                    type: object
                    properties:
                      billing:
                        type: integer
                      technical:
                        type: integer
                      policy:
                        type: integer
                  average_confidence:
                    type: number
                    format: float
                  average_response_time_ms:
                    type: number
                    format: float

components:
  schemas:
    RoutingEvent:
      type: object
      properties:
        type:
          type: string
          enum: [routing]
        content:
          type: string
          example: "Routing to Billing Agent"
        metadata:
          type: object
          properties:
            agent:
              type: string
              enum: [billing, technical, policy]
            rationale:
              type: string
            confidence:
              type: number
              format: float
              minimum: 0
              maximum: 1

    TokenEvent:
      type: object
      properties:
        type:
          type: string
          enum: [token]
        content:
          type: string
          example: "To update"

    CompleteEvent:
      type: object
      properties:
        type:
          type: string
          enum: [complete]
        content:
          type: string
          example: "Response generation complete"
        metadata:
          type: object
          properties:
            session_id:
              type: string
              format: uuid
            response_time_ms:
              type: integer

    Session:
      type: object
      properties:
        session_id:
          type: string
          format: uuid
        created_at:
          type: string
          format: date-time
        updated_at:
          type: string
          format: date-time
        conversation_history:
          type: array
          items:
            $ref: '#/components/schemas/Message'

    Message:
      type: object
      properties:
        role:
          type: string
          enum: [user, assistant]
        content:
          type: string
        timestamp:
          type: string
          format: date-time
        metadata:
          type: object
          properties:
            agent:
              type: string
              enum: [billing, technical, policy]
            routing_rationale:
              type: string
            confidence:
              type: number

    Error:
      type: object
      properties:
        error:
          type: object
          properties:
            code:
              type: string
              example: "INVALID_REQUEST"
            message:
              type: string
              example: "Message cannot be empty"
            timestamp:
              type: string
              format: date-time
```



