#!/usr/bin/env node
/**
 * Zero-dependency deterministic parallel CDP frame renderer for ECA Motion-Graphics Kit.
 * Uses Node 24 built-in WebSocket + fetch + Google Chrome headless CDP -> ffmpeg pipe.
 */
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import net from "node:net";
import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

function parseArgs(argv) {
  const args = { workers: 4, fps: 30, crf: 18, preset: "fast" };
  for (let i = 2; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--spec") args.spec = argv[++i];
    else if (a === "--out") args.out = argv[++i];
    else if (a === "--workers") args.workers = parseInt(argv[++i], 10);
    else if (a === "--fps") args.fps = parseInt(argv[++i], 10);
    else if (a === "--crf") args.crf = parseInt(argv[++i], 10);
    else if (a === "--preset") args.preset = argv[++i];
    else if (a === "--audio") args.audio = argv[++i];
    else if (a === "--format") args.format = argv[++i];
    else if (a === "--frames") args.frames = parseInt(argv[++i], 10);
    else if (a === "--badge") args.badge = argv[++i];
    else if (a === "--offset") args.offset = parseFloat(argv[++i]);
  }
  if (!args.spec || !args.out) {
    console.error("Usage: node cdp_capture.mjs --spec scene.json --out out.mp4 [--workers 4] [--fps 30] [--audio mix.wav]");
    process.exit(1);
  }
  return args;
}

function getFreePort() {
  return new Promise((resolve, reject) => {
    const srv = net.createServer();
    srv.listen(0, "127.0.0.1", () => {
      const port = srv.address().port;
      srv.close(() => resolve(port));
    });
    srv.on("error", reject);
  });
}

class CDPClient {
  constructor(wsUrl) {
    this.wsUrl = wsUrl;
    this.nextId = 1;
    this.pending = new Map();
    this.listeners = new Map();
  }
  connect() {
    return new Promise((resolve, reject) => {
      this.ws = new WebSocket(this.wsUrl);
      this.ws.addEventListener("open", () => resolve());
      this.ws.addEventListener("error", (err) => reject(err));
      this.ws.addEventListener("message", (ev) => {
        const msg = JSON.parse(ev.data);
        if (msg.id && this.pending.has(msg.id)) {
          const { resolve, reject } = this.pending.get(msg.id);
          this.pending.delete(msg.id);
          if (msg.error) reject(new Error(msg.error.message || JSON.stringify(msg.error)));
          else resolve(msg.result);
        } else if (msg.method && this.listeners.has(msg.method)) {
          for (const fn of this.listeners.get(msg.method)) fn(msg.params);
        }
      });
    });
  }
  send(method, params = {}, timeoutMs = 90000) {
    const id = this.nextId++;
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        if (this.pending.has(id)) {
          this.pending.delete(id);
          reject(new Error("CDP timeout (" + timeoutMs + "ms) on " + method));
        }
      }, timeoutMs);
      this.pending.set(id, {
        resolve: (v) => { clearTimeout(timer); resolve(v); },
        reject: (e) => { clearTimeout(timer); reject(e); },
      });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  once(method) {
    return new Promise((resolve) => {
      const arr = this.listeners.get(method) || [];
      const wrap = (params) => {
        const idx = arr.indexOf(wrap);
        if (idx >= 0) arr.splice(idx, 1);
        resolve(params);
      };
      arr.push(wrap);
      this.listeners.set(method, arr);
    });
  }
  close() {
    try { this.ws.close(); } catch {}
  }
}

async function waitForChrome(port, timeoutMs = 15000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try {
      const res = await fetch("http://127.0.0.1:" + port + "/json/version");
      if (res.ok) return await res.json();
    } catch {}
    await new Promise((r) => setTimeout(r, 120));
  }
  throw new Error("Timed out waiting for Chrome DevTools Protocol on port " + port);
}

async function main() {
  const args = parseArgs(process.argv);
  const spec = JSON.parse(fs.readFileSync(args.spec, "utf8"));
  const fmt = args.format || spec.format || "4k";
  spec.format = fmt;
  const fps = args.fps || spec.fps || 30;
  const duration = Number(spec.duration || 6.0);
  const totalFrames = args.frames ? args.frames : Math.max(1, Math.round(duration * fps));
  const workers = Math.max(1, Math.min(args.workers || 4, totalFrames));

  const isShort = fmt === "short";
  const viewW = isShort ? 1080 : 1920;
  const viewH = isShort ? 1920 : 1080;
  const dpr = isShort ? 1 : 2; // 1920x1080 @ dpr=2 => native 3840x2160 4K!

  const t0 = performance.now();
  const port = await getFreePort();
  const tmpProfile = fs.mkdtempSync(path.join(os.tmpdir(), "eca-chrome-"));

  const chromeBin = "/usr/bin/google-chrome";
  const chrome = spawn(chromeBin, [
    "--headless=new",
    "--no-sandbox",
    "--disable-setuid-sandbox",
    "--disable-dev-shm-usage",
    "--disable-background-timer-throttling",
    "--disable-renderer-backgrounding",
    "--disable-extensions",
    "--disable-component-update",
    "--disable-sync",
    "--disable-default-apps",
    "--no-first-run",
    "--hide-scrollbars",
    "--force-color-profile=srgb",
    "--remote-debugging-port=" + port,
    "--user-data-dir=" + tmpProfile,
    "about:blank",
  ], { stdio: ["ignore", "ignore", "pipe"] });

  let chromeErr = "";
  chrome.stderr.on("data", (d) => { chromeErr += d.toString(); });

  try {
    const versionInfo = await waitForChrome(port);
    const browserCdp = new CDPClient(versionInfo.webSocketDebuggerUrl);
    await browserCdp.connect();

    const engineUrl = "file:///workspace/eca-motion-kit/engine.html";
    const specJson = JSON.stringify(spec);

    const tabs = [];
    for (let w = 0; w < workers; w++) {
      const { targetId } = await browserCdp.send("Target.createTarget", { url: "about:blank" });
      const wsUrl = "ws://127.0.0.1:" + port + "/devtools/page/" + targetId;
      const page = new CDPClient(wsUrl);
      await page.connect();
      await page.send("Page.enable");
      await page.send("Runtime.enable");
      await page.send("Emulation.setDeviceMetricsOverride", {
        width: viewW,
        height: viewH,
        deviceScaleFactor: dpr,
        mobile: false,
      });
      await page.send("Emulation.setDefaultBackgroundColorOverride", {
        color: { r: 9, g: 13, b: 22, a: 1 },
      });

      const loaded = page.once("Page.loadEventFired");
      await page.send("Page.navigate", { url: engineUrl });
      await loaded;

      await page.send("Runtime.evaluate", {
        expression: "(async () => { await document.fonts.ready; return window.__loadScene(" + specJson + "); })()",
        awaitPromise: true,
        returnByValue: true,
      });
      tabs.push({ id: w, targetId, page });
    }

    // Single final encode: badge overlay + exact frame count + stream-copy-compatible H.264.
    const { execFileSync } = await import("node:child_process");
    const encArgs = JSON.parse(execFileSync("python3", ["-c",
      "import sys,json; sys.path.insert(0,'/workspace/eca-bot-hub/shared/scripts'); from eca_render_engine import stream_copy_encode_args; print(json.dumps(stream_copy_encode_args(crf=19, threads=2)))"], { encoding: "utf8" }));
    const partialOut = args.out + ".partial.mp4";
    try { fs.rmSync(partialOut, { force: true }); } catch {}
    const ffArgs = [
      "-y",
      "-f", "image2pipe",
      "-vcodec", "mjpeg",
      "-framerate", String(fps),
      "-i", "-",
    ];
    if (args.badge) {
      ffArgs.push("-i", args.badge,
        "-filter_complex", "[1:v]scale=240:-1[lg];[0:v][lg]overlay=W-w-44:H-h-40,scale=3840:2160:flags=lanczos:out_range=tv,setsar=1,format=yuv420p[v]",
        "-map", "[v]");
    }
    ffArgs.push("-frames:v", String(totalFrames), ...encArgs, "-x264-params", "chromaloc=1", "-movflags", "+faststart", partialOut);

    const ff = spawn("ffmpeg", ffArgs, { stdio: ["pipe", "ignore", "pipe"] });
    let ffErr = "";
    ff.stderr.on("data", (d) => { ffErr += d.toString(); });
    const ffDone = new Promise((resolve, reject) => {
      ff.on("close", (code) => {
        if (code === 0) resolve();
        else reject(new Error("ffmpeg exited with code " + code + ": " + ffErr.slice(-800)));
      });
    });

    let ffClosed = false;
    ff.stdin.on("error", () => { ffClosed = true; });
    ff.stdin.on("close", () => { ffClosed = true; });
    ff.on("close", () => { ffClosed = true; });

    let nextFrameToAssign = 0;
    let nextFrameToWrite = 0;
    const readyFrames = new Map();
    let draining = false;
    let drainPending = false;

    async function drainFrames() {
      if (draining) { drainPending = true; return; }
      draining = true;
      try {
        do {
          drainPending = false;
          while (!ffClosed && readyFrames.has(nextFrameToWrite)) {
            const buf = readyFrames.get(nextFrameToWrite);
            readyFrames.delete(nextFrameToWrite);
            nextFrameToWrite++;
            if (nextFrameToWrite % 300 === 0 || nextFrameToWrite === totalFrames) {
              const dt = ((performance.now() - t0) / 1000).toFixed(1);
              console.error("[cdp_capture] " + path.basename(args.out) + ": " + nextFrameToWrite + "/" + totalFrames + " frames (" + dt + "s)");
            }
            if (ff.stdin.destroyed || ff.stdin.writableEnded) { ffClosed = true; break; }
            if (!ff.stdin.write(buf)) {
              await new Promise((r) => {
                const done = () => {
                  ff.stdin.off("drain", done);
                  ff.stdin.off("close", done);
                  ff.stdin.off("error", done);
                  r();
                };
                ff.stdin.once("drain", done);
                ff.stdin.once("close", done);
                ff.stdin.once("error", done);
              });
            }
          }
        } while (drainPending && !ffClosed);
      } finally {
        draining = false;
      }
    }

    async function runWorker(tab) {
      while (!ffClosed) {
        while (!ffClosed && nextFrameToAssign - nextFrameToWrite >= 16) {
          await new Promise((r) => setTimeout(r, 15));
        }
        if (ffClosed) break;
        const f = nextFrameToAssign++;
        if (f >= totalFrames) break;
        const t = f / fps + (args.offset || 0);
        await tab.page.send("Runtime.evaluate", {
          expression: "window.__setTime(" + t.toFixed(6) + ")",
          returnByValue: false,
        });
        let shot = null;
        let lastShotErr = null;
        for (let attempt = 1; attempt <= 4; attempt++) {
          try {
            shot = await tab.page.send("Page.captureScreenshot", {
              format: "jpeg",
              quality: 96,
              fromSurface: true,
            }, 90000);
            lastShotErr = null;
            break;
          } catch (err) {
            lastShotErr = err;
            const msg = String(err && err.message ? err.message : err);
            if (!msg.includes("timeout") || attempt === 4) break;
            console.error("[cdp_capture] retry " + attempt + " frame " + f + ": " + msg);
            await new Promise((r) => setTimeout(r, 500 * attempt));
          }
        }
        if (!shot) throw lastShotErr || new Error("Page.captureScreenshot failed");
        readyFrames.set(f, Buffer.from(shot.data, "base64"));
        await drainFrames();
      }
    }

    await Promise.all(tabs.map((tab) => runWorker(tab)));
    await drainFrames();
    ff.stdin.end();
    await ffDone;
    fs.renameSync(partialOut, args.out);

    for (const tab of tabs) {
      tab.page.close();
      await browserCdp.send("Target.closeTarget", { targetId: tab.targetId }).catch(() => {});
    }
    browserCdp.close();

    const elapsed = (performance.now() - t0) / 1000;
    console.log(JSON.stringify({
      ok: true,
      output: args.out,
      format: fmt,
      resolution: (viewW * dpr) + "x" + (viewH * dpr),
      fps: fps,
      frames: totalFrames,
      duration_s: duration,
      workers: workers,
      elapsed_s: Number(elapsed.toFixed(2)),
      fps_render: Number((totalFrames / elapsed).toFixed(2)),
    }));
  } finally {
    try { chrome.kill("SIGKILL"); } catch {}
    try { fs.rmSync(tmpProfile, { recursive: true, force: true }); } catch {}
  }
}

main().catch((err) => {
  console.error("CDP_RENDER_ERROR:", err && err.stack ? err.stack : err);
  try {
    const outIdx = process.argv.indexOf("--out");
    if (outIdx >= 0 && process.argv[outIdx + 1]) {
      fs.rmSync(process.argv[outIdx + 1] + ".partial.mp4", { force: true });
    }
  } catch {}
  process.exit(1);
});
