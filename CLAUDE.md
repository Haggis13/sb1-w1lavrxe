# CLAUDE.md - AI Assistant Development Guide

## Project Overview

This is a **React + TypeScript + Vite** web application with **Tailwind CSS** for styling and **Supabase** for backend services. The project was initially created with Bolt.new and uses modern web development tooling and best practices.

**Project Name:** Smartinkasso Bolt Import
**Project ID:** sb1-w1lavrxe
**Tech Stack:** React 18, TypeScript 5.5, Vite 5.4, Tailwind CSS 3.4, Supabase

---

## Repository Structure

```
sb1-w1lavrxe/
├── .bolt/                  # Bolt.new configuration files
│   ├── config.json         # Bolt configuration
│   └── prompt              # Bolt prompt template
├── src/                    # Source code directory
│   ├── App.tsx             # Main application component
│   ├── main.tsx            # Application entry point
│   ├── index.css           # Global styles (Tailwind imports)
│   └── vite-env.d.ts       # Vite type definitions
├── index.html              # HTML entry point
├── package.json            # Dependencies and scripts
├── vite.config.ts          # Vite configuration
├── tsconfig.json           # TypeScript root configuration
├── tsconfig.app.json       # TypeScript app configuration
├── tsconfig.node.json      # TypeScript node configuration
├── eslint.config.js        # ESLint configuration
├── tailwind.config.js      # Tailwind CSS configuration
├── postcss.config.js       # PostCSS configuration
└── README.md               # Project README
```

---

## Tech Stack Details

### Core Framework
- **React 18.3.1** - UI library with modern hooks and concurrent features
- **TypeScript 5.5.3** - Static type checking
- **Vite 5.4.2** - Fast build tool and dev server

### Styling
- **Tailwind CSS 3.4.1** - Utility-first CSS framework
- **PostCSS** - CSS processing
- **Autoprefixer** - Automatic vendor prefixing

### Backend
- **Supabase 2.57.4** - Backend-as-a-Service (Database, Auth, Storage)

### UI Components
- **Lucide React 0.344.0** - Icon library (excluded from optimization in Vite config)

### Development Tools
- **ESLint 9.9.1** - Code linting
- **TypeScript ESLint** - TypeScript-specific linting rules
- **React Hooks ESLint Plugin** - React hooks rules enforcement
- **React Refresh** - Fast refresh during development

---

## Development Workflows

### Available Scripts

```bash
# Start development server (default port: 5173)
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Run ESLint
npm run lint

# Type check without emitting files
npm run typecheck
```

### Development Process

1. **Starting Development:**
   - Run `npm run dev` to start the Vite dev server
   - The app will be available at `http://localhost:5173`
   - Hot Module Replacement (HMR) is enabled for instant updates

2. **Before Committing:**
   - Run `npm run typecheck` to ensure no TypeScript errors
   - Run `npm run lint` to check for linting issues
   - Fix any errors before committing

3. **Building for Production:**
   - Run `npm run build` to create optimized production build
   - Output will be in the `dist/` directory
   - Use `npm run preview` to test the production build locally

---

## Key Conventions

### TypeScript Configuration

The project uses **strict TypeScript settings**:

- **Strict mode enabled** - All strict type-checking options are on
- **No unused locals** - Prevents unused local variables
- **No unused parameters** - Prevents unused function parameters
- **No fallthrough cases** - Requires break/return in switch statements
- **Target: ES2020** - Modern JavaScript features
- **Module: ESNext** - Latest module system
- **JSX: react-jsx** - New JSX transform (no need to import React)

### Code Style

#### ESLint Rules
- Uses **recommended TypeScript ESLint** rules
- **React Hooks rules** enforced (exhaustive deps, etc.)
- **React Refresh** - Only export components from `.tsx` files (constants allowed)
- Ignores `dist/` directory

#### File Naming
- **Components:** PascalCase (e.g., `App.tsx`, `UserProfile.tsx`)
- **Utilities/Helpers:** camelCase (e.g., `utils.ts`, `apiHelpers.ts`)
- **Styles:** kebab-case or camelCase (e.g., `index.css`)

#### Import Organization
- React imports first
- Third-party imports
- Local imports (components, utilities, styles)
- Type imports (if separated)

Example:
```typescript
import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import App from './App.tsx';
import './index.css';
```

### Styling Conventions

#### Tailwind CSS Usage
- **Utility-first approach** - Use Tailwind utility classes directly in JSX
- **No custom CSS** unless absolutely necessary
- **Responsive design** - Use Tailwind's responsive prefixes (`sm:`, `md:`, `lg:`, etc.)
- **Consistent spacing** - Use Tailwind's spacing scale

Example from App.tsx:
```tsx
<div className="min-h-screen bg-gray-100 flex items-center justify-center">
  <p>Start prompting (or editing) to see magic happen :)</p>
</div>
```

#### CSS Organization
- Global styles in `src/index.css` (currently only Tailwind imports)
- Component-specific styles should use Tailwind classes
- Custom CSS should be minimal and well-documented

### Component Structure

#### Functional Components
- Use **function declarations** (not arrow functions) for components
- Export components as **default exports**
- Use **TypeScript interfaces** for props

Example:
```typescript
interface AppProps {
  title?: string;
}

function App({ title }: AppProps) {
  return <div>{title}</div>;
}

export default App;
```

#### React Best Practices
- Use **React.StrictMode** (already configured in main.tsx)
- Follow **React Hooks** rules (enforced by ESLint)
- Keep components **small and focused**
- Extract reusable logic into **custom hooks**

---

## File Organization Guidelines

### Source Code Structure

```
src/
├── components/          # Reusable UI components (create as needed)
├── hooks/              # Custom React hooks (create as needed)
├── utils/              # Utility functions (create as needed)
├── types/              # TypeScript type definitions (create as needed)
├── services/           # API/Supabase services (create as needed)
├── App.tsx             # Main application component
├── main.tsx            # Entry point
└── index.css           # Global styles
```

**Note:** The project currently has a minimal structure. Create subdirectories as the application grows.

### When to Create New Files

- **Components:** Create when UI is reused or component exceeds ~100 lines
- **Hooks:** Create when stateful logic is reused across components
- **Utils:** Create when pure functions are reused across the app
- **Types:** Create when types are shared across multiple files
- **Services:** Create when interacting with external APIs or Supabase

---

## Supabase Integration

### Current Setup
- Supabase client library installed: `@supabase/supabase-js@^2.57.4`
- **No Supabase client initialized yet** in the codebase

### Setting Up Supabase (When Needed)

1. **Create `.env` file** (already in .gitignore):
```env
VITE_SUPABASE_URL=your-project-url
VITE_SUPABASE_ANON_KEY=your-anon-key
```

2. **Create Supabase client** (`src/lib/supabase.ts`):
```typescript
import { createClient } from '@supabase/supabase-js';

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL;
const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY;

export const supabase = createClient(supabaseUrl, supabaseAnonKey);
```

3. **Use in components:**
```typescript
import { supabase } from './lib/supabase';

// Example: Fetch data
const { data, error } = await supabase.from('table_name').select('*');
```

---

## Build Configuration

### Vite Configuration
- **React plugin** enabled with Fast Refresh
- **Lucide React** excluded from dependency optimization (prevents issues)
- Default build output: `dist/`

### Environment Variables
- Prefix with `VITE_` to expose to the application
- Access via `import.meta.env.VITE_YOUR_VAR`
- Store sensitive values in `.env` (already gitignored)

---

## Git Workflow

### Ignored Files
- `node_modules/` - Dependencies
- `dist/` - Build output
- `.env` - Environment variables
- IDE files (`.vscode/*`, `.idea`, etc.)
- Log files (`*.log`)

### Committing
- Ensure code passes `npm run typecheck`
- Ensure code passes `npm run lint`
- Write clear, descriptive commit messages
- Keep commits atomic and focused

---

## Common Tasks for AI Assistants

### Adding a New Component
1. Create file in `src/components/ComponentName.tsx`
2. Use TypeScript interfaces for props
3. Style with Tailwind CSS utility classes
4. Export as default
5. Import and use in App.tsx or other components

### Adding a New Page/Route
1. Install React Router: `npm install react-router-dom`
2. Create components for each page in `src/pages/`
3. Set up routing in App.tsx
4. Update navigation

### Integrating with Supabase
1. Ensure `.env` file exists with Supabase credentials
2. Create `src/lib/supabase.ts` client
3. Create service files in `src/services/` for API calls
4. Use async/await with proper error handling

### Adding New Dependencies
1. Use `npm install <package-name>` for production dependencies
2. Use `npm install -D <package-name>` for dev dependencies
3. Update CLAUDE.md if it's a significant dependency
4. Type definitions may be needed: `npm install -D @types/<package-name>`

### Debugging Type Errors
1. Run `npm run typecheck` to see all errors
2. Check `tsconfig.app.json` for strict settings
3. Ensure all imports have proper types
4. Use `// @ts-expect-error` sparingly with comments explaining why

### Optimizing Performance
1. Use React.memo() for expensive components
2. Use useMemo/useCallback for expensive computations
3. Code-split routes with React.lazy()
4. Check Vite build output for bundle size

---

## Current State

### Implemented Features
- ✅ Basic React + TypeScript setup
- ✅ Vite dev server and build configuration
- ✅ Tailwind CSS styling system
- ✅ ESLint with TypeScript support
- ✅ Strict TypeScript configuration
- ✅ Supabase client library installed

### Not Yet Implemented
- ❌ Routing (no React Router yet)
- ❌ State management (no Redux/Zustand/etc.)
- ❌ Supabase client initialization
- ❌ API service layer
- ❌ Authentication flow
- ❌ Component library
- ❌ Testing setup (no Jest/Vitest yet)

---

## AI Assistant Guidelines

### DO:
- ✅ Use TypeScript for all new files
- ✅ Follow strict type checking (no `any` types)
- ✅ Use Tailwind CSS for styling
- ✅ Keep components small and focused
- ✅ Add proper error handling
- ✅ Use descriptive variable and function names
- ✅ Follow React hooks rules
- ✅ Update this CLAUDE.md when making structural changes

### DON'T:
- ❌ Disable TypeScript strict mode
- ❌ Use `any` type without good reason
- ❌ Create custom CSS unless necessary
- ❌ Mix JavaScript and TypeScript files
- ❌ Ignore ESLint warnings
- ❌ Commit `.env` files
- ❌ Add unused dependencies
- ❌ Break existing functionality without explicit permission

### When Making Changes:
1. **Read before writing** - Always read existing files before modifying
2. **Test locally** - Run `npm run dev` to verify changes work
3. **Type check** - Run `npm run typecheck` before committing
4. **Lint** - Run `npm run lint` and fix issues
5. **Document** - Update CLAUDE.md for significant changes
6. **Explain** - Provide clear explanations of changes made

---

## Troubleshooting

### Common Issues

**TypeScript errors after adding dependency:**
- Install type definitions: `npm install -D @types/<package-name>`
- Check if the package includes its own types

**Tailwind classes not working:**
- Ensure `index.css` is imported in `main.tsx`
- Check `tailwind.config.js` content paths include your files
- Restart dev server

**Vite dev server issues:**
- Clear `node_modules/.vite` cache
- Restart dev server
- Check for port conflicts (default: 5173)

**Import errors:**
- Use `.tsx` extension in imports for TypeScript files
- Check file paths are correct
- Ensure exports match imports (default vs named)

---

## Additional Resources

- [Vite Documentation](https://vitejs.dev/)
- [React Documentation](https://react.dev/)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)
- [Tailwind CSS Documentation](https://tailwindcss.com/docs)
- [Supabase Documentation](https://supabase.com/docs)
- [Lucide React Icons](https://lucide.dev/)

---

**Last Updated:** 2025-12-06
**Maintainer:** AI Assistant (Claude)
**Version:** 1.0.0
