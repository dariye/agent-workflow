import { describe, expect, test } from "bun:test";
import { agentRequest, additions, roleOf, type Role } from "../adapters/paseo/lead-flow/server/role";
import { GIT, NAMING, PAGES, STAGES, WORKTREE } from "../adapters/paseo/lead-flow/server/guidance";

const roots = { work: "/work", personal: "/personal" };
const input = { provider: "claude-code", labels: {}, background: false };

describe("roleOf", () => {
  for (const stage of ["validate", "settle", "build", "review", "second-reader", "advisor"] as const) {
    test(stage, () => {
      expect(roleOf({ ...input, labels: { "flow.stage": stage } })).toBe(stage);
    });
  }

  test("invalid and inherited keys", () => {
    expect(roleOf({ ...input, labels: { "flow.stage": "typo" } })).toBe("unknown");
    expect(roleOf({ ...input, labels: { "flow.stage": "toString" } })).toBe("unknown");
    expect(roleOf({ ...input, labels: Object.create({ "flow.stage": "build" }) })).toBe("lead");
  });

  test("only top-level foreground Claude agents are leads", () => {
    expect(roleOf(input)).toBe("lead");
    expect(roleOf({ ...input, labels: { "paseo.parent-agent-id": "parent" } })).toBe("worker");
    expect(roleOf({ ...input, background: true })).toBe("worker");
    expect(roleOf({ ...input, provider: "codex" })).toBe("worker");
  });
});

describe("additions", () => {
  const request = { ...input, agentId: "test", purpose: "interactive" } as const;
  const linesFor = (cwd: string, role: Role, background = false) =>
    additions({ ...request, cwd, background }, role, roots, (root) => [`Guidance for ${root}`]);

  for (const root of ["personal", "work"] as const) {
    test(`lead under ${root} root`, () => {
      const [lead, ...rules] = linesFor(`${roots[root]}/.worktrees/example`, "lead");
      expect(lead).toContain(`Guidance for ${root}`);
      expect(rules).toEqual([GIT, NAMING, PAGES, WORKTREE]);
    });
  }

  test("stage rules travel outside the roots and to background agents", () => {
    expect(linesFor("/outside/example", "build")).toEqual([STAGES.build]);
    expect(linesFor("/personal/example", "build", true)).toEqual([GIT, NAMING, PAGES, STAGES.build]);
    expect(linesFor("/personal/example", "worker", true)).toEqual([]);
    expect(linesFor("/outside/example", "worker")).toEqual([]);
  });

  test("history opens preserve the existing environment and prompt", () => {
    const history: Parameters<typeof agentRequest>[0] = {
      ...request, cwd: "/outside", purpose: "history", workspaceId: null,
      reason: "resume", title: null, metadata: {}, tools: [], mcpServers: {},
      env: { EXISTING: "keep" }, appendSystemPrompt: ["keep"],
    };
    expect(agentRequest(history, roots, () => [])).toEqual({
      ...history, env: { EXISTING: "keep", PASEO_FLOW_ROLE: "lead" },
    });
  });
});
