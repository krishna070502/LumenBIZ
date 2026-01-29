# LumenBiz Frontend

Multi-Agent AI Business Services Platform - Next.js Frontend

## 🚀 Quick Start

```bash
# Install dependencies
npm install

# Copy environment file
cp .env.local.example .env.local

# Start development server
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

## 📁 Project Structure

```
frontend/
├── src/
│   ├── app/                    # Next.js App Router
│   │   ├── layout.tsx          # Root layout
│   │   └── page.tsx            # Main page
│   ├── components/
│   │   ├── chat/               # Chat interface
│   │   │   └── ChatInterface.tsx
│   │   ├── profile/            # Business profile form
│   │   │   └── BusinessProfileForm.tsx
│   │   ├── agents/             # Agent visualization
│   │   └── common/             # Shared components
│   ├── lib/
│   │   └── api.ts              # API client
│   ├── styles/
│   │   ├── globals.css         # Design system
│   │   ├── components.css      # Component styles
│   │   ├── chat.css            # Chat layout
│   │   └── profile.css         # Profile form
│   ├── hooks/                  # Custom React hooks
│   └── types/
│       └── api.ts              # TypeScript types
├── public/                     # Static assets
└── package.json
```

## 🎨 Design System

The frontend uses a custom dark theme with:

- **Colors**: Gradient-based primary/secondary with subtle glows
- **Typography**: Inter font family
- **Components**: Glass-morphism cards, gradient buttons
- **Animations**: Smooth transitions and micro-interactions

### Design Tokens

```css
--color-primary-500: #0ea5e9;  /* Primary Blue */
--color-secondary-500: #d946ef; /* Purple */
--color-accent-500: #10b981;    /* Green */
--bg-primary: #0a0a0f;          /* Dark background */
```

## 🔌 API Integration

The frontend connects to the FastAPI backend:

```typescript
import { consultAdvisors } from '@/lib/api';

const response = await consultAdvisors({
  query: "I want to start a cloud kitchen in Bangalore",
  country: "India",
  state: "Karnataka",
  city: "Bangalore",
  budget: 1000000,
});
```

## 📱 Components

### ChatInterface

Main chat interface with:
- Sidebar showing all 8 AI agents
- Message bubbles with markdown support
- Agent activity visualization
- Roadmap display
- Quick prompt suggestions

### BusinessProfileForm

Multi-step form for:
- Goal selection (Start/Grow/Optimize/Exit)
- Business idea description
- Industry and type selection
- Location (India states)
- Budget slider

## 🧪 Development

```bash
# Run development server
npm run dev

# Run linter
npm run lint

# Run type checking
npm run type-check

# Build for production
npm run build
```

## 📝 License

Proprietary - All rights reserved
