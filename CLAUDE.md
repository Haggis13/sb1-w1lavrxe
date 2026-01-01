# CLAUDE.md - AI Assistant Guide

This document provides comprehensive guidance for AI assistants working with this codebase.

## Project Overview

**Project Name:** Smartinkasso Bolt Import
**Type:** React + TypeScript + Vite Web Application
**Template Origin:** Bolt.new (bolt-vite-react-ts)
**Current State:** Fresh starter template ready for development

### Tech Stack

- **Frontend Framework:** React 18.3.1 (functional components, hooks)
- **Language:** TypeScript 5.5.3 (strict mode)
- **Build Tool:** Vite 5.4.2
- **Styling:** Tailwind CSS 3.4.1 (utility-first)
- **Icons:** Lucide React 0.344.0
- **Backend/Database:** Supabase 2.57.4 (installed but not yet configured)
- **Linting:** ESLint 9.9.1 with TypeScript and React plugins

## Directory Structure

```
/home/user/sb1-w1lavrxe/
├── .bolt/                    # Bolt.new configuration
│   ├── config.json          # Template identifier
│   └── prompt               # Design guidelines
├── src/                     # Source code
│   ├── main.tsx            # Application entry point
│   ├── App.tsx             # Main App component
│   ├── index.css           # Global CSS with Tailwind directives
│   └── vite-env.d.ts       # Vite type definitions
├── index.html              # HTML entry point
├── package.json            # Dependencies and scripts
├── vite.config.ts          # Vite configuration
├── tailwind.config.js      # Tailwind configuration
├── postcss.config.js       # PostCSS configuration
├── eslint.config.js        # ESLint configuration (flat config)
├── tsconfig.json           # TypeScript root config
├── tsconfig.app.json       # TypeScript app config
└── tsconfig.node.json      # TypeScript build tools config
```

### Expected Structure as Project Grows

```
src/
├── components/             # React components (create as needed)
│   ├── ui/                # Reusable UI components
│   └── features/          # Feature-specific components
├── lib/                   # Utility functions and configs
│   └── supabase.ts       # Supabase client (to be created)
├── hooks/                 # Custom React hooks
├── types/                 # TypeScript type definitions
├── styles/                # Additional CSS if needed
└── App.tsx               # Main application component
```

## Development Workflows

### Available Scripts

```bash
npm run dev        # Start development server (Vite dev server)
npm run build      # Build for production
npm run preview    # Preview production build locally
npm run lint       # Run ESLint on codebase
npm run typecheck  # Run TypeScript type checking without emitting files
```

### Development Server

- Default URL: `http://localhost:5173`
- Hot Module Replacement (HMR) enabled via Vite
- React Fast Refresh for instant component updates

### Build Process

1. **Type Checking:** Run `npm run typecheck` before building
2. **Linting:** Run `npm run lint` to check code quality
3. **Production Build:** `npm run build` outputs to `dist/`
4. **Preview Build:** `npm run preview` to test production build locally

### Git Workflow

- Branch: `claude/claude-md-mjv9p1w07mnoi87k-bQ8wS`
- Commit changes with clear, descriptive messages
- Push to branch: `git push -u origin claude/claude-md-mjv9p1w07mnoi87k-bQ8wS`

## Key Conventions and Patterns

### TypeScript Configuration

**Strict Mode Enabled:**
- All strict type checking options are active
- No implicit `any` types
- Strict null checks enforced
- No unused locals or parameters allowed (configurable)

**Module System:**
- ES Modules (ESM) throughout (`"type": "module"` in package.json)
- Import statements use `.tsx`, `.ts`, `.jsx`, `.js` extensions implicitly

### React Patterns

**Component Style:**
- Use functional components exclusively
- Leverage React 18 hooks (useState, useEffect, useContext, etc.)
- Components should be typed with TypeScript interfaces/types
- Default export for page/feature components, named exports for utilities

**Example Component Structure:**
```typescript
import { useState } from 'react';
import { Icon } from 'lucide-react';

interface MyComponentProps {
  title: string;
  onAction?: () => void;
}

export default function MyComponent({ title, onAction }: MyComponentProps) {
  const [state, setState] = useState<string>('');

  return (
    <div className="flex items-center gap-2">
      <Icon className="w-5 h-5" />
      <h1 className="text-xl font-bold">{title}</h1>
    </div>
  );
}
```

### Styling Conventions

**Tailwind CSS Guidelines:**
- Use utility classes exclusively in JSX
- Follow mobile-first responsive design (`sm:`, `md:`, `lg:`, etc.)
- Avoid custom CSS unless absolutely necessary
- Global styles only in `src/index.css`

**Common Patterns:**
- Layout: `flex`, `grid`, `container`
- Spacing: `p-4`, `m-2`, `gap-4`, `space-x-2`
- Typography: `text-xl`, `font-bold`, `text-gray-700`
- Colors: Use Tailwind color palette (e.g., `bg-blue-500`, `text-red-600`)

**Example:**
```tsx
<div className="container mx-auto px-4 py-8">
  <div className="flex flex-col md:flex-row gap-4">
    <button className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 transition">
      Click Me
    </button>
  </div>
</div>
```

### Icon Usage

**Lucide React (Preferred):**
- Import icons from `lucide-react`
- DO NOT install additional icon packages
- Lucide provides comprehensive icon coverage

**Example:**
```typescript
import { Home, User, Settings, ChevronRight } from 'lucide-react';

<Home className="w-6 h-6 text-blue-500" />
```

### Supabase Integration (To Be Implemented)

**Setup Pattern:**
1. Create `src/lib/supabase.ts`:
```typescript
import { createClient } from '@supabase/supabase-js';

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL;
const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY;

export const supabase = createClient(supabaseUrl, supabaseAnonKey);
```

2. Create `.env` file (gitignored):
```
VITE_SUPABASE_URL=your_supabase_url
VITE_SUPABASE_ANON_KEY=your_anon_key
```

3. Use in components:
```typescript
import { supabase } from './lib/supabase';

// Query example
const { data, error } = await supabase
  .from('table_name')
  .select('*');
```

### State Management

**Current Approach:**
- React hooks for local state (`useState`, `useReducer`)
- Context API for shared state (create as needed)
- No global state library installed

**If Global State Needed:**
- Consider Zustand, Jotai, or React Context depending on complexity
- Keep state management simple and close to usage

### Code Organization

**File Naming:**
- Components: PascalCase (e.g., `UserProfile.tsx`, `Button.tsx`)
- Utilities: camelCase (e.g., `formatDate.ts`, `apiHelpers.ts`)
- Hooks: camelCase with `use` prefix (e.g., `useAuth.ts`, `useFetch.ts`)
- Types: PascalCase with `.types.ts` suffix (e.g., `User.types.ts`)

**Import Order:**
1. React and third-party libraries
2. Internal components and utilities
3. Types and interfaces
4. Styles (if any)

```typescript
// External
import { useState, useEffect } from 'react';
import { User, Mail } from 'lucide-react';

// Internal
import Button from './components/ui/Button';
import { formatDate } from './lib/utils';

// Types
import type { UserProfile } from './types/User.types';
```

## Design Philosophy (from .bolt/prompt)

When developing features, follow these principles:

1. **Beautiful Designs:** Create aesthetically pleasing, production-worthy interfaces
2. **Fully Featured:** Build complete, functional features, not minimal placeholders
3. **Minimal Dependencies:** Use existing tools (Tailwind, Lucide) before installing new packages
4. **Modern React:** Leverage React 18 features and hooks
5. **Type Safety:** Maintain strict TypeScript compliance

## Common Tasks for AI Assistants

### Adding a New Component

1. Create file in `src/components/` (or appropriate subdirectory)
2. Define TypeScript interface for props
3. Implement functional component with proper typing
4. Use Tailwind classes for styling
5. Import and use Lucide icons as needed
6. Export component (default or named based on usage)

### Setting Up Supabase

1. Create `src/lib/supabase.ts` with client initialization
2. Add environment variables to `.env` (not committed)
3. Create types for database schema in `src/types/`
4. Implement data fetching hooks in `src/hooks/`

### Adding a New Page/Route

1. Install React Router if not present: `npm install react-router-dom`
2. Create page component in `src/pages/` or `src/components/pages/`
3. Set up routing in `App.tsx`
4. Add navigation with Lucide icons

### Implementing Forms

1. Consider using React Hook Form: `npm install react-hook-form`
2. Create form component with proper TypeScript types
3. Style with Tailwind utility classes
4. Validate inputs and handle errors
5. Integrate with Supabase for data submission

### Error Handling

1. Use TypeScript's type system to prevent errors
2. Implement try-catch for async operations
3. Display user-friendly error messages
4. Log errors for debugging (console.error)

## Code Quality Standards

### Linting

- ESLint configured with TypeScript and React recommended rules
- React Hooks rules enforced
- React Refresh rules for HMR compatibility
- Run `npm run lint` before committing

### Type Checking

- Strict TypeScript mode enabled
- All props, state, and functions must be typed
- Avoid `any` type unless absolutely necessary
- Run `npm run typecheck` regularly

### Code Style

- Functional components only
- Hooks for state and side effects
- Props destructuring in component parameters
- Clear, descriptive variable and function names
- JSX should be clean and readable (extract complex logic)

## Environment Variables

**Vite Environment Variables:**
- Prefix with `VITE_` to expose to client-side code
- Access via `import.meta.env.VITE_VARIABLE_NAME`
- Store sensitive keys in `.env` (gitignored)
- Never commit API keys or secrets

**Example `.env`:**
```
VITE_SUPABASE_URL=https://xxx.supabase.co
VITE_SUPABASE_ANON_KEY=xxx
VITE_API_URL=https://api.example.com
```

## Testing (To Be Set Up)

Recommended testing stack:
- Vitest (Vite-native test runner)
- React Testing Library
- Playwright or Cypress for E2E

**Installation:**
```bash
npm install -D vitest @testing-library/react @testing-library/jest-dom jsdom
```

## Performance Considerations

**Vite Configuration:**
- `lucide-react` is excluded from dependency optimization
- Keep this exclusion to prevent build issues

**React Performance:**
- Use `memo()` for expensive components
- Use `useMemo()` and `useCallback()` when appropriate
- Lazy load routes and large components with `React.lazy()`

**Bundle Size:**
- Monitor with `npm run build` output
- Tree-shake unused code
- Import icons individually from Lucide

## Deployment

**Build Output:**
- Production build creates optimized files in `dist/`
- All assets are hashed for cache busting
- TypeScript is transpiled to JavaScript

**Recommended Platforms:**
- Vercel (zero-config for Vite)
- Netlify
- Cloudflare Pages
- Any static hosting service

**Environment Variables on Deployment:**
- Set `VITE_*` variables in platform settings
- Rebuild when environment variables change

## Troubleshooting

### Common Issues

**Issue: Type errors in strict mode**
- Solution: Properly type all props, state, and function parameters
- Avoid `any` types

**Issue: Tailwind classes not applying**
- Check `tailwind.config.js` content paths include your files
- Ensure `@tailwind` directives are in `src/index.css`
- Restart dev server after Tailwind config changes

**Issue: Environment variables not accessible**
- Ensure variables are prefixed with `VITE_`
- Restart dev server after changing `.env`
- Check `.env` file is in project root

**Issue: ESLint errors**
- Run `npm run lint` to see all errors
- Fix React Hook dependency arrays
- Ensure no unused variables or imports

## Resources

- [React Documentation](https://react.dev)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)
- [Vite Guide](https://vitejs.dev/guide/)
- [Tailwind CSS Docs](https://tailwindcss.com/docs)
- [Lucide Icons](https://lucide.dev/icons)
- [Supabase Docs](https://supabase.com/docs)

## Quick Reference

**Create New Component:**
```bash
# In src/components/
touch MyComponent.tsx
```

**Install New Dependency:**
```bash
npm install package-name
npm install -D dev-package-name  # Dev dependency
```

**Check Code Quality:**
```bash
npm run typecheck  # TypeScript errors
npm run lint       # ESLint errors
npm run build      # Production build test
```

**Vite Dev Server:**
```bash
npm run dev        # Start at http://localhost:5173
```

---

**Last Updated:** 2026-01-01
**Project Status:** Fresh starter template, ready for feature development
**Next Steps:** Configure Supabase, build core features, implement routing
