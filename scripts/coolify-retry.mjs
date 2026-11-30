// Watches the Coolify deployment of one commit and starts it again if it fails (for example when the download from
// GitHub is cut off). Run by .github/workflows/coolify-retry.yml. Never prints the address or the token.
const { COOLIFY_URL, COOLIFY_TOKEN, COOLIFY_APP_UUID, COMMIT_SHA } = process.env;
if (!COOLIFY_URL || !COOLIFY_TOKEN || !COOLIFY_APP_UUID || !COMMIT_SHA) {
  console.log("::notice::Coolify retry is off: the Coolify secrets are not set on this repo.");
  process.exit(0);
}
const POLL = Number(process.env.POLL_MS ?? 15000);
const WAIT_FOR_START = Number(process.env.START_MS ?? 180000);
const BACKOFF = Number(process.env.BACKOFF_MS ?? 60000);
const LIMIT = Number(process.env.LIMIT_MS ?? 40 * 60000);
const RETRIES = 3;
const base = COOLIFY_URL.replace(/\/+$/, "") + "/api/v1";
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function api(path, method = "GET") {
  const res = await fetch(base + path, { method, headers: { Authorization: `Bearer ${COOLIFY_TOKEN}`, Accept: "application/json" }, signal: AbortSignal.timeout(20000) });
  if (!res.ok) throw Object.assign(new Error(`Coolify answered ${res.status}`), { status: res.status });
  return res.json();
}
// a read that fails is tried again at the next poll; a refused token or address is not
async function read(path) {
  try {
    return await api(path);
  } catch (e) {
    if ([401, 403, 404].includes(e.status)) throw e;
    console.log("Could not read from Coolify, trying again.");
    return null;
  }
}
const startNew = async () => {
  const id = (await api(`/deploy?uuid=${encodeURIComponent(COOLIFY_APP_UUID)}`)).deployments?.[0]?.deployment_uuid;
  if (!id) throw new Error("Coolify did not start a deployment");
  return id;
};

async function main() {
  const began = Date.now();
  let id = null, retries = 0;
  while (Date.now() - began < LIMIT) {
    if (!id) {
      const list = await read(`/deployments/applications/${encodeURIComponent(COOLIFY_APP_UUID)}?skip=0&take=10`);
      const mine = (list?.deployments ?? []).find((d) => d.commit === COMMIT_SHA);
      if (mine) id = mine.deployment_uuid;
      else if (list && Date.now() - began > WAIT_FOR_START) {
        console.log("Coolify did not start by itself; starting the deployment.");
        id = await startNew();
      }
    }
    const status = id ? (await read(`/deployments/${encodeURIComponent(id)}`))?.status : null;
    if (status === "finished") return console.log(`Deployed (retries: ${retries}).`);
    if (status?.startsWith("cancelled")) return console.log("The deployment was cancelled; not restarting it.");
    if (status === "failed") {
      if (retries >= RETRIES) throw new Error(`The deployment still fails after ${RETRIES} retries; see its log in Coolify.`);
      retries++;
      console.log(`The deployment failed; retry ${retries} of ${RETRIES}.`);
      await sleep(BACKOFF * retries);
      id = await startNew();
    }
    await sleep(POLL);
  }
  throw new Error("The deployment did not finish in time; see Coolify.");
}
main().catch((e) => {
  console.log(`::error::${e.status || e.message.startsWith("The ") || e.message.startsWith("Coolify ") ? e.message : "Could not reach Coolify"}`);
  process.exitCode = 1;
});
