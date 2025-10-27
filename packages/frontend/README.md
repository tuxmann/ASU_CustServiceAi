# Customer Service AI - Frontend

Next.js 14 frontend application for the Advanced Customer Service AI chat system.

## Features

- 🎨 Modern UI with shadcn/ui components and Tailwind CSS
- 💬 Real-time streaming chat interface
- 🤖 Visual agent indicators (Billing, Technical, Policy)
- 💾 Session persistence across page refreshes
- ♿ WCAG AA accessible
- 📱 Responsive design (desktop-optimized)

## Tech Stack

- **Framework:** Next.js 14.2+ with App Router
- **Language:** TypeScript 5.3+
- **Styling:** Tailwind CSS 3.4+
- **Components:** shadcn/ui (Radix UI + class-variance-authority)
- **Icons:** Lucide React
- **Markdown:** react-markdown

## Getting Started

### Prerequisites

- Node.js 20+ (18.19.1 currently, upgrade recommended)
- npm 10+ (9.2.0 currently, upgrade recommended)

### Installation

```bash
# From project root
npm install

# Or from this directory
cd packages/frontend
npm install
```

### Environment Setup

1. Copy the example environment file:

```bash
cp .env.local.example .env.local
```

2. Configure the API URL (defaults to `http://localhost:8000`):

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Development

```bash
# Start development server (from project root)
npm run dev

# Or from this directory
npm run dev
```

The application will be available at http://localhost:3000

### Build

```bash
npm run build
npm run start
```

## Project Structure

```
packages/frontend/
├── app/                    # Next.js App Router
│   ├── page.tsx           # Main chat page
│   ├── layout.tsx         # Root layout
│   └── globals.css        # Global styles
├── components/
│   ├── chat/              # Chat-specific components
│   │   ├── ChatInterface.tsx
│   │   ├── MessageList.tsx
│   │   ├── MessageInput.tsx
│   │   ├── UserMessage.tsx
│   │   └── AIMessage.tsx
│   ├── ui/                # shadcn/ui components
│   │   ├── button.tsx
│   │   ├── input.tsx
│   │   ├── card.tsx
│   │   ├── badge.tsx
│   │   └── scroll-area.tsx
│   └── AgentBadge.tsx     # Agent indicator component
├── hooks/                 # Custom React hooks
│   ├── useSession.ts      # Session persistence
│   └── useStreaming.ts    # SSE streaming
├── lib/                   # Utilities
│   ├── api.ts             # API client
│   ├── types.ts           # TypeScript interfaces
│   └── utils.ts           # Helper functions
└── public/                # Static assets
```

## Key Components

### ChatInterface

Main container orchestrating the entire chat experience:
- Manages message state
- Handles session persistence
- Coordinates streaming responses
- Provides new chat functionality

### MessageList

Scrollable message history with:
- Auto-scroll to bottom
- Welcome state for new users
- Example query suggestions
- Separate rendering for user/AI messages

### MessageInput

Text input with:
- Character counter (2000 max)
- Enter to submit
- Disabled during streaming
- Auto-focus after submission

### AIMessage

AI response display with:
- Agent badge indicator
- Markdown rendering
- Streaming cursor animation
- Timestamp

## API Integration

The frontend communicates with the FastAPI backend via:

- **POST /api/v1/chat** - Submit messages, receive SSE stream
- **GET /api/v1/sessions/:id** - Load conversation history
- **GET /api/v1/sessions** - List all sessions

See `lib/api.ts` for implementation details.

## Styling

Uses Tailwind CSS with custom design tokens:

- **Primary:** Blue (#3B82F6) - Send button, links
- **Secondary:** Purple (#8B5CF6) - Policy agent
- **Accent:** Green (#10B981) - Technical agent

See `app/globals.css` for full color palette and custom animations.

## Accessibility

- WCAG 2.1 Level AA compliant
- Keyboard navigation support
- Screen reader friendly
- High contrast ratios
- Focus indicators on all interactive elements

## Testing

```bash
# Run tests
npm run test

# Run tests in watch mode
npm run test:watch
```

## Linting & Formatting

```bash
# Lint code
npm run lint

# Format code
npm run format
```

## Deployment

### Vercel (Recommended)

1. Connect GitHub repository to Vercel
2. Set environment variables in Vercel dashboard
3. Deploy automatically on push to main branch

### Manual Build

```bash
npm run build
npm run start
```

## Troubleshooting

### Node Version Warning

If you see engine warnings, upgrade Node.js to 20+:

```bash
nvm install 20
nvm use 20
```

### API Connection Issues

- Ensure backend is running on port 8000
- Check `NEXT_PUBLIC_API_URL` in `.env.local`
- Verify CORS is configured in backend

### Streaming Not Working

- Check browser console for SSE errors
- Verify backend is returning proper SSE format
- Ensure no proxy/firewall blocking SSE connections

## License

MIT

