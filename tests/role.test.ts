import { describe, expect, test } from "bun:test";
import { agentRequest, additions, roleOf, type Role } from "../adapters/paseo/lead-flow/server/role";
import { APPROVAL, GIT, NAMING, PAGES, STAGES, WORKTREE, leadGuidance } from "../adapters/paseo/lead-flow/server/guidance";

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

  test("lead at the personal root configured with a trailing slash", () => {
    const [lead, ...rules] = additions(
      { ...request, cwd: "/personal" }, "lead", { ...roots, personal: "/personal/" },
      (root) => [`Guidance for ${root}`],
    );
    expect(lead).toContain("Guidance for personal");
    expect(rules).toEqual([GIT, NAMING, PAGES]);
  });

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

describe("flow rules", () => {
  test("pushed history is append-only", () => {
    expect(GIT).toContain("Never rewrite a pushed commit");
    expect(GIT).toContain("never tell another agent to");
  });

  test("findings left open record a discharge and still count", () => {
    const lead = leadGuidance("x");
    for (const guidance of [lead, STAGES.settle]) {
      expect(guidance).toContain("settles:");
      expect(guidance).toContain("lapses:");
    }
    expect(STAGES.review).toContain("Count all findings still open");
  });

  test("each stage hands back lessons in chat", () => {
    for (const guidance of Object.values(STAGES)) {
      expect(guidance).toContain('"Lessons:"');
      expect(guidance).toContain("not the hand-off file");
    }
    expect(leadGuidance("x")).toContain("Never put them in a public PR body");
  });

  test("plan approval asks with page, text and question in order and requires an answer", () => {
    const lead = leadGuidance("x");
    expect(lead).toContain(APPROVAL);
    expect(lead).not.toContain("When asking the user to approve a plan with full review");

    const page = APPROVAL.indexOf("1. The page:");
    const text = APPROVAL.indexOf("2. The text:");
    const question = APPROVAL.indexOf("3. Last, one question with AskUserQuestion");
    expect(page).toBeGreaterThan(-1);
    expect(text).toBeGreaterThan(page);
    expect(question).toBeGreaterThan(text);

    expect(APPROVAL).toContain("Approve, Change and Hold");
    expect(APPROVAL).toContain("No answer, a dismissed question or an error is not a yes.");
    expect(APPROVAL).toContain("A typed yes counts.");
    expect(APPROVAL).toContain("If the plan changes after you asked, ask again.");
  });

  test("only leads receive plan approval rules through additions", () => {
    expect(typeof APPROVAL).toBe("string");
    expect(APPROVAL.length).toBeGreaterThan(0);

    for (const root of ["personal", "work"] as const) {
      const cwd = `${roots[root]}/.worktrees/example`;
      const forRole = (role: Role, background = false, dir = cwd) =>
        additions({ agentId: "test", purpose: "interactive", cwd: dir, background }, role, roots, () => []).join("\n");

      expect(forRole("lead")).toContain(APPROVAL);
      expect(forRole("lead", false, `${roots[root]}/example`)).toContain(APPROVAL);
      for (const background of [false, true]) {
        expect(forRole("worker", background)).not.toContain(APPROVAL);
        for (const stage of Object.keys(STAGES) as (keyof typeof STAGES)[]) {
          expect(forRole(stage, background)).not.toContain(APPROVAL);
        }
      }
    }
  });
});
