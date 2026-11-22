# Spot check: 10 LLM labels (RQ2 side test)

Rate each file yourself with `llm_rating/rubric.md` BEFORE reading the LLM's answer at the bottom. Write your rating next to "Your rating".
Two files (B003-28, B003-29) were flagged by the rater as close calls; the other 8 are random (seed 834), none from the hand check.

## B003-28: singuerinc/artstagram

Your rating: __yes__

**CLAUDE.md**

````text
# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Artstagram is an unofficial ArtStation client with an Instagram-inspired feed. It's a React SPA with Netlify Lambda functions as a backend proxy to the ArtStation API.

## Commands

- **Dev server:** `pnpm start` (runs client on port 1234 + lambda server on port 9000 concurrently)
- **Build:** `pnpm build` (builds both client and server for production)
- **Tests:** `pnpm test` (Vitest)
- **Watch tests:** `pnpm test:watch`
- **Single test:** `pnpm test -- --testPathPattern=<pattern>` (e.g., `pnpm test -- --testPathPattern=api.test`)

## Architecture

### Client (`src/`)
- **Bundler:** Vite
- **Stack:** React 18, TypeScript 5, styled-components 6, TanStack Router
- **Entry:** `index.html` (project root) → `src/index.tsx` → `App.tsx`
- **Routing:** Four feed views (picks, latest, trending, randomize) and a user profile route (`/user/:id`)
- **Data types:** `IArtImage.ts` defines the core ArtStation data interfaces (`IArtImage`, `IUser`, `ICover`, `Icons`)
- **Feed sorting:** `Sorting.ts` enum maps to ArtStation API sorting parameters
- **API layer:** `src/services/api.ts` makes requests to the lambda proxy endpoints

### Lambda Functions (`lambda/`)
- `projects.js` — proxies requests to `artstation.com/projects.json`
- `user-projects.js` — proxies requests to `artstation.com/users/{user}/projects.json`
- Served locally via `netlify-lambda` at `/.netlify/functions/`
- Vite's dev server proxy forwards `/.netlify` requests to the lambda server during development

### Testing
- Vitest + React Testing Library
- Tests live in `__tests__/` directories adjacent to their source files
- Test files must match `**/__tests__/*.(test|spec).(ts|tsx|js)`
- Vitest config is in `vite.config.ts` (globals, jsdom environment)

### Deployment
- Hosted on Netlify; config in `netlify.toml`
- Client builds to `dist/client`, lambda functions to `dist/server`
- SPA fallback: all routes redirect to `/index.html`
````

## B003-29: slynobody/SteamOS-wallpaper-engine-kde-plugin

Your rating: __yes__

**source/CLAUDE.md**

````text
# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Обзор проекта

Wallpaper Engine KDE Plugin — плагин для KDE Plasma 6, интегрирующий обои из Wallpaper Engine (Steam) в рабочий стол Linux. Поддерживает Scene (2D), Web и Video обои.

## Сборка

```bash
# Инициализация субмодулей (обязательно)
git submodule update --init --force --recursive

# Сборка
cmake -B build -S . -DCMAKE_BUILD_TYPE=Release
cmake --build build

# Установка
sudo cmake --install build

# Перезапуск plasmashell
systemctl --user restart plasma-plasmashell.service
```

### Standalone viewer для отладки

```bash
# В директории src/backend_scene/standalone_view/
cmake -B build -S . -DCMAKE_BUILD_TYPE=Debug
cmake --build build

# Запуск с Vulkan validation layers
./sceneviewer --valid-layer <steamapps>/common/wallpaper_engine/assets <steamapps>/workshop/content/431960/<id>/scene.pkg
```

## Архитектура

### Основные компоненты

- **src/** — C++ код QML-плагина
  - `plugin.cpp` — точка входа QML-плагина
  - `FileHelper.cpp` — нативный C++ хелпер для файловых операций (замена Python)
  - `MouseGrabber` — перехват событий мыши
  - `TTYSwitchMonitor` — мониторинг переключения TTY через D-Bus

- **src/backend_mpv/** — MPV бэкенд для видео-обоев
  - Использует libmpv для воспроизведения
  - Статическая библиотека `mpvbackend`

- **src/backend_scene/** — Vulkan рендерер для Scene обоев
  - `wescene-renderer` — основная библиотека рендеринга
  - `wescene-renderer-qml` — Qt/QML обвязка
  - Требует Vulkan 1.1+

### Подсистемы backend_scene

- **VulkanRender/** — Vulkan рендеринг и управление ресурсами
- **RenderGraph/** — автоматические зависимости между проходами
- **Scene/** — парсинг и представление сцен
- **Particle/** — система частиц
- **Audio/** — аудио через miniaudio
- **Vulkan/** — базовая Vulkan абстракция
- **WP*Parser.cpp** — парсеры форматов Wallpaper Engine (JSON, MDL, шейдеры, текстуры)

### QML UI

- **plugin/contents/ui/** — QML интерфейс настроек
  - `main.qml` — главное окно плагина
  - `config.qml` — страница конфигурации
  - `WallpaperListModel.qml` — модель списка обоев

### Сторонние библиотеки (в src/backend_scene/third_party/)

- Eigen — линейная алгебра
- glslang — компиляция GLSL в SPIR-V
- SPIRV-Reflect — рефлексия SPIR-V шейдеров
- nlohmann/json — парсинг JSON
- miniaudio — кроссплатформенное аудио

## Зависимости

### Arch Linux
```bash
sudo pacman -S extra-cmake-modules plasma-framework gst-libav ninja \
base-devel mpv qt6-declarative qt6-websockets qt6-webchannel vulkan-headers cmake lz4
```

### Fedora
```bash
sudo dnf install vulkan-headers plasma-workspace-devel kf6-plasma-devel gstreamer1-libav \
lz4-devel mpv-libs-devel qt6-qtbase-private-devel libplasma-devel \
qt6-qtwebchannel-devel qt6-qtwebsockets-devel cmake extra-cmake-modules
```

## Отладка

Логи plasmashell:
```bash
journalctl /usr/bin/plasmashell -f
# или
plasmashell --replace
```

Установить `vulkan-validation-layers` для отладки Vulkan.

## Стиль кода

- C++20
- Форматирование: `.clang-format` (4 пробела, 100 символов в строке)
- Qt6 / KF6 / Plasma 6
````

## B001-49: blacklane/kiev

Your rating: __partly__

**CLAUDE.md**

````text
# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Kiev is a comprehensive structured logging library for Ruby that produces JSON logs for distributed systems. It tracks HTTP requests across microservices, background jobs, and provides correlation IDs to trace request chains. The library integrates with Rails, Sinatra, Rack, Sidekiq, Que, Shoryuken, Kafka, Her, HTTParty, and other frameworks.

## Running Tests

### Default Test Suite
```bash
bundle exec rake
```
This runs RSpec specs, Minitest tests, and RuboCop.

### Individual Test Suites
```bash
# Run only RSpec tests
bundle exec rake spec

# Run only Minitest integration tests
bundle exec rake test

# Run only RuboCop
bundle exec rake rubocop
```

### Testing with Specific Framework Versions
The project uses gemfiles in `gemfiles/` to test against different framework versions:

```bash
# Test with a specific framework version
BUNDLE_GEMFILE=gemfiles/sidekiq_6.4.gemfile bundle install
BUNDLE_GEMFILE=gemfiles/sidekiq_6.4.gemfile bundle exec rake

# Test with Rails 6.0
BUNDLE_GEMFILE=gemfiles/rails_6.0.gemfile bundle exec rake

# Test Kafka integration
BUNDLE_GEMFILE=gemfiles/ruby_kafka.gemfile bundle exec rake
```

### Testing Que Jobs (requires Postgres)
Que tests require a Postgres database. The test suite expects the `DATABASE_URL` environment variable:

```bash
# Create test database
createdb que_test

# Run Que tests
DATABASE_URL=postgres://username:@localhost/que_test BUNDLE_GEMFILE=gemfiles/que_0.12.3.gemfile bundle exec rake
```

### Testing Sidekiq (requires Redis)
Sidekiq tests require a Redis instance running:

```bash
# Default Redis URL is redis://localhost/15
# Override if needed:
REDIS_URL=redis://localhost:6379/4 bundle exec rake
```

## Architecture

### Core Components

**Kiev::Base** (`lib/kiev/base.rb`)
- Entry point for the public API (`Kiev.event`, `Kiev.payload`, `Kiev[]`)
- Provides convenience methods for each log level (debug, info, warn, error, fatal)
- Manages the request store for per-request contextual data

**Kiev::Config** (`lib/kiev/config.rb`)
- Singleton configuration object
- Defines filtered/ignored parameters, log conditions, propagated fields
- Configurable via `Kiev.configure { |c| ... }` blocks

**Kiev::Logger** (`lib/kiev/logger.rb`)
- Custom Ruby logger that outputs JSON in production and human-readable logs in development mode
- Formatter switches based on `development_mode` config

**Kiev::RequestStore** (`lib/kiev/request_store.rb`)
- Thread-local storage for request-scoped data using the `request_store` gem
- Stores tracking_id, request_id, request_depth, tree_path, and custom fields

### Request Tracing

Kiev uses three key concepts for distributed tracing:

1. **tracking_id/request_id**: UUID that stays constant across the entire request chain
2. **request_depth**: Integer that increments with each service hop (starts at 0)
3. **tree_path**: Lexicographically sortable string that shows branching (e.g., "A", "AB", "AC", "ABA")
   - Odd letters (A, C, E) = synchronous requests
   - Even letters (B, D, F) = asynchronous jobs

### Framework Integrations

**Rack Middleware** (`lib/kiev/rack/`)
- `RequestId`: Extracts/generates tracking IDs from HTTP headers (X-Tracking-Id, X-Request-Id)
- `StoreRequestDetails`: Captures request metadata (verb, path, params, IP, user agent)
- `RequestLogger`: Logs request_finished events with duration and response details
- Stack automatically loaded via `Kiev::Rack` module or Rails Railtie

**Sidekiq** (`lib/kiev/sidekiq/`)
- Server middleware logs job_finished events
- Client middleware propagates tracking context to enqueued jobs
- Enable via `Kiev::Sidekiq.enable`
- Supports Sidekiq 4.2, 5.2, 6.4, 6.5+

**Shoryuken (SQS)** (`lib/kiev/shoryuken/`)
- Middleware for tracking SQS message processing
- Supports tree_path suffixing for fan-out scenarios (multiple queues subscribed to one SNS topic)
- Enable via `Kiev::Shoryuken.enable`

**Kafka** (`lib/kiev/kafka/`)
- `ContextInjector`: Adds Kiev context to Kafka message headers
- `ContextExtractor`: Extracts Kiev context from consumed messages
- Usage: `Kiev::Kafka.inject_context(headers)` and `Kiev::Kafka.extract_context(message)`

**Que** (`lib/kiev/que/`)
- Base job class `Kiev::Que::Job` that includes request tracing

**Her/Faraday** (`lib/kiev/her_ext/`)
- Middleware that propagates X-Request-Id and other headers to outgoing HTTP requests

**HTTParty** (`lib/kiev/httparty/`)
- Similar propagation for HTTParty-based HTTP clients

### Important Patterns

**Parameter Filtering**: Kiev filters sensitive params (password, token, credit_card_*, etc.) before logging. Configure via `config.filtered_params`.

**Eager Parameter Parsing**: Rails 6+ removed eager JSON/XML parsing. Kiev restores this behavior (enabled by default when Rails is present) to fail fast on malformed payloads. Configure via `config.eager_parameter_parsing`.

**Conditional Logging**: By default, Kiev doesn't log requests to `/ping`, `/health`, `/live`, `/ready`, or static assets. Override via `config.log_request_condition`.

**Development Mode**: Set `config.development_mode = true` for human-readable logs instead of JSON.

## File Structure

- `lib/kiev.rb` - Main entry point that conditionally requires framework integrations
- `lib/kiev/base.rb` - Public API and core functionality
- `lib/kiev/rack/` - Rack middleware components
- `lib/kiev/sidekiq/` - Sidekiq client and server middleware
- `lib/kiev/shoryuken/` - Shoryuken middleware for SQS
- `lib/kiev/kafka/` - Kafka context injection/extraction
- `lib/kiev/request_body_filter/` - Parsers for JSON, XML, form data
- `spec/` - RSpec unit tests
- `test/` - Minitest integration tests for Rails, Sinatra, Sidekiq, Her
- `gemfiles/` - Gemfiles for testing against different framework versions

## Testing Notes

- RSpec tests are in `spec/` and test individual components/units
- Minitest tests are in `test/` and test full framework integrations
- Test helper at `test/helper.rb` sets up LOG_IO and configuration
- LogHelper module provides `logs`, `log_first`, `log_last` helpers for parsing JSON logs
- Integration tests use real framework instances (Combustion for Rails, test apps for Sinatra)
- Sidekiq tests handle version differences (6.4 vs 6.5+) where BasicFetch was removed
````

## B001-35: SnapHutaoRemasteringProject/Snap.Hutao.Remastered

Your rating: __yes__

**CLAUDE.md**

````text
# CLAUDE.md — Snap Hutao Remastered

## Project Overview

Snap Hutao (胡桃工具箱) is a C# WinUI 3 desktop application (MSIX-packaged) that enhances the Genshin Impact experience on Windows without modifying the game client. This is a **remastered fork**.

- **Target:** Windows 11 22H2+, Windows 10 22H2 (Jan 2025 update)
- **Framework:** .NET 10 + Windows App SDK / WinUI 3 (XAML)
- **Language:** C# with `LangVersion=preview`, nullable enabled, unsafe blocks allowed
- **Architecture:** MVVM (CommunityToolkit.Mvvm + ObservableObject)
- **License:** MIT

## Build & Run

```bash
# Restore (solution root: src/Snap.Hutao.Remastered/Snap.Hutao.Remastered.slnx)
dotnet restore src/Snap.Hutao.Remastered/Snap.Hutao.Remastered.slnx

# Build Debug
dotnet build src/Snap.Hutao.Remastered/Snap.Hutao.Remastered.slnx -c Debug

# Run (requires Visual Studio 2022 for MSIX packaging/debug)
# Open .slnx in VS2022, set Startup Project, select x64, F5

# Run tests (test project: Snap.Hutao.Remastered.Test)
dotnet test src/Snap.Hutao.Remastered/Snap.Hutao.Remastered.slnx

# Run specific test
dotnet test src/Snap.Hutao.Remastered/Snap.Hutao.Remastered.slnx --filter "FullyQualifiedName~YourTest"
```

Prerequisites: Visual Studio 2022 with .NET desktop dev + C++ desktop dev + Windows app dev workloads, MSIX Packaging Tools.

## Repository Layout

```
.github/                  — Issue templates, workflows (alpha/canary CI), copilot-instructions.md
res/                      — Assets and misc resources
src/
  Snap.Hutao.Remastered/
    Snap.Hutao.Remastered.slnx        — Solution file (new SLNX format)
    Snap.Hutao.Remastered/            — Main app project (WinUI 3)
      Core/                — Infrastructure, DI, lifecycle, IO/Http
      Extension/           — Extension methods, helpers
      Factory/             — Factory types
      Migrations/          — EF Core migrations
      Model/               — Domain models, DTOs
      Resource/            — Icons, fonts, images, localization (.resx)
      Service/             — Business logic: metadata, git, network, background, etc.
      UI/                  — XAML views, controls, windows
      ViewModel/           — MVVM ViewModels
      Web/                 — HTTP clients, endpoints, request/response handling
      Win32/               — P/Invoke, interop
    Snap.Hutao.Remastered.Test/       — Unit tests
  Snap.Hutao.Plugin.SDK/             — Plugin SDK
```

## Key Files

- `GlobalUsing.cs` — shared global usings
- `BannedSymbols.txt` — banned API analyzers
- `.editorconfig` / `settings.xamlstyler` — coding style rules
- `Package.appxmanifest` / `Package.development.appxmanifest` — MSIX identity/capabilities
- `Bootstrap.cs` — app entry point
- `App.xaml.cs` — app startup, DI registration, lifecycle

## Architecture & Patterns

### DI
- Services registered via `[Service(ServiceLifetime.X)]` attribute + source generator
- HTTP clients via `[HttpClient(HttpClientConfiguration.X)]` attribute
- `GeneratedConstructor` partial method for constructor DI injection

### MVVM
- Views in `UI/Xaml/View/`, ViewModels in `ViewModel/`
- ViewModels extend `Abstraction.ViewModel` (ObservableObject subclass)
- Commands via `[RelayCommand]`, observable properties via `[ObservableProperty]`
- `IMessenger` for cross-component communication (InfoBarMessage, etc.)

### HTTP Layer
- `RetryHttpHandler` (DelegatingHandler) — retries up to 3× on transport errors AND server errors (5xx)
- `HttpRequestMessageBuilder` — fluent builder pattern for HTTP requests
- `TypedHttpResponse<T>` — typed response wrapper
- Response validation via `ResponseValidator` + typed validators
- All HTTP clients configured through `ServiceCollectionExtension.AddConfiguredHttpClients()`

### Metadata Initialization
- `IMetadataService` (singleton) — async init via `InitializeAsync()` + `InitializepublicAsync()`
- `GitRepositoryService` — clones/updates metadata from remote git repos
- `BackgroundActivity` — observable activity status for UI binding
- `NetworkRetryCoordinator` — network-aware retry of failed startup operations

### Localization
- Base language: Chinese (Simplified). English maintained by core team.
- New UI strings: only edit `Resource/Localization/SH.resx`. Do NOT edit other locale files.
- Prefer resource binding over hard-coded strings.

## Coding Conventions

- **MVVM first:** UI logic in ViewModels, async for I/O, avoid UI thread blocking
- **Analyzers:** EnforceCodeStyleInBuild=true, fix StyleCop/source-gen analyzer violations
- **Guard clauses:** Use `Verify.Operation()`, `ArgumentNullException.ThrowIfNull()`, etc.
- **Exception handling:** `HutaoException.Throw()` for app-specific errors; capture network exceptions gracefully
- **Async:** `ValueTask<T>` preferred; `.ConfigureAwait(false)` for background work; `SafeForget()` for fire-and-forget
- **Nullability:** Enabled; `[NotNullWhen(true)]`, `MaybeNull`, etc. used with static analysis
- **Generated code:** Source generators for DI registration, constructors, MVVM; don't hand-wire these
- **Unsafe:** `AllowUnsafeBlocks=true` — used for Win32 interop and performance-sensitive paths

## Working in This Repo

- Always build and verify analyzer warnings are clean before proposing changes
- Don't change `.appxmanifest` capabilities unless the task explicitly requires it
- Don't downgrade SDK versions or LangVersion
- Prefer existing services/patterns over introducing new singletons or global state
- Target `develop` for PRs, not `main`
- Link issues with `Fixes #123` in PR descriptions
- Keep edits scoped and minimal
````

## B001-39: aeshell/aesh

Your rating: __partly__

**CLAUDE.md**

````text
Read instructions at ~/.claude/claude.md

## Knowledge Tree (MANDATORY)

A persistent knowledge tree is maintained at ~/git/llm_knowledge/.
Full instructions are in ~/.claude/claude.md — read that file at session start.

The project name is the root directory name of this repo in lowercase (e.g., if the repo is at ~/git/Foo, the project is "foo").

**Before starting ANY work, read these files (blocking prerequisite):**
1. ~/git/llm_knowledge/<project>/rules.md
2. ~/git/llm_knowledge/<project>/hypotheses.md
3. ~/git/llm_knowledge/<project>/knowledge.md
4. ~/git/llm_knowledge/_shared/ — read rules.md in each topic folder

**After completing a task (before reporting done):**
Update ~/git/llm_knowledge/<project>/ with non-obvious insights.
If an insight applies across projects, add it to ~/git/llm_knowledge/_shared/<topic>/.
Create new _shared/ topics as needed. Update index.md if new folders are added.
Do NOT wait to be asked — update proactively when the work revealed something surprising.
````

## B003-07: oxy-hq/oxygen

Your rating: __yes__

**CLAUDE.md**

````text
# Claude Code Assistant Guidelines

## Project Overview

Oxy is a Rust workspace with a web frontend. The CLI binary lives in the `app` crate, which is the default workspace member.

### Workspace Layout

```
crates/
  app/            # CLI + HTTP server (binary, default member)
  core/           # Core platform library (published as "oxy")
  agent/          # Agent execution engine
  auth/           # Authentication and authorization
  entity/         # Sea-ORM database entity models
  migration/      # Sea-ORM database migrations
  semantic/       # Semantic query layer
  shared/         # Shared types and infrastructure
  workflow/       # Workflow orchestration
  thread/         # Conversation / thread management
  project/        # Project and workspace management
  globals/        # Global semantics registry
  omni/           # Omni integration
  a2a/            # A2A protocol server
  infrastructure/llm/
    anthropic/    # Anthropic LLM provider
    gemini/       # Google Gemini provider
    ollama/       # Ollama provider
    openai/       # OpenAI provider
    oxy-llm/      # Unified LLM abstraction
web-app/          # Frontend (Vite + React + TypeScript)
```

### Key Technical Details

- **Rust edition:** 2024
- **MSRV:** 1.92.0
- **Async runtime:** Tokio
- **Database ORM:** Sea-ORM (PostgreSQL)
- **HTTP framework:** Axum
- **Frontend:** Vite + React + TypeScript + pnpm

## Build Guidelines

**NEVER build in release mode** - Always use debug builds:

- ✅ `cargo build`
- ✅ `cargo check`
- ✅ `cargo run`
- ❌ `cargo build --release`

Release builds take significantly longer and are only needed for production distributions.

**Filter build output** - Always pipe `cargo check` / `cargo build` through grep to reduce output noise:

- ✅ `cargo check 2>&1 | grep -E "^(error|warning\[)"`
- ✅ `cargo build 2>&1 | grep -E "^(error|warning\[)"`
- This filters out progress lines, notes, and help suggestions, keeping only actionable errors and warnings.

## Testing Guidelines

**Use cargo nextest for running tests** - Always use `cargo nextest` instead of `cargo test`:

- ✅ `cargo nextest run`
- ✅ `cargo nextest run -p oxy-app`
- ❌ `cargo test` (don't use)

Nextest provides faster, more reliable test execution with better output and parallel execution.

### Testing the CLI

After making changes to CLI commands:

```bash
# Build in debug mode
cargo build

# Test using the debug binary
./target/debug/oxy <command>
```

### Running specific tests

```bash
# Run all tests in a package
cargo nextest run -p oxy-app

# Run a specific test file
cargo nextest run --test serve

# Run a specific test by name
cargo nextest run test_internal_port_disabled
```

## Code Style and Conventions

### Rust

- Follow standard `rustfmt` formatting (run `cargo fmt`).
- Address `clippy` warnings — CI runs `cargo clippy --profile ci --workspace`.
- Use **Conventional Commits**: `feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `build:`, `chore:`.
- Prefer `thiserror` / `OxyError` for error types — look at existing patterns in `oxy_shared::errors`.
- Use `tracing` for logging (`info!`, `warn!`, `debug!`), not `println!` in library crates.
- CLI user-facing output uses the `StyledText` trait from `oxy::theme` (`.text()`, `.success()`, `.error()`, `.tertiary()`, `.secondary()`).

### Frontend (web-app)

- Uses pnpm, not npm or yarn. Always use `pnpm exec <tool>` not `npx <tool>`.
- Lint/format with Biome: `pnpm exec biome check --write <file>` to auto-fix.
- `pnpm run dev` for development, `pnpm build` for production.

## Database

- **Development:** Oxy auto-starts an embedded PostgreSQL instance. Data is stored in `~/.local/share/oxy/postgres_data/`.
- **Custom/Production:** Set `OXY_DATABASE_URL` environment variable.
- **Migrations:** Run automatically on startup. Manual: `cargo run --bin migration`.
- **Entity models** are in the `entity` crate, migrations in `migration`.

## Docker (oxy start)

The `oxy start` command manages Docker containers programmatically via the `bollard` crate (not docker-compose).

- **PostgreSQL** container: `oxy-postgres` (volume: `oxy-postgres-data`)
- **ClickHouse** container (enterprise): `oxy-clickhouse` (volume: `oxy-clickhouse-data`)
- **OTel Collector** container (enterprise): `oxy-otel-collector`
- Enterprise services run on the `oxy-enterprise` Docker network.
- Use `oxy start --clean` to remove all containers and volumes before starting fresh.

## Product Context (Web UI)

@product-context.md

## Common Pitfalls

- Do not use `--release` for local development or CI checks.
- Do not use `println!` in library code — use `tracing` macros instead.
- Do not add new crates without adding them to the workspace `Cargo.toml` members list.
- Do not commit `.env` files or secrets.
````

**product-context.md**

````text
# Product Context

This file is read by the bot at startup and injected into every Claude API call.
Fill it in to help Claude ask smarter clarifying questions and correctly identify
which component a bug affects. The more specific, the better.

---

## Product Overview

Oxy is an AI-powered data analytics platform that lets teams query databases,
build automated reports, and visualize data through natural language. Users
connect data sources (DuckDB, PostgreSQL, warehouses, semantic layer), ask
questions in a chat interface where AI agents generate and execute SQL, then
view streamed results. Teams can also define reusable multi-step Workflows
(YAML-based automation procedures), build configuration-driven Data Apps
(dashboards with charts and tables), and directly edit all project files in
a built-in Developer Portal IDE.

---

## Main Pages / Features

- **Home** (`/`) — Primary chat panel. Users type a question, select an AI agent, pick a mode (Ask / Build / Workflow), and submit. The agent streams back responses with SQL artifacts and formatted answers. Starting a conversation creates a new Thread and redirects to it.
- **Thread Detail** (`/threads/:id`) — Shows the full conversation history for a thread, renders agent messages with artifacts (SQL blocks, tables, charts), and provides a follow-up input for continuing the conversation. Streaming can be cancelled with a Stop button.
- **Threads** (`/threads`) — Paginated list of all past conversation threads. Supports item-per-page selection, bulk select mode (checkboxes), and navigation into individual threads.
- **Workflows** (`/workflows/:id`) — Displays a YAML-defined workflow as a visual node diagram. Users click Run to execute it; step status is shown on each node (pending → running → success/failure). Output logs and result blocks appear below the diagram.
- **Apps** (`/apps/:id`) — Runs a YAML-configured Data App automatically on load. Renders a dashboard composed of: Markdown blocks, Data Tables, Line Charts, Bar Charts, Pie Charts, interactive Controls (select dropdowns, date pickers, toggles), and multi-column Row layouts. Controls trigger re-execution of dependent SQL tasks.
- **Developer Portal / IDE** (`/ide`, `/ide/:filePath`) — Monaco-based code editor for all Oxy project files. Sidebar has two modes:
  - **Files** — raw file tree (folders: `workflows/`, `agents/`, `example_sql/`, `generated/`; root files: `config.yml`, `semantics.yml`, etc.)
  - **Objects** — files grouped by type: Agents, Procedures (Workflows), Semantic Layer, Apps
  - Supports open, edit, save (with unsaved-changes indicator), breadcrumb navigation, and undo/redo.
- **Context Graph** (`/context-graph`) — Visual graph showing relationships between data objects (agents, tables, semantic views, workflows). Provides an overview of how project entities connect.
- **Sidebar** (persistent) — Navigation links (Home, Threads, Context Graph, Developer Portal), recent thread list, workflow shortcuts, and app shortcuts.

---

## Key Components / Concepts

- **Chat Panel** — The central Q&A widget on the Home page. Contains: question textarea, Agent Selector (dropdown of available agents), mode toggle (Ask / Build / Workflow), Submit button, and Stop button during streaming.
- **Agent** — A named AI assistant defined by a `.agent.yml` file. Agents have tools (primarily `execute_sql`), a system prompt, and a target model. Built-in agents include `duckdb`, `_routing`, and optionally `semantic`.
- **Thread** — A persisted conversation (question + agent responses). Created when the user first submits from the Home page; accessible from the sidebar or Threads list.
- **Agent Message / Artifact** — Within a thread, agent responses contain free-text (`agent-response-text`) and structured artifacts (`agent-artifact`). The `execute_sql` artifact kind shows the SQL query the agent ran.
- **Workflow** — A multi-step automation procedure defined in `.workflow.yml`. Steps are visualized as diagram nodes with colored status borders (emerald = success). Triggered from the workflow page (Run button) or from chat (Workflow mode).
- **Data App** — A YAML-configured dashboard (`.app.yml`) with `tasks` (SQL queries) and `display` (visualization blocks). Runs automatically on page load; controls re-trigger tasks on change.
- **Semantic Layer** — Powered by [airlayer](https://github.com/oxy-hq/airlayer), an in-process Rust semantic engine. Schema defined in `.view.yml` / `.topic.yml` files. `airlayer` compiles these definitions into dialect-specific SQL with automatic join resolution, fan-out protection via CTEs, and multi-dialect support (Postgres, DuckDB, BigQuery, Snowflake, etc.). Exposed to the `semantic` agent. Managed via the IDE's Objects → Semantic Layer group.
- **Developer Portal (IDE)** — Monaco editor + file browser. Two sidebar tabs: Files (raw tree) and Objects (type-grouped). Save button appears only when there are unsaved changes.
- **Context Graph** — Node/edge graph visualizing relationships between Oxy entities.
- **Streaming** — Agent responses are delivered as a server-sent event stream. A loading spinner shows while streaming; a Stop button cancels in-flight requests, which results in an "🔴 Operation cancelled" message.

---

## Common Bug Areas

- **Agent selector loading** — The agent selector button briefly shows empty text or "undefined" before agents load from the API. Tests guard against this but it can surface as a race condition in the UI.
- **Streaming cancellation** — The Stop button must cleanly cancel the SSE stream and surface the "Operation cancelled" message. Edge cases: stop mid-chunk, stop immediately after submit, or stop during follow-up.
- **Follow-up input re-enablement** — After streaming completes or is cancelled, the follow-up textarea should become enabled. It can remain disabled if the stream doesn't close cleanly.
- **Workflow node status borders** — Success/failure state is communicated via CSS border color on diagram nodes. Border color not updating is a common rendering bug when the event stream finishes out of order.
- **App auto-run** — Data Apps run immediately on load with no manual trigger. Failures here are silent if the task API call errors but the UI doesn't surface the error state.
- **IDE save button state** — The save button should appear only when there are unsaved changes and disappear after a successful save. It can get stuck visible or hidden due to editor state sync issues.
- **IDE Objects mode grouping** — Agents, Procedures, Semantic Layer, and Apps groups must all render correctly. Missing groups usually indicate a file-discovery or YAML-parse error in the backend.
- **Sidebar thread list staleness** — The sidebar shows recent threads fetched at load. After creating a new thread it may not appear in the list without a refresh.
- **Workflow mode in chat** — Requires selecting a workflow from the workflow selector dropdown before submitting. The selector and the title input have separate validation states that can desync.
- **Context Graph load** — The graph container and "Context Graph Overview" text are the key indicators of a successful load. The graph can silently fail to render if the backend entity graph is empty or malformed.

---

## Design System — Brand Color Scale

The primary color is **Blue-500 `#3550FF`**. CSS variable `--primary` is set to this value in both light and dark mode. Use Tailwind's `text-primary`, `bg-primary`, `border-primary` etc. wherever possible.

| Token | Hex | Usage |
| --- | --- | --- |
| Blue-100 | `#D7DCFF` | Highlights, subtle backgrounds |
| Blue-200 | `#AEB9FF` | Emphasis, tinted surfaces |
| Blue-300 | `#8696FF` | Secondary emphasis |
| Blue-400 | `#5D73FF` | Hover states in dark mode (brighter = more visible) |
| **Blue-500** | **`#3550FF`** | **Primary — all key actions, `--primary` variable** |
| Blue-600 | `#2A40CC` | Gradient bottom stop, hover in light mode |
| Blue-700 | `#203099` | Deep shadows, pressed states |
| Blue-800 | `#152066` | Very deep accents |
| Blue-900 | `#0B1033` | Shadow color (`shadow-[#0B1033]/40`) |

### Usage rules examples

- Use `--primary` / `text-primary` / `bg-primary` for interactive brand elements.
- For gradient buttons: `from-[#3550FF] to-[#2A40CC]` with `hover:from-[#5D73FF] hover:to-[#3550FF]` (brighter hover for dark-mode visibility).
- Avoid Blue-600–900 for text on dark backgrounds (insufficient contrast).
- Git action buttons: **brand blue** for Commit & Push and Open PR (both use the same Blue-500→600 gradient), **amber** for conflicts. Emerald is reserved for workflow node success indicators only.
````

## B001-32: QuantGeekDev/mcp-framework

Your rating: __partly__

**CLAUDE.md**

````text
# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

mcp-framework is a TypeScript framework for building Model Context Protocol (MCP) servers. It provides an opinionated architecture with automatic directory-based discovery for tools, resources, and prompts. The framework is used as a dependency in other projects (similar to Express.js) and runs from node_modules.

## Development Commands

### Build and Watch
```bash
npm run build          # Compile TypeScript to dist/
npm run watch          # Watch mode for development
```

### Testing
```bash
npm test                    # Run all tests
npm run test:watch          # Run tests in watch mode
npm run test:coverage       # Run tests with coverage report
```

### Linting and Formatting
```bash
npm run lint            # Run ESLint
npm run lint:fix        # Run ESLint with auto-fix
npm run format          # Format code with Prettier
```

### Local Development with yalc
```bash
npm run dev:pub         # Build and publish to yalc for local testing
```

### CLI Commands (for projects using the framework)
```bash
mcp create <project-name>           # Create new MCP server project
mcp add tool <tool-name>            # Add a new tool
mcp add prompt <prompt-name>        # Add a new prompt
mcp add resource <resource-name>    # Add a new resource
mcp validate                        # Validate tool schemas
mcp-build                          # Build project (used in build scripts)
```

## Architecture

### Core Components

1. **MCPServer** ([src/core/MCPServer.ts](src/core/MCPServer.ts))
   - Main server class that orchestrates everything
   - Handles capability detection (tools, prompts, resources)
   - Manages transport configuration (stdio, SSE, HTTP stream)
   - Loads and validates tools/prompts/resources on startup
   - Resolves basePath from config or process.argv[1] or process.cwd()

2. **Loaders** ([src/loaders/](src/loaders/))
   - ToolLoader, PromptLoader, ResourceLoader
   - Automatically discover and load implementations from directories
   - Look for files in `<basePath>/tools`, `<basePath>/prompts`, `<basePath>/resources`
   - Load from compiled JS in dist/ (not from src/)

3. **Base Classes**
   - **MCPTool** ([src/tools/BaseTool.ts](src/tools/BaseTool.ts)) - Base for all tools
   - **BasePrompt** ([src/prompts/BasePrompt.ts](src/prompts/BasePrompt.ts)) - Base for prompts
   - **BaseResource** ([src/resources/BaseResource.ts](src/resources/BaseResource.ts)) - Base for resources

4. **Transport Layer** ([src/transports/](src/transports/))
   - stdio: Standard input/output (default)
   - SSE: Server-Sent Events transport
   - HTTP Stream: HTTP-based streaming with session management

### Tool Schema System

The framework uses Zod schemas with **mandatory descriptions** for all fields:

```typescript
const schema = z.object({
  message: z.string().describe("Message to process"),  // Description is required
  count: z.number().optional().describe("Optional count")
});

class MyTool extends MCPTool {
  name = "my_tool";
  description = "Tool description";
  schema = schema;

  async execute(input: MCPInput<this>) {
    // input is fully typed from schema
  }
}
```

**Validation occurs at multiple levels:**
- Build-time: `npm run build` validates all schemas
- Development: `defineSchema()` helper validates immediately
- Standalone: `mcp validate` command
- Runtime: Server validates on startup

Missing descriptions will cause build failures. Skip with `MCP_SKIP_TOOL_VALIDATION=true` (not recommended).

### Path Resolution

Since mcp-framework runs from node_modules:
- `basePath` is resolved from config, process.argv[1], or process.cwd()
- Loaders search for tools/prompts/resources relative to basePath
- Framework code uses `import.meta.url` for its own files
- Projects using the framework have tools/prompts/resources in their own directory structure

## Key Technical Details

### Module System
- ESM modules (type: "module" in package.json)
- TypeScript config: module="Node16", moduleResolution="Node16"
- All imports use .js extensions (even for .ts files)
- Jest configured for ESM with ts-jest

### Authentication

The framework supports three authentication providers for SSE and HTTP Stream transports:

#### OAuth 2.1 Authentication (Recommended for Production)

OAuth 2.1 authentication per MCP specification (2025-06-18) with RFC compliance:

**Components:**
- **OAuthAuthProvider** ([src/auth/providers/oauth.ts](src/auth/providers/oauth.ts)): Main provider implementing AuthProvider interface
- **JWTValidator** ([src/auth/validators/jwt-validator.ts](src/auth/validators/jwt-validator.ts)): Async JWT validation with JWKS support
- **IntrospectionValidator** ([src/auth/validators/introspection-validator.ts](src/auth/validators/introspection-validator.ts)): OAuth token introspection (RFC 7662)
- **ProtectedResourceMetadata** ([src/auth/metadata/protected-resource.ts](src/auth/metadata/protected-resource.ts)): RFC 9728 metadata generation

**Metadata Endpoint:**
- Path: `/.well-known/oauth-protected-resource`
- Public (no auth required)
- Returns authorization server URLs and resource identifier
- Automatically served by SSE and HTTP Stream transports when OAuth is configured

**Token Validation Strategies:**

1. **JWT Validation** (recommended for performance):
   - Fetches public keys from JWKS endpoint
   - Validates: signature, expiration, audience, issuer, nbf
   - JWKS key caching for 15 minutes (configurable)
   - Supports RS256 and ES256 algorithms
   - Fast: ~5-10ms per request (cached keys)

2. **Token Introspection** (recommended for real-time revocation):
   - Calls authorization server's introspection endpoint (RFC 7662)
   - Validates: active status, expiration, audience, issuer
   - Caches results for 5 minutes (configurable)
   - Allows immediate token revocation
   - Slower: ~20-50ms per request (cached)

**Security Features:**
- Tokens must be in Authorization header (Bearer scheme)
- Tokens in query strings rejected automatically (security requirement)
- Audience validation prevents token reuse across services
- WWW-Authenticate challenges per RFC 6750
- Comprehensive logging of authentication events

**Configuration Example:**
```typescript
import { OAuthAuthProvider } from 'mcp-framework';

// JWT validation
const provider = new OAuthAuthProvider({
  authorizationServers: ['https://auth.example.com'],
  resource: 'https://mcp.example.com',
  validation: {
    type: 'jwt',
    jwksUri: 'https://auth.example.com/.well-known/jwks.json',
    audience: 'https://mcp.example.com',
    issuer: 'https://auth.example.com'
  }
});

// Token introspection
const provider = new OAuthAuthProvider({
  authorizationServers: ['https://auth.example.com'],
  resource: 'https://mcp.example.com',
  validation: {
    type: 'introspection',
    audience: 'https://mcp.example.com',
    issuer: 'https://auth.example.com',
    introspection: {
      endpoint: 'https://auth.example.com/oauth/introspect',
      clientId: 'mcp-server',
      clientSecret: process.env.CLIENT_SECRET
    }
  }
});
```

**Integration:** Works with Auth0, Okta, AWS Cognito, Azure AD/Entra ID, and any RFC-compliant OAuth 2.1 server. See [docs/OAUTH.md](docs/OAUTH.md) for detailed setup guides.

#### JWT Authentication (Simple Token-Based)

- **JWTAuthProvider**: Token-based auth with configurable algorithms (HS256, RS256, etc.)
- Simpler than OAuth, suitable for internal services
- No automatic metadata endpoint

#### API Key Authentication

- **APIKeyAuthProvider**: Simple key-based auth
- Good for development and testing
- Not recommended for production

#### Custom Authentication

- **AuthProvider interface**: Implement custom authentication logic
- Async authenticate method returns boolean or AuthResult with claims
- getAuthError method provides error responses

### Transport Features
- **SSE**: CORS configuration, optional auth on endpoints
- **HTTP Stream**:
  - Response modes: "batch" (default) or "stream"
  - Session management with configurable headers
  - Stream resumability for missed messages
  - Batch request/response support

### CLI Templates
The CLI uses templates ([src/cli/templates/](src/cli/templates/)) to scaffold new projects and components. These templates are used by the `mcp create` and `mcp add` commands.

### Logging
- Logger utility in [src/core/Logger.ts](src/core/Logger.ts)
- Environment variables:
  - `MCP_ENABLE_FILE_LOGGING`: Enable file logging (default: false)
  - `MCP_LOG_DIRECTORY`: Log directory (default: "logs")
  - `MCP_DEBUG_CONSOLE`: Show debug messages in console (default: false)

## Testing

Tests are in the `tests/` directory with the pattern `*.test.ts`. The project uses Jest with ts-jest for ESM support. Run tests with:
- `NODE_OPTIONS='--experimental-vm-modules' jest`
- Or use npm scripts: `npm test`, `npm run test:watch`, `npm run test:coverage`

## Important Notes

- All tool schema fields must have descriptions (enforced at build time)
- The framework is meant to be used as a dependency, not modified directly
- When testing locally, use `yalc` for linking instead of npm link
- Transport layer is pluggable - choose stdio (default), SSE, or HTTP stream based on use case
- Server performs validation on startup - tools with invalid schemas will prevent server start
````

## B003-04: noshishiRust/leptos-daisyui-rs

Your rating: __yes__

**CLAUDE.md**

````text
# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A Rust library providing type-safe, reactive wrappers for daisyUI 5 components for the Leptos web framework. Currently implements all 62 daisyUI components with 100% coverage. Primarily designed for CSR (Client-Side Rendering) with WASM target.

## Development Commands

### Main Library

```bash
# Format code
cargo fmt

# Format with leptosfmt (required for CI - specific Leptos formatter)
leptosfmt .

# Check formatting
leptosfmt --check .

# Lint with clippy
cargo clippy -- -D warnings
```

### Demo Application

```bash
cd demo

# Install Node.js dependencies (required for Tailwind CSS build)
npm ci

# Development server (Trunk build tool)
trunk serve

# Production build
trunk build --release
```

## Component Architecture

Each component follows a consistent structure:

```
src/components/{component_name}/
├── mod.rs           # Module exports
├── component.rs     # Component implementation
└── style.rs         # Style enums (Color, Size, Shape, etc.)
```

### Component Implementation Pattern

1. **Props**: All props use `Signal<T>` for reactivity with `#[prop(optional, into)]`
2. **Style Enums**: Implement `as_str()` method returning CSS class strings
3. **Class Merging**: Use `merge_classes!` macro with `ClassAttributes` utility
4. **Spread Attributes**: Full support for Leptos spread attributes (`attr:`, `class:`, `style:`, `on:`, `prop:`)
5. **Node References**: Components expose `NodeRef<T>` for DOM access

Example from Button component (src/components/button/component.rs):
```rust
#[component]
pub fn Button(
    #[prop(optional, into)] color: Signal<ButtonColor>,
    #[prop(optional, into)] node_ref: NodeRef<HTMLButton>,
    #[prop(optional, into)] class: &'static str,
    children: Children,
) -> impl IntoView {
    view! {
        <button
            node_ref=node_ref
            class=move || {
                merge_classes!("btn", color.get().as_str(), class)
            }
        >
            {children()}
        </button>
    }
}
```

### Style Enum Pattern

All style enums in `style.rs` follow this pattern:

```rust
#[derive(Clone, Debug, Default)]
pub enum ComponentColor {
    #[default]
    Default,
    // ... variants
}

impl ComponentColor {
    pub fn as_str(&self) -> &'static str {
        match self {
            ComponentColor::Default => "",
            ComponentColor::Neutral => "component-neutral",
            // ...
        }
    }
}
```

## CSS Integration

The library uses Tailwind CSS v4 with daisyUI plugin. CSS classes are inlined using `@source` directives:

```css
@import "tailwindcss";
@plugin "daisyui";
@source "../src/**/*.rs";

/* Include specific component classes */
@source inline("btn btn-neutral btn-primary ...");
```

All daisyUI classes are available in `stytles/daisyui-components.css` for full inclusion.

## Documentation System

Component documentation in `doc/components/` follows a structured format:
- Props tables with types and defaults
- Style variants and enums
- Collapsible code examples (`<details>`/`<summary>`)
- Accessibility guidelines
- Best practices

## Key Dependencies

- **leptos 0.8**: Core web framework
- **Rust 2024 edition**

## CI/CD

GitHub Actions workflow (`.github/workflows/rust.yml`):
- Installs `leptosfmt` via `cargo install leptosfmt`
- Runs `leptosfmt --check .` for formatting
- Runs `cargo clippy -- -D warnings` for linting

Vercel deployment configured via `.github/workflows/depoly.yml`.

## Adding New Components

When adding a new daisyUI component:

1. Create directory: `src/components/{component_name}/`
2. Implement `mod.rs`, `component.rs`, `style.rs` following existing patterns
3. Export from `src/components/mod.rs`
4. Add CSS classes to documentation comment
5. Add markdown documentation in `doc/components/{component_name}.md`
6. Run `leptosfmt .` to format
7. Update `README.md` implementation table
````

## B001-20: MarcusOtter/discord-needle

Your rating: __yes__

**CLAUDE.md**

````text
# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Needle is a Discord bot that automatically creates threads in configured channels. It's written in TypeScript using discord.js and follows an ES modules pattern with strict type checking.

## Development Commands

### Building and Running

- `npm run build` - Compile TypeScript to JavaScript (output: `dist/`)
- `npm start` - Build and run the bot
- `npm run deploy` - Deploy slash commands to Discord (required after command changes)
- `npm run undeploy` - Remove slash commands from Discord

### Code Quality

- `npm run lint` - Run ESLint checks
- `npm run lint:fix` - Auto-fix ESLint issues
- `npm run prettier` - Run Prettier checks
- `npm run prettier:fix` - Auto-fix Prettier issues
- `npm run tsc` - Run TypeScript type checks
- `npm run knip` - Check for unused code with Knip

### Environment Setup

Copy `.env.example` to `.env` and configure:

- `DISCORD_API_TOKEN` - Bot token from Discord Developer Portal
- `CONFIGS_PATH` - Optional path for per-guild config files (defaults to `./configs`)

## Architecture

### Dependency Injection Pattern

The bot uses **ObjectFactory** (composition root) for dependency management:

- Creates all services and passes dependencies via constructor injection
- Acts as a Service Locator for commands, buttons, modals, and event listeners
- Central `NeedleBot` instance coordinates all bot operations

### Core Components

**NeedleBot** (`src/NeedleBot.ts`)

- Main bot orchestrator wrapping the Discord client
- Manages dynamic imports of commands, buttons, modals, and event listeners
- Provides centralized error handling and logging
- Public API for retrieving commands, buttons, and modals by name/ID

**ConfigService** (`src/services/ConfigService.ts`)

- Per-guild configuration stored as JSON files in `./configs/` directory
- File-based persistence using guild ID as filename (e.g., `123456789.json`)
- In-memory caching for performance
- Merges guild-specific settings with defaults from `NeedleConfig.defaultConfig`

**ThreadCreationService** (`src/services/ThreadCreationService.ts`)

- Core business logic for automatic thread creation
- Handles thread naming with regex support and variable replacement
- Manages thread reply messages, buttons, and status reactions
- Cooldown enforcement via `CooldownService` for Discord rate limiting

### Dynamic Import System

Commands, buttons, modals, and event listeners are discovered at runtime:

- **Commands** (`src/commands/*.ts`) - Extend `NeedleCommand`, registered as slash commands
- **Buttons** (`src/buttons/*.ts`) - Extend `NeedleButton`, handle button interactions
- **Modals** (`src/modals/*.ts`) - Extend `NeedleModal`, handle modal submissions
- **Event Listeners** (`src/eventListeners/*.ts`) - Extend `NeedleEventListener`, respond to Discord events

Each type is dynamically imported by its respective `DynamicImportService` which scans directories and instantiates classes as needed.

### File Naming Conventions

- Commands use kebab-case (e.g., `auto-thread.ts`)
- Custom IDs for buttons/modals should match their filename
- Event listener names must match Discord.js event names (e.g., `messageCreate`)

### Configuration Storage

Guild configs are JSON files containing:

- `threadChannels[]` - Array of `AutothreadChannelConfig` defining per-channel auto-thread rules
- `settings{}` - Overrides for default messages and emojis
- Only non-default values are persisted to reduce file size

## Key Patterns

### Adding a New Command

1. Create `src/commands/command-name.ts` extending `NeedleCommand`
2. Define `name`, `description`, `category` properties
3. Implement `execute(context: InteractionContext)` method
4. Optional: Add `addOptions(builder)` for slash command parameters
5. Optional: Set `defaultPermissions` for permission requirements
6. Run `npm run deploy` to register with Discord

### Adding a New Event Listener

1. Create `src/eventListeners/eventName.ts` extending `NeedleEventListener`
2. Set `name` to Discord.js event name (e.g., `"messageCreate"`)
3. Set `runType` to `ListenerRunType.EveryTime` or `ListenerRunType.OnlyOnce`
4. Implement `handle(args: ClientEvents[EventName])` method
5. Restart bot to load the new listener

### Variable Replacement System

The `MessageVariables` class provides template variable replacement:

- `$USER_MENTION`, `$USER_NICKNAME`, `$CHANNEL_MENTION`, etc.
- Used in thread titles, reply messages, and button labels
- Supports regex extraction with `$REGEXRESULT` placeholder

## Code Style

- ESLint config requires double quotes, enforces strict equality (`===`)
- No console logging restrictions - use freely for debugging
- TypeScript strict mode enabled with null checks
- Max 4 nested callbacks, max 2 statements per line
- Prefer `const` over `let`, no `var` allowed

## Discord.js Specifics

### Permission Handling

- Bot requires: View Channels, Send Messages, Send Messages in Threads, Create Public Threads, Read Message History
- Commands check both bot and user permissions via `hasPermissionToExecuteHere()`
- Permission overrides support per-guild, per-channel, per-role, and per-user configurations

### Memory Optimization

The bot uses aggressive caching limits (see `ObjectFactory.createDiscordClient()`):

- Most managers limited to 1 cached item per guild
- 10-minute sweep intervals to clear old cache entries
- Essential for bots in many servers to prevent memory issues

### Rate Limiting

Thread rename operations are rate-limited by Discord (2 renames per 10 minutes):

- Tracked by `CooldownService` to prevent API errors
- Always check `bot.isAllowedToRename(threadId)` before renaming
````

## B003-44: vo1dee/PsychochauffeurBot

Your rating: ___yes_

**docs/CLAUDE.md**

````text
# CLAUDE.md - PsychochauffeurBot Guidelines

## Commands
- **Run bot**: `python main.py`
- **Run tests**: `pytest tests/`
- **Run specific test**: `pytest tests/test_bot.py::TestBot::test_extract_urls`
- **Lint code**: `flake8 .`
- **Typecheck**: None (project doesn't use static typing tools yet)

## Code Style
- **Imports**: Group by standard lib → third-party → local modules
- **Formatting**: 4-space indentation, line length ~100 chars
- **Types**: Use type hints (List, Optional, etc.) on function parameters and returns
- **Naming**: PascalCase for classes, snake_case for functions/variables, UPPER_SNAKE_CASE for constants
- **Error handling**: Use specific exceptions, log errors with context, propagate when necessary
- **Docstrings**: Use triple-quotes with concise function/class descriptions
- **Logging**: Use appropriate logger (general_logger, chat_logger, error_logger)
- **Async**: Use async/await for I/O operations, handle exceptions properly
- **Project structure**: Keep modules organized by functionality

## Developer Notes
- Always log errors with context information
- Add type hints to new code
- Use consistent error handling patterns
- Follow existing patterns for new modules
````

---

# LLM answers (read after rating)

| ID | LLM rating | Reason |
|---|---|---|
| B003-28 | Yes | States the test convention that tests live in __tests__ and must match a set pattern. |
| B003-29 | Yes | Code style states C++20 and .clang-format settings (4 spaces, 100 columns). |
| B001-49 | Partly | Lists test and RuboCop commands without instructing their use; mostly architecture. |
| B001-35 | Yes | Coding conventions and a rule to build and clear analyzer warnings before proposing changes. |
| B001-39 | No | Only pointers to external knowledge files. |
| B003-07 | Yes | Rules to run cargo fmt, address clippy warnings, use tracing instead of println and follow the error patterns. |
| B001-32 | Yes | States conventions such as mandatory schema descriptions and .js import extensions, plus architecture. |
| B003-04 | Yes | Defines component implementation patterns and says to run leptosfmt when adding components. |
| B001-20 | Yes | Code style section (ESLint rules, strict mode, const) and naming conventions plus architecture. |
| B003-44 | Yes | Code style rules, such as adding type hints and logging errors with context. |