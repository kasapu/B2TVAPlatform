# B2T Voice Platform - Frontend

Modern Next.js 14 frontend for the B2T Voice Platform with TypeScript, Tailwind CSS, and shadcn/ui components.

## Features

- ✅ **Dashboard** - Overview of calls, flows, and statistics
- 🔜 **Flow Designer** - Visual drag-and-drop flow builder (React Flow)
- 🔜 **Call Logs** - Detailed call transcripts and analytics
- 🔜 **Flow Management** - Create, edit, and publish conversation flows

## Tech Stack

- **Next.js 14** - React framework with App Router
- **TypeScript** - Type safety
- **Tailwind CSS** - Utility-first CSS framework
- **shadcn/ui** - High-quality UI components (Radix UI)
- **React Flow** - Visual flow designer library
- **Axios** - HTTP client for API calls

## Setup

### Prerequisites

- Node.js 18+ and npm
- Backend API running on `http://localhost:8000`

### Installation

```bash
# Install dependencies
npm install

# Copy environment file
cp .env.local.example .env.local

# Edit .env.local if needed
nano .env.local
```

### Development

```bash
# Start development server
npm run dev

# The frontend will be available at:
# http://localhost:3000
```

### Build for Production

```bash
# Build
npm run build

# Start production server
npm start
```

## Project Structure

```
frontend/
├── src/
│   ├── app/                    # Next.js App Router pages
│   │   ├── page.tsx           # Dashboard home
│   │   ├── layout.tsx         # Root layout
│   │   ├── globals.css        # Global styles
│   │   ├── flows/             # Flow management (coming soon)
│   │   └── calls/             # Call logs (coming soon)
│   ├── components/
│   │   ├── ui/                # shadcn/ui components
│   │   │   ├── button.tsx
│   │   │   ├── card.tsx
│   │   │   └── badge.tsx
│   │   ├── flow-designer/     # Flow designer (coming soon)
│   │   └── call-logs/         # Call logs (coming soon)
│   ├── lib/
│   │   ├── api.ts             # API client
│   │   └── utils.ts           # Utility functions
│   └── types/
│       ├── flow.ts            # Flow type definitions
│       └── call.ts            # Call type definitions
├── package.json
├── tsconfig.json
├── tailwind.config.ts
└── next.config.js
```

## Available Pages

### ✅ Dashboard (`/`)
- Overview statistics
- Recent calls
- Active flows
- Quick start guide

### 🔜 Coming Soon

#### Flows (`/flows`)
- List all flows
- Create new flow
- Visual flow designer
- Publish/unpublish flows

#### Flow Editor (`/flows/[id]`)
- Drag-and-drop flow builder
- Node configuration panel
- Save and test flows

#### Call Logs (`/calls`)
- List all calls with filters
- Export to CSV
- Call statistics

#### Call Detail (`/calls/[id]`)
- Full transcript
- NLU results
- Call metadata

## API Integration

The frontend communicates with the backend API through the `api` client in `src/lib/api.ts`.

Example usage:

```typescript
import { api } from '@/lib/api'

// Get all flows
const flows = await api.getFlows({ page: 1, limit: 20 })

// Get call details
const call = await api.getCall(callId)

// Create new flow
const newFlow = await api.createFlow({
  name: 'My Flow',
  description: 'A test flow'
})
```

## Customization

### Colors & Theme

Edit `tailwind.config.ts` to customize the color palette and theme variables.

### Components

All UI components are in `src/components/ui/` and can be customized or extended.

## Deployment

### Vercel (Recommended for Next.js)

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel

# Set environment variable
vercel env add NEXT_PUBLIC_API_URL
```

### Docker

```bash
# Build
docker build -t b2t-frontend .

# Run
docker run -p 3000:3000 -e NEXT_PUBLIC_API_URL=http://your-backend-url b2t-frontend
```

## Troubleshooting

### API Connection Issues

1. Verify backend is running: `curl http://localhost:8000/health`
2. Check `NEXT_PUBLIC_API_URL` in `.env.local`
3. Check browser console for CORS errors

### Build Errors

1. Clear `.next` folder: `rm -rf .next`
2. Reinstall dependencies: `rm -rf node_modules && npm install`
3. Check for TypeScript errors: `npm run lint`

## Next Steps

1. Install dependencies: `npm install`
2. Start development: `npm run dev`
3. Open http://localhost:3000
4. Start backend API on port 8000

---

Built with ❤️ using Next.js and Claude Code
