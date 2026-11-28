# agent-sync skills

Skills for AI coding agents: Claude Code, Codex, Cursor, Gemini CLI, Antigravity and anything else that reads
[Agent Skills](https://agentskills.io). Each one is a folder with a `SKILL.md` that teaches an agent how to do one
kind of work well.

## Install

With [agent-sync](https://github.com/Kasakir-AI/agent-sync):

```sh
agent-sync skill suggest              # see which skills fit the project you're in
agent-sync skill install docker-expert
agent-sync skill suggest --install --all
```

Or with the [`skills` CLI](https://www.npmjs.com/package/skills) alone, pinned to a commit you checked:

```sh
npx skills add https://github.com/Kasakir-AI/agent-sync-skills/tree/<commit>/skills/docker-expert
```

agent-sync's `skill install` pins it for you, to the commit its catalog was reviewed at.

Add `--global` (agent-sync) or `-g` (`skills`) to install for every project instead of only the current one.

## Skills

<!-- skills:start -->
| Skill | Use it for |
|---|---|
| [cypress-e2e](skills/cypress-e2e/) | Write and debug Cypress end-to-end tests for browser workflows |
| [docker-expert](skills/docker-expert/) | Build, optimize, and troubleshoot Docker images and Compose services |
| [elixir-development](skills/elixir-development/) | Build and maintain Elixir applications with Mix, OTP, Phoenix, and Ecto |
| [eslint-config](skills/eslint-config/) | Configure ESLint for JavaScript and TypeScript, including typed linting, plugins, and custom rules |
| [express-api](skills/express-api/) | Build and maintain HTTP APIs with Express, including routing, validation, and error handling |
| [github-actions](skills/github-actions/) | Designs, secures, and troubleshoots GitHub Actions workflows |
| [go-development](skills/go-development/) | Develops and reviews Go packages, commands, and services |
| [grpc-api](skills/grpc-api/) | Designs and implements gRPC APIs with Protocol Buffers |
| [helm-charts](skills/helm-charts/) | Authors, validates, and upgrades Helm charts for Kubernetes |
| [jest-testing](skills/jest-testing/) | Writes and debugs Jest tests for JavaScript and TypeScript |
| [kubernetes-orchestration](skills/kubernetes-orchestration/) | Deploy, configure, and troubleshoot Kubernetes workloads and services |
| [makefile](skills/makefile/) | Write and debug GNU Make build rules, dependency graphs, and recipes |
| [markdown-a11y](skills/markdown-a11y/) | Write and review Markdown for accessible rendered documentation |
| [php-development](skills/php-development/) | Develop and maintain PHP applications with Composer, typed code, and automated tests |
| [pinned-tag](skills/pinned-tag/) | Pin GitHub Actions and reusable workflows to verified commits |
| [postgresql-development](skills/postgresql-development/) | Guides PostgreSQL schema design, query tuning, and database operations |
| [prettier-formatting](skills/prettier-formatting/) | Configures Prettier and verifies consistent formatting across editors, hooks, and CI |
| [qwik-development](skills/qwik-development/) | Guides development of resumable Qwik apps and server-backed routes |
| [rails-development](skills/rails-development/) | Guides Rails application development across controllers, Active Record, and Active Job |
| [ruby-development](skills/ruby-development/) | Guides Ruby application, library, and gem development |
| [solidjs-development](skills/solidjs-development/) | Build and debug SolidJS interfaces and SolidStart routes using fine-grained reactivity |
| [swift-ios-development](skills/swift-ios-development/) | Build and maintain Swift apps with SwiftUI, UIKit, structured concurrency, and Swift Package Manager |
| [tensorflow-ml](skills/tensorflow-ml/) | Train, evaluate, and export TensorFlow models with Keras and tf.data |
| [testing-library](skills/testing-library/) | Test web interfaces with Testing Library queries, user interactions, and async assertions |
| [zig-development](skills/zig-development/) | Build, test, and migrate Zig systems code with explicit memory ownership and error handling |
<!-- skills:end -->

agent-sync's catalog also suggests skills from other makers, such as Angular, Vercel, Cloudflare and Anthropic.
Those install from their makers' own repositories, each pinned to the commit that was reviewed.

## How a skill is laid out

```
skills/docker-expert/
├── SKILL.md            name, description, and the instructions an agent follows
├── references/         longer examples the instructions link to
└── assets/             files the skill copies, such as templates
```

`SKILL.md` stays short. It covers the decisions, checks and common mistakes an agent needs while working, and links
to `references/` for longer examples.

## Contributing

Improvements and new skills are welcome as pull requests. A good skill:

- does one kind of work, and its description says what it does and when to use it
- has `name` matching its folder name, lowercase words joined by hyphens
- gives advice that holds for current versions, and safe examples: no secrets in files, no disabled TLS
- keeps `SKILL.md` short and moves long examples into `references/`
- links only to files inside its own folder

Check your change before opening a pull request:

```sh
python3 scripts/check_skills.py
python3 scripts/update_readme.py
```

## License

[MIT](LICENSE). Some skills started from other MIT-licensed work; see [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).
