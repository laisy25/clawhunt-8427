import http from "node:http";
import { readFile, stat } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.dirname(fileURLToPath(import.meta.url));
const rootWithSep = root.endsWith(path.sep) ? root : `${root}${path.sep}`;
const port = Number(process.env.PORT || 4173);
const host = "127.0.0.1";

const mimeTypes = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".webp": "image/webp",
  ".ico": "image/x-icon",
  ".txt": "text/plain; charset=utf-8",
  ".md": "text/markdown; charset=utf-8",
  ".csv": "text/csv; charset=utf-8",
};

function send(res, status, body, headers = {}) {
  res.writeHead(status, {
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
    ...headers,
  });
  res.end(body);
}

const server = http.createServer(async (request, response) => {
  if (request.method !== "GET" && request.method !== "HEAD") {
    send(response, 405, "Method Not Allowed", { Allow: "GET, HEAD" });
    return;
  }

  let pathname;
  try {
    pathname = decodeURIComponent(
      new URL(request.url, `http://${request.headers.host || host}`).pathname,
    );
  } catch {
    send(response, 400, "Bad Request");
    return;
  }

  if (pathname === "/" || pathname === "/reference") {
    send(response, 302, "", { Location: "/reference/" });
    return;
  }

  const filePath = path.resolve(root, pathname.replace(/^\/+/, ""));
  if (filePath !== root && !filePath.startsWith(rootWithSep)) {
    send(response, 403, "Forbidden");
    return;
  }

  try {
    const info = await stat(filePath);
    if (info.isDirectory()) {
      if (!pathname.endsWith("/")) {
        send(response, 302, "", { Location: `${pathname}/` });
        return;
      }
      const indexPath = path.join(filePath, "index.html");
      const indexInfo = await stat(indexPath);
      if (!indexInfo.isFile()) {
        send(response, 404, "Not Found");
        return;
      }
      const body = await readFile(indexPath);
      send(response, 200, request.method === "HEAD" ? undefined : body, {
        "Content-Type": "text/html; charset=utf-8",
        "Content-Length": String(body.length),
      });
      return;
    }

    if (!info.isFile()) {
      send(response, 404, "Not Found");
      return;
    }

    const body = await readFile(filePath);
    send(response, 200, request.method === "HEAD" ? undefined : body, {
      "Content-Type": mimeTypes[path.extname(filePath).toLowerCase()] || "application/octet-stream",
      "Content-Length": String(body.length),
    });
  } catch (error) {
    if (error && error.code === "ENOENT") {
      send(response, 404, "Not Found");
    } else {
      console.error(error);
      send(response, 500, "Internal Server Error");
    }
  }
});

server.listen(port, host, () => {
  console.log(`TIDELINE reference portal: http://${host}:${port}/reference/`);
});

process.on("SIGINT", () => {
  server.close(() => process.exit(0));
});
