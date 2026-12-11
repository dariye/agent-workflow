import type { PluginServerContext } from "@getpaseo/plugin/server";
import { placedPath } from "./server/placement";

export default function contribute(server: PluginServerContext) {
  return server.addHook("worktree.create.before", async ({ request }) => {
    const path = placedPath(request.sourceCheckout, request.slug);
    if (!path) return undefined;
    console.log(`[worktree-placement] ${request.path} -> ${path}`);
    return { ...request, path };
  });
}
