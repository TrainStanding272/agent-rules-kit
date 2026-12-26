(function (globalScope) {
  "use strict";

  const STACK_DATA = {
    python: {
      label: "Python",
      overview: "Python 3.12+, pytest, ruff, typed public functions.",
      commands: [
        "Install: `python3 -m pip install -r requirements.txt`",
        "Lint: `ruff check .`",
        "Test: `pytest -q`",
      ],
      defaultTest: "pytest -q",
      conventions: [
        "Use type hints on public functions and return types.",
        "Prefer the Python standard library before adding third-party packages.",
        "Handle specific exceptions instead of bare `except:` blocks.",
      ],
      dirs: [
        "`src/`: Core Python modules and entry points.",
        "`tests/`: Automated tests run with `pytest -q`.",
      ],
    },
    "node-typescript": {
      label: "Node / TypeScript",
      overview: "Node.js 22 LTS, TypeScript strict mode, ESLint.",
      commands: [
        "Install: `pnpm install --frozen-lockfile` (or `npm ci`)",
        "Type check: `npx tsc --noEmit`",
        "Lint: `npm run lint`",
        "Test: `npm test`",
      ],
      defaultTest: "npm test",
      conventions: [
        "Keep `\"strict\": true` enabled in `tsconfig.json` and avoid implicit `any`.",
        "Validate external inputs at API, env, and CLI boundaries.",
        "Prefer Node 22 built-ins (`fetch`, `node:test`, `node:crypto`) over extra packages.",
      ],
      dirs: [
        "`src/`: TypeScript source code.",
        "`tests/`: Unit and integration tests.",
      ],
    },
    "react-nextjs": {
      label: "React / Next.js",
      overview: "React 19, Next.js App Router, Server Components by default.",
      commands: [
        "Lint: `npm run lint`",
        "Type check: `npx tsc --noEmit`",
        "Build: `npm run build`",
      ],
      defaultTest: "npm run build",
      conventions: [
        "Keep components accessible (semantic HTML, labels, keyboard focus, contrast).",
        "Never expose private secrets through `NEXT_PUBLIC_*` environment variables.",
        "Verify mobile (375px) and desktop layouts for UI changes.",
      ],
      dirs: [
        "`src/app/`: App Router pages, layouts, and route handlers.",
        "`src/components/`: Reusable UI components.",
      ],
    },
    go: {
      label: "Go",
      overview: "Go 1.22+, Go modules, `gofmt`, `go vet`, `go test -race`.",
      commands: [
        "Format check: `gofmt -l .`",
        "Vet: `go vet ./...`",
        "Test: `go test -race ./...`",
        "Build: `go build ./...`",
      ],
      defaultTest: "go test -race ./...",
      conventions: [
        "Wrap returned errors with `fmt.Errorf(\"context: %w\", err)`.",
        "Pass `context.Context` first on I/O, network, and database functions.",
        "Set explicit timeouts on HTTP clients and servers.",
      ],
      dirs: [
        "`cmd/`: CLI and server entry points.",
        "`internal/`: Private application packages.",
      ],
    },
    "docker-compose": {
      label: "Docker / Compose",
      overview: "Docker, Compose v2, pinned base images, non-root containers.",
      commands: [
        "Validate: `docker compose config --quiet`",
        "Build: `docker compose build`",
        "Health: `docker compose ps`",
      ],
      defaultTest: "docker compose config --quiet",
      conventions: [
        "Pin base image tags instead of `:latest` and run processes as non-root `USER`.",
        "Never bake `.env` or secrets into `ENV`, `ARG`, or `COPY` image layers.",
        "Bind internal-only ports to `127.0.0.1` and include healthchecks.",
      ],
      dirs: [
        "`Dockerfile`: Multi-stage image build definition.",
        "`compose.yml`: Service definitions, ports, and healthchecks.",
      ],
    },
  };

  function parseList(raw) {
    return String(raw || "")
      .split(",")
      .map((item) => item.trim())
      .filter(Boolean);
  }

  function normalizeConfig(input) {
    const selected = Array.isArray(input.stacks) && input.stacks.length > 0
      ? input.stacks.filter((s) => STACK_DATA[s])
      : ["python"];
    const stacks = selected.length > 0 ? selected : ["python"];
    return {
      repoName: (input.repoName || "my-project").trim() || "my-project",
      repoSummary: (input.repoSummary || "Software repository with automated checks and agent safety rules.").trim(),
      customTestCmd: (input.customTestCmd || "").trim(),
      stacks,
      noSecrets: input.noSecrets !== false,
      testBeforeCommit: input.testBeforeCommit !== false,
      diffCap: input.diffCap !== false,
      maxLines: Math.max(50, parseInt(input.maxLines, 10) || 400),
      maxFiles: Math.max(1, parseInt(input.maxFiles, 10) || 15),
      allowedCmds: parseList(input.allowedCmds),
      bannedCmds: parseList(input.bannedCmds),
    };
  }

  function generateFiles(rawConfig) {
    const cfg = normalizeConfig(rawConfig || {});
    const stackObjs = cfg.stacks.map((id) => STACK_DATA[id]);
    const stackLabels = stackObjs.map((s) => s.label).join(", ");
    const testCommands = cfg.customTestCmd
      ? [cfg.customTestCmd]
      : Array.from(new Set(stackObjs.map((s) => s.defaultTest)));

    const setupLines = [];
    stackObjs.forEach((s) => {
      if (stackObjs.length > 1) {
        setupLines.push(`### ${s.label}`);
      }
      s.commands.forEach((c) => setupLines.push(`- ${c}`));
    });
    if (cfg.customTestCmd) {
      setupLines.push(`- Custom verification: \`${cfg.customTestCmd}\``);
    }

    const guardLines = [];
    if (cfg.noSecrets) {
      guardLines.push("- **No secrets in commits:** Never commit `.env`, API keys, tokens, or private keys. Use `.env.example` for placeholders.");
    }
    if (cfg.testBeforeCommit) {
      guardLines.push(`- **Test before commit:** Run ${testCommands.map((c) => `\`${c}\``).join(" and ")} before committing or opening a PR.`);
    }
    if (cfg.diffCap) {
      guardLines.push(`- **Diff-size cap:** Keep PRs focused under ${cfg.maxLines} changed lines and ${cfg.maxFiles} files. Split unrelated changes.`);
    }
    if (cfg.allowedCmds.length > 0) {
      guardLines.push(`- **Allowed shell commands:** ${cfg.allowedCmds.map((c) => `\`${c}\``).join(", ")}.`);
    }
    if (cfg.bannedCmds.length > 0) {
      guardLines.push(`- **Banned shell commands:** ${cfg.bannedCmds.map((c) => `\`${c}\``).join(", ")}.`);
    }

    const conventionLines = [];
    stackObjs.forEach((s) => {
      s.conventions.forEach((c) => conventionLines.push(`- [${s.label}] ${c}`));
    });

    const agentsMd = [
      `# AGENTS.md (${cfg.repoName})`,
      "",
      "## Project Overview",
      `- Repository: \`${cfg.repoName}\``,
      `- Summary: ${cfg.repoSummary}`,
      `- Stacks: ${stackLabels}`,
      "",
      "## Setup & Verification Commands",
      ...setupLines,
      "",
      "## Safety Guardrails",
      ...(guardLines.length ? guardLines : ["- Review every change carefully before merging."]),
      "",
      "## Coding Conventions",
      ...conventionLines,
      "",
      "## Pull Request Checklist",
      "1. Changes stay strictly within the requested scope.",
      cfg.testBeforeCommit
        ? `2. Verification passes (${testCommands.map((c) => `\`${c}\``).join(", ")}).`
        : "2. Changes have been manually reviewed.",
      cfg.noSecrets
        ? "3. Zero secrets, `.env` files, or debug logs committed."
        : "3. No stray temporary files committed.",
      "",
    ].join("\n");

    const claudeHardRules = [];
    if (cfg.noSecrets) {
      claudeHardRules.push("- Never read, echo, or commit `.env` files, tokens, or private keys.");
    }
    if (cfg.testBeforeCommit) {
      claudeHardRules.push(`- Never mark work done until ${testCommands.map((c) => `\`${c}\``).join(" and ")} pass.`);
    }
    if (cfg.diffCap) {
      claudeHardRules.push(`- Keep changes under ${cfg.maxLines} lines and ${cfg.maxFiles} files per PR unless asked otherwise.`);
    }
    if (cfg.bannedCmds.length > 0) {
      claudeHardRules.push(`- Never run banned commands: ${cfg.bannedCmds.map((c) => `\`${c}\``).join(", ")}.`);
    }

    const claudeMd = [
      `# CLAUDE.md (${cfg.repoName})`,
      "",
      "Use this file together with `AGENTS.md` when working in this repository.",
      "",
      "## Workflow",
      "1. Read the target files and existing tests before making edits.",
      "2. Make the smallest clean change that solves the problem.",
      `3. Run ${testCommands.map((c) => `\`${c}\``).join(" and ")} after edits.`,
      "4. Keep commit messages and PR notes short and in plain English.",
      "",
      "## Hard Rules",
      ...(claudeHardRules.length ? claudeHardRules : ["- Stay inside repository scope."]),
      "",
      "## Stacks",
      ...stackObjs.map((s) => `- **${s.label}:** ${s.overview}`),
      "",
    ].join("\n");

    const dirLines = [];
    const seenDirs = new Set();
    stackObjs.forEach((s) => {
      s.dirs.forEach((d) => {
        if (!seenDirs.has(d)) {
          seenDirs.add(d);
          dirLines.push(`- ${d}`);
        }
      });
    });

    const llmsTxt = [
      `# ${cfg.repoName}`,
      "",
      `> ${cfg.repoSummary}`,
      "",
      "## Docs",
      "- [README](README.md): Setup, usage, and local commands.",
      "- [AGENTS](AGENTS.md): Stack conventions, verification commands, and safety guardrails.",
      "- [CLAUDE](CLAUDE.md): Short workflow rules for AI coding agents.",
      "",
      "## Key Locations",
      ...dirLines,
      "",
      "## Stacks",
      `- ${stackLabels}`,
      "",
      "## Optional",
      "- [Changelog](CHANGELOG.md): Release notes and version history.",
      "- [Contributing](CONTRIBUTING.md): Pull request standards.",
      "",
    ].join("\n");

    return {
      "AGENTS.md": agentsMd,
      "CLAUDE.md": claudeMd,
      "llms.txt": llmsTxt,
    };
  }

  // Export for Node-based smoke tests
  if (typeof module !== "undefined" && module.exports) {
    module.exports = { STACK_DATA, generateFiles };
  }

  // Browser UI bootstrap
  if (typeof document === "undefined") {
    return;
  }

  const state = {
    activeFile: "AGENTS.md",
    files: {},
  };

  function readConfigFromDom() {
    const stackBoxes = Array.from(document.querySelectorAll('input[name="stack"]:checked'));
    return {
      repoName: document.getElementById("repo-name").value,
      repoSummary: document.getElementById("repo-summary").value,
      customTestCmd: document.getElementById("custom-test-cmd").value,
      stacks: stackBoxes.map((el) => el.value),
      noSecrets: document.getElementById("guard-secrets").checked,
      testBeforeCommit: document.getElementById("guard-tests").checked,
      diffCap: document.getElementById("guard-diff-cap").checked,
      maxLines: document.getElementById("max-lines").value,
      maxFiles: document.getElementById("max-files").value,
      allowedCmds: document.getElementById("allowed-cmds").value,
      bannedCmds: document.getElementById("banned-cmds").value,
    };
  }

  function render() {
    const cfg = readConfigFromDom();
    const diffFields = document.getElementById("diff-cap-fields");
    diffFields.style.opacity = cfg.diffCap ? "1" : "0.45";

    const hint = document.getElementById("stack-hint");
    if (cfg.stacks.length === 0) {
      hint.textContent = "Defaulting to Python until at least one stack is selected.";
    } else {
      hint.textContent = `${cfg.stacks.length} stack${cfg.stacks.length === 1 ? "" : "s"} selected.`;
    }

    state.files = generateFiles(cfg);
    const content = state.files[state.activeFile] || "";
    const lineCount = content.trimEnd().split("\n").length;

    document.getElementById("active-filename").textContent = state.activeFile;
    document.getElementById("preview-stats").textContent = `${lineCount} lines`;
    document.getElementById("preview-code").textContent = content;
  }

  function triggerDownload(filename, content) {
    const blob = new Blob([content], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 500);
  }

  function init() {
    const inputSelector = "input, textarea";
    document.querySelectorAll(inputSelector).forEach((el) => {
      el.addEventListener("input", render);
      el.addEventListener("change", render);
    });

    document.querySelectorAll(".tab").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".tab").forEach((b) => {
          b.classList.remove("active");
          b.setAttribute("aria-selected", "false");
        });
        btn.classList.add("active");
        btn.setAttribute("aria-selected", "true");
        state.activeFile = btn.dataset.file;
        render();
      });
    });

    const copyBtn = document.getElementById("btn-copy");
    copyBtn.addEventListener("click", async () => {
      const content = state.files[state.activeFile] || "";
      try {
        await navigator.clipboard.writeText(content);
      } catch (_err) {
        const ta = document.createElement("textarea");
        ta.value = content;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        ta.remove();
      }
      const prev = copyBtn.textContent;
      copyBtn.textContent = "Copied!";
      setTimeout(() => { copyBtn.textContent = prev; }, 1400);
    });

    document.getElementById("btn-download").addEventListener("click", () => {
      triggerDownload(state.activeFile, state.files[state.activeFile] || "");
    });

    document.getElementById("btn-download-all").addEventListener("click", () => {
      ["AGENTS.md", "CLAUDE.md", "llms.txt"].forEach((name, idx) => {
        setTimeout(() => triggerDownload(name, state.files[name] || ""), idx * 180);
      });
    });

    render();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})(typeof window !== "undefined" ? window : globalThis);
