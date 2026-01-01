# Nordstolz Pages Automation

A production-ready desktop application for WordPress page content automation with SEO optimization, built with Tauri + React.

## Features

- **WXR Import**: Parse WordPress export files and extract pages
- **LLM Integration**: Use Ollama for content analysis and generation
- **SEO Gate**: 10-dimension SEO scoring with 90/100 threshold
- **Elementor Export**: Generate Porto-first widget templates
- **Preview & Edit**: Review and manually adjust content before export
- **Batch Processing**: Concurrent job queue with retry logic

## Project Structure

```
nordstolz-pages-automation/
├── apps/
│   └── desktop/           # Tauri + React desktop app
│       ├── src/           # React components
│       ├── src-tauri/     # Rust backend
│       └── ...
├── packages/
│   └── core/              # TypeScript engine
│       └── src/
│           ├── wxr/       # WXR parser & builder
│           ├── llm/       # Ollama client & prompts
│           ├── seo/       # SEO analyzer & gate
│           ├── elementor/ # Elementor generator
│           ├── queue/     # Job queue
│           ├── output/    # Output generators
│           └── engine/    # Main orchestrator
└── tests/                 # Vitest tests
```

## Requirements

- Node.js >= 18
- pnpm >= 8
- Rust (for Tauri)
- Ollama running locally (http://127.0.0.1:11434)

## Installation

```bash
# Install dependencies
pnpm install

# Build core package
pnpm --filter @nordstolz/core build
```

## Development

```bash
# Start desktop app in dev mode
pnpm dev

# Or start just the frontend
pnpm --filter @nordstolz/desktop dev
```

## Build

```bash
# Build everything
pnpm build

# Build Tauri app
pnpm tauri build
```

## Testing

```bash
# Run tests
pnpm test
```

## How It Works

### 1. Import

- Drag & drop a WordPress WXR export (.xml)
- App parses and extracts pages only (not products)
- Original slugs are preserved 100%

### 2. Processing

Each page goes through:

1. **Analyze**: LLM evaluates current content, returns JSON with scores
2. **Enhance**: LLM generates improved content based on analysis
3. **Gate**: Content is scored across 10 SEO dimensions
4. **Regenerate**: If score < 90, retry up to 3 times

### 3. SEO Gate (10 Dimensions)

| Dimension | Weight |
|-----------|--------|
| Title SEO | 10 |
| Meta Description (150-160, CTA) | 10 |
| H1 Quality | 10 |
| Heading Hierarchy | 10 |
| Content Depth (>=2500 chars) | 10 |
| Keyword Integration | 10 |
| Search Intent Match | 10 |
| Internal Linking | 10 |
| Readability (Mobile) | 10 |
| E-E-A-T Signals | 10 |

**Total: 100 | Threshold: 90**

### 4. Output

For each passed page, generates:

```
output/<slug>/
├── <slug>.wxr.xml        # WordPress import
├── <slug>.elementor.json # Elementor template
├── content.md            # Human-readable content
└── gate.md               # SEO score breakdown
```

Plus a summary report:
```
output/report.md
```

## Generated Files

### WXR XML

- `wp:post_type` = page
- `wp:post_name` = original slug
- `wp:status` = publish
- Elementor meta included
- Rank Math SEO meta included

### Elementor JSON

- Containers only (flexbox)
- Porto widgets first priority
- Fallback to Elementor core
- Mobile-first responsive

## Configuration

### Settings Panel

- **Ollama URL**: Default `http://127.0.0.1:11434`
- **Model**: Select from available models
- **Temperature**: 0-2 (default 0.7)
- **Max Tokens**: 256-32768 (default 4096)
- **Concurrency**: 1-10 (default 3)
- **SEO Threshold**: Locked at 90

### Persistent Storage

Settings are saved to localStorage and persist across sessions.

## Tech Stack

- **Frontend**: React + TypeScript + Tailwind CSS
- **Desktop**: Tauri (Rust)
- **State**: Zustand
- **XML**: xmlbuilder2 + fast-xml-parser
- **Testing**: Vitest
- **Build**: tsup + Vite

## License

MIT
