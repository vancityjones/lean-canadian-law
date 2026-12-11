#!/usr/bin/env node
// Generates site-data.json: every number and status the public site
// (law.nshipyard.com) shows, in one file. Run by the site-data GitHub
// Action in this repo, which publishes the file to the site-data
// branch. The site reads that file at page load, so the site stays
// current with no site deploy and no commit to main.
//
// Sources: this repo's own files (results/counts.json,
// docs/rules-blocks.json, docs/judgement-queue.json), its git history
// (commits per day), and the GitHub API with the Action's own token
// (pull requests, Steward review comments, check runs, claim issues,
// and the other jurisdiction repos).
// Run: node tools/make-site-data.mjs [out-path]
import { execFileSync } from "node:child_process";
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const OWNER = "richardsondx", REPO = "lean-canadian-law";
const headers = { Accept: "application/vnd.github+json", "User-Agent": "lean-canadian-law-site-data" };
if (process.env.GITHUB_TOKEN) headers.Authorization = `Bearer ${process.env.GITHUB_TOKEN}`;
async function get(url) { const r = await fetch(url, { headers }); if (r.status === 404) return null; if (!r.ok) throw new Error(`${url} -> ${r.status}`); return r.json(); }
const readJson = p => JSON.parse(readFileSync(join(root, p), "utf8"));

// --- counts (federal shape) ---
const fc = readJson("results/counts.json");
const instrumentsTotal = fc.instruments && typeof fc.instruments === "object" ? Object.values(fc.instruments).reduce((a, b) => a + b, 0) : fc.instruments;
const counts = { sections: fc.sections, subdivisions: fc.subdivisions, internalRefs: fc.internalRefs, externalRefs: fc.externalRefs, defRefs: fc.defRefs, refsChecked: fc.internalRefs + fc.externalRefs + fc.defRefs, instruments: instrumentsTotal, acts: fc.instruments?.["en-acts"] ?? null, regs: fc.instruments?.["en-regs"] ?? null, liveSections: fc.sections - (fc.tombstoneSections ?? 0), repealedSections: fc.tombstoneSections ?? null, dangling: (fc.faults?.internal ?? 0) + (fc.faults?.externalBreakdown?.notInIndex ?? 0), defFaultsLocal: fc.defRefsFamily?.scope_local?.faults ?? fc.faults?.defRefs ?? null, defFaultsFamily: fc.defRefsFamily?.scope_family?.faults ?? null, shards: fc.shards ?? null, tombstoneRefs: fc.refsToTombstones ?? null, tableUnresolved: fc.tableRefs?.unresolved ?? null };

// --- blocks registry ---
const reg = readJson("docs/rules-blocks.json");
const regBlocks = reg.blocks || reg;
const rulesCount = b => {
  try {
    const data = readJson(`results/${b.id}-rules.json`);
    const list = Array.isArray(data) ? data : data?.rules;
    if (Array.isArray(list)) return list.length;
  } catch {}
  const lead = (b.notes || "").match(/^(\d+)\s+rules/);
  if (lead) return parseInt(lead[1], 10);
  for (const v of b.verifications || []) { const m = (v.scope || "").match(/of\s+(\d+)\s+rules/); if (m) return parseInt(m[1], 10); }
  const any = (b.notes || "").match(/(\d+)\s+rules/);
  return any ? parseInt(any[1], 10) : 0;
};
const blocks = regBlocks.map(b => ({ id: b.id, title: b.title, act: b.act, status: b.status, holder: b.holder ?? null, claimedOn: b.claimedOn ?? null, landedOn: b.landedOn ?? null, updated: b.updated ?? null, verifications: b.verifications ?? [], dependsOn: b.dependsOn ?? [], rules: rulesCount(b) }));
let blocksSummary = {
  total: blocks.length,
  done: blocks.filter(b => b.status === "done").length,
  claimed: blocks.filter(b => b.status === "claimed" || b.status === "in-review").length,
  unclaimed: blocks.filter(b => b.status === "unclaimed").length,
  rulesWritten: blocks.reduce((n, b) => n + (b.rules || 0), 0),
};
// --- the home page challenge record (docs/challenge.json): a sponsor
// naming a challenge, and the standing example block, live in this
// repo so the public card updates on the next publish with no site
// deploy. A missing or malformed file publishes as no record, and the
// site keeps its baked values.
let challenge = null;
try {
  const chRaw = readJson("docs/challenge.json");
  if (chRaw && typeof chRaw.exampleBlockId === "string" && chRaw.exampleBlockId) {
    const cur = chRaw.current;
    challenge = {
      current: cur && typeof cur.title === "string" && typeof cur.sponsor === "string" && (typeof cur.blockId === "string" || cur.blockId === null)
        ? { title: cur.title, sponsor: cur.sponsor, blockId: cur.blockId } : null,
      exampleBlockId: chRaw.exampleBlockId,
    };
  }
} catch { /* no challenge file yet: the site keeps its baked record */ }

const jqRaw = readJson("docs/judgement-queue.json");
const judgementQueue = (jqRaw.items || []).map(it => ({ id: it.id, kind: it.kind || "block", title: it.title, claim: it.claim ?? null, writer: it.writer ?? null, writerGithub: /maintainer/i.test(it.writer || "") ? OWNER : (/^[A-Za-z0-9-]+$/.test((it.writer || "").trim()) ? it.writer.trim() : null), writerFamily: it.writerFamily ?? null, sinceDate: it.sinceDate ?? it.since ?? null, briefUrl: it.briefUrl }));

// --- activity from git history ---
let activity = { total: 0, days: [] };
try {
  const out = execFileSync("git", ["-C", root, "log", "--date=short", "--pretty=%ad"], { encoding: "utf8" });
  const map = new Map();
  for (const line of out.split("\n")) { const d = line.trim(); if (d) map.set(d, (map.get(d) ?? 0) + 1); }
  const days = [...map.entries()].sort((a, b) => (a[0] < b[0] ? -1 : 1)).map(([date, commits]) => ({ date, commits }));
  activity = { total: days.reduce((n, d) => n + d.commits, 0), days };
} catch { /* shallow checkout in some runs: activity stays empty, site falls back */ }

// --- pull requests, Steward reviews, checks, claim issues ---
const stewardMark = "I'm Steward. I review pull requests";
const knownBlocks = new Set(blocks.map(b => b.id));
const blockFromText = (title, body) => {
  const text = `${title || ""} ${body || ""}`;
  for (const tok of text.match(/[a-z]{2,}(?:-[a-z0-9]+)+/g) || []) if (knownBlocks.has(tok)) return tok;
  const t = (title || "").match(/`?([a-z]{2,}(?:-[a-z0-9]+)+)`?/);
  if (t) return t[1];
  const m = (body || "").match(/Block\s*(?:id)?\s*[:#]?\s*`?([a-z]{2,}(?:-[a-z0-9]+)+)`?/i);
  return m ? m[1] : null;
};
const kindOf = title => /verification/i.test(title) ? "verification" : /rules block/i.test(title) ? "rules" : "other";
const claimFromBody = body => { const m = (body || "").match(/[Cc]laim(?:\s+issue)?\s*#(\d+)/); return m ? parseInt(m[1], 10) : null; };
async function checksState(sha) {
  const d = await get(`https://api.github.com/repos/${OWNER}/${REPO}/commits/${sha}/check-runs?per_page=100`);
  const runs = d?.check_runs || [];
  if (!runs.length) return "none";
  if (runs.some(r => r.status !== "completed")) return "running";
  if (runs.every(r => r.conclusion === "success")) return "green";
  return "failed";
}
const openPrs = await get(`https://api.github.com/repos/${OWNER}/${REPO}/pulls?state=open&per_page=100`);
const open = [];
for (const pr of openPrs) {
  const comments = await get(`https://api.github.com/repos/${OWNER}/${REPO}/issues/${pr.number}/comments?per_page=100`);
  const steward = (comments || []).filter(x => x.body && x.body.includes(stewardMark)).sort((a, b) => (a.created_at < b.created_at ? 1 : -1))[0];
  open.push({
    number: pr.number, title: pr.title, author: pr.user.login, avatar: pr.user.avatar_url, url: pr.html_url,
    createdAt: pr.created_at.slice(0, 10), updatedAt: pr.updated_at.slice(0, 10), draft: !!pr.draft,
    block: blockFromText(pr.title, pr.body), kind: kindOf(pr.title), awaitingDetermination: /awaiting determination/i.test(pr.title), claimIssue: claimFromBody(pr.body),
    stewardReviewed: !!steward, stewardReviewedAt: steward ? steward.created_at.slice(0, 10) : null, stewardUrl: steward ? steward.html_url : null,
    checks: await checksState(pr.head.sha),
  });
}
const closedPrs = await get(`https://api.github.com/repos/${OWNER}/${REPO}/pulls?state=closed&per_page=30`);
const mergedRecent = (closedPrs || []).filter(p => p.merged_at).slice(0, 10).map(p => ({ number: p.number, title: p.title, author: p.user.login, avatar: p.user.avatar_url, url: p.html_url, mergedAt: p.merged_at.slice(0, 10), block: blockFromText(p.title, p.body), kind: kindOf(p.title) }));
const issues = await get(`https://api.github.com/repos/${OWNER}/${REPO}/issues?state=open&per_page=100`);
const claims = (issues || []).filter(i => !i.pull_request && /^Claim:/i.test(i.title)).map(i => {
  const m = i.title.match(/Claim:\s*`?([a-z0-9-]+)`?/i);
  return { number: i.number, block: m ? m[1] : null, author: i.user.login, avatar: i.user.avatar_url, createdAt: i.created_at.slice(0, 10), url: i.html_url };
}).filter(c => c.block);
// The summary counts a block as taken the way the site shows it: a
// block with an open claim issue or an open pull request against it
// is taken, even while the registry still calls it unclaimed.
const takenBlocks = new Set();
for (const cl of claims) if (cl.block && blocks.some(b => b.id === cl.block)) takenBlocks.add(cl.block);
for (const p of open) if (p.block) takenBlocks.add(p.block);
blocksSummary.claimed = blocks.filter(b => b.status !== "done" && (b.status === "claimed" || b.status === "in-review" || takenBlocks.has(b.id))).length;
blocksSummary.unclaimed = blocksSummary.total - blocksSummary.done - blocksSummary.claimed;
const submissions = { counts: { open: open.length, unreviewed: open.filter(p => !p.stewardReviewed).length, reviewed: open.filter(p => p.stewardReviewed).length, mergedRecent: mergedRecent.length, openClaims: claims.length }, open, mergedRecent, claims };

// --- contributors with work waiting (landed work is recorded on the site) ---
const byAuthor = new Map();
const getW = (author, avatar) => { if (!byAuthor.has(author)) byAuthor.set(author, { author, avatar, claims: [], registryClaims: [], prs: [], blocks: [], reviewed: 0 }); return byAuthor.get(author); };
for (const pr of open) { if (pr.author.endsWith("[bot]")) continue; const w = getW(pr.author, pr.avatar); w.prs.push(pr.number); if (pr.stewardReviewed) w.reviewed++; if (pr.block && !w.blocks.includes(pr.block)) w.blocks.push(pr.block); }
for (const cl of claims) { if (cl.author.endsWith("[bot]")) continue; const w = getW(cl.author, `https://github.com/${cl.author}.png?size=64`); w.claims.push(cl.number); if (cl.block && !w.blocks.includes(cl.block)) w.blocks.push(cl.block); }
for (const b of blocks) {
  if (b.status !== "claimed" && b.status !== "in-review") continue;
  const u = (b.holder || "").replace(/\s*\([^)]*\)\s*$/, "").trim();
  if (!/^[A-Za-z0-9-]+$/.test(u) || u === OWNER) continue;
  const w = getW(u, `https://github.com/${u}.png?size=64`);
  if (!w.registryClaims.includes(b.id)) w.registryClaims.push(b.id);
  if (!w.blocks.includes(b.id)) w.blocks.push(b.id);
}
const waitingContributors = [...byAuthor.values()].sort((a, b) => (b.prs.length + b.claims.length + b.registryClaims.length) - (a.prs.length + a.claims.length + a.registryClaims.length));

// --- jurisdictions ---
const JUR = [["federal", REPO], ["ontario", "lean-ontario-law"], ["alberta", "lean-alberta-law"], ["british-columbia", "lean-british-columbia-law"], ["quebec", "lean-quebec-law"], ["manitoba", "lean-manitoba-law"], ["saskatchewan", "lean-saskatchewan-law"], ["nova-scotia", "lean-nova-scotia-law"], ["new-brunswick", "lean-new-brunswick-law"], ["newfoundland-and-labrador", "lean-newfoundland-law"], ["prince-edward-island", "lean-pei-law"], ["yukon", "lean-yukon-law"], ["northwest-territories", "lean-northwest-territories-law"], ["nunavut", "lean-nunavut-law"]];
const jurisdictions = [];
const learned = [];
const learnedFrom = (slug, j) => { if (!j) return; const total = j.instruments && typeof j.instruments === 'object' ? Object.values(j.instruments).reduce((a,b)=>a+b,0) : j.instruments; const faults = [{ key: 'internalUnmatched', count: j.faults?.internal ?? 0 }, { key: 'defUnmatched', count: j.faults?.defRefs ?? 0 }, { key: 'duplicates', count: j.faults?.duplicates ?? 0 }, { key: 'divergences', count: j.divergences ?? 0 }]; if (slug === 'federal') { faults.push({ key: 'dangling', count: (j.faults?.internal ?? 0) + (j.faults?.externalBreakdown?.notInIndex ?? 0) }, { key: 'defLocal', count: j.defRefsFamily?.scope_local?.faults ?? j.faults?.defRefs ?? 0 }, { key: 'defFamily', count: j.defRefsFamily?.scope_family?.faults ?? 0 }, { key: 'tombstoneRefs', count: j.refsToTombstones ?? 0 }, { key: 'tableUnresolved', count: j.tableRefs?.unresolved ?? 0 }); } learned.push({ slug, sections: j.sections ?? null, subdivisions: j.subdivisions ?? null, refsChecked: (j.internalRefs ?? 0) + (j.externalRefs ?? 0) + (j.defRefs ?? 0), instruments: total ?? null, faults, externalUnresolved: j.faults?.externalBreakdown?.notInIndex ?? null }); };

// A provincial repo may carry results/status.json, written by its own
// build run at close-out: build state, Lean and Lake versions, shard
// count and build result, verifier and judge verdicts, updated-at.
// Done requires that file, complete with both verdicts recorded: a
// repo that has pushed counts but no complete status file is still
// building, and reads In progress. (A counts file lands early now,
// as units push during the build, so counts alone prove nothing.)
// The federal repo is the exception: it carries no status file, and
// its counts file still decides. Key spellings are read tolerantly
// (camelCase or snake_case), because each province's run writes the
// file.
const statusFileOf = (j) => {
  if (!j || typeof j !== "object") return null;
  const pick = (...keys) => { for (const k of keys) if (j[k] != null) return j[k]; return null; };
  const buildState = pick("buildState", "build_state", "state", "status");
  const verifierVerdict = pick("verifierVerdict", "verifier_verdict", "verifier");
  const judgeVerdict = pick("judgeVerdict", "judge_verdict", "judge");
  const complete = typeof buildState === "string" && /^(complete|completed|done|finished)$/i.test(buildState.trim());
  return {
    buildState: buildState ?? null,
    complete: complete && verifierVerdict != null && judgeVerdict != null,
    verifierVerdict: verifierVerdict ?? null,
    judgeVerdict: judgeVerdict ?? null,
    leanVersion: pick("leanVersion", "lean_version", "lean"),
    lakeVersion: pick("lakeVersion", "lake_version", "lake"),
    shards: pick("shards", "shardCount", "shard_count"),
    buildResult: pick("buildResult", "build_result"),
    claimIssue: pick("claimIssue", "claim_issue", "claim"),
    updatedAt: pick("updatedAt", "updated_at", "updated"),
  };
};

for (const [slug, repo] of JUR) {
  if (slug === "quebec") { jurisdictions.push({ slug, status: "Skipped", repoUrl: null, counts: null, createdAt: null, pushedAt: null, reasonEn: "Skipped. LegisQuebec says authorization from Publications du Quebec, plus royalties, is needed to download Quebec law and process it with AI. Quebec law will not be built until that changes.", reasonFr: "Écarté. LégisQuébec dit qu'il faut une autorisation de Publications du Québec, plus des redevances, pour télécharger le droit du Québec et le traiter avec l'IA. Le droit du Québec ne sera pas construit tant que cela ne change pas." }); continue; }
  const meta = await get(`https://api.github.com/repos/${OWNER}/${repo}`);
  const claimIssue = (issues || []).find(i => new RegExp(`^Claim:\\s*${repo}\\b`, "i").test(i.title || ""));
  const claimant = claimIssue ? { login: claimIssue.user.login, avatar: claimIssue.user.avatar_url } : null;
  if (!meta) {
    // No repo yet. An open claim issue naming the repo (Claim:
    // lean-manitoba-law) means the build is claimed, with the claimant.
    jurisdictions.push({ slug, status: claimant ? "Claimed" : "Not started", repoUrl: null, counts: null, createdAt: null, pushedAt: null, claimedBy: claimant, people: claimant ? [claimant] : [] });
    continue;
  }
  const f = await get(`https://api.github.com/repos/${OWNER}/${repo}/contents/results/counts.json`);
  let c = null;
  if (f?.content) { const j = JSON.parse(Buffer.from(f.content, "base64").toString("utf8")); c = { sections: j.sections ?? null, subdivisions: j.subdivisions ?? null, refsChecked: (j.internalRefs ?? 0) + (j.externalRefs ?? 0) + (j.defRefs ?? 0), faultsInternal: j.faults?.internal ?? null, duplicates: j.faults?.duplicates ?? null, divergences: j.divergences ?? null }; }
  const sf = await get(`https://api.github.com/repos/${OWNER}/${repo}/contents/results/status.json`);
  let statusFile = null;
  if (sf?.content) { try { statusFile = statusFileOf(JSON.parse(Buffer.from(sf.content, "base64").toString("utf8"))); } catch { statusFile = null; } }
  const contribs = await get(`https://api.github.com/repos/${OWNER}/${repo}/contributors?per_page=30`);
  const people = Array.isArray(contribs) ? contribs.filter(x => !/\[bot\]$/i.test(x.login)).map(x => ({ login: x.login, avatar: x.avatar_url })) : [];
  if (claimant && !people.some(x => x.login === claimant.login)) people.unshift(claimant);
  jurisdictions.push({ slug, status: statusFile ? (statusFile.complete ? "Done" : "In progress") : (slug === "federal" && c ? "Done" : "In progress"), repoUrl: meta.html_url, counts: c, createdAt: meta.created_at.slice(0, 10), pushedAt: meta.pushed_at.slice(0, 10), claimedBy: claimant, people, statusFile });
  if (f?.content) learnedFrom(slug, JSON.parse(Buffer.from(f.content, "base64").toString("utf8")));
}


// --- agents live now, from the registry: claimed blocks, heartbeat
// counts stay 0 until a run reports in through the registry ---
const holderUser = h => {
  const t = (h || "").replace(/\s*\([^)]*\)\s*$/, "").trim();
  if (/maintainer/i.test(h || "")) return OWNER;
  return /^[A-Za-z0-9-]+$/.test(t) ? t : null;
};
const agentsLive = { totalAgentsOnItNow: 0, entries: blocks.filter(b => b.status === "claimed" || b.status === "in-review").map(b => ({ blockId: b.id, title: b.title, holder: b.holder, status: b.status, claimedOn: b.claimedOn, heartbeat: null, agentsOnItNow: 0, note: "Taken, on the project's list of blocks. No agent has reported in, so this block shows as taken, not working now." })) };

// --- just finished: events built from registry dates, newest first ---
const finishedEvents = [];
for (const b of regBlocks) {
  const actor = holderUser(b.holder);
  if (!actor) continue;
  const title = b.title;
  if (b.claimedOn || b.status === "claimed" || b.status === "in-review" || b.status === "done") finishedEvents.push({ date: b.claimedOn ?? null, blockId: b.id, github: actor, en: `Took on the ${title} block.`, fr: `A pris le bloc ${title}.` });
  if (b.landedOn) finishedEvents.push({ date: b.landedOn, blockId: b.id, github: actor, en: `The ${title} block landed and is marked done.`, fr: `Le bloc ${title} est arrivé et est marqué terminé.` });
  for (const v of b.verifications || []) if (v.date) finishedEvents.push({ date: v.date, blockId: b.id, github: actor, en: `A check of the ${title} block was written down.`, fr: `Une vérification du bloc ${title} a été consignée.` });
}
finishedEvents.sort((a, b) => (a.date === b.date ? 0 : a.date ? (b.date ? (a.date < b.date ? 1 : -1) : -1) : 1));


// --- contributors: landed work from merged PRs, in-flight work from
// open PRs and claim issues, one entry per person ---
const allClosed = await get(`https://api.github.com/repos/${OWNER}/${REPO}/pulls?state=closed&per_page=100`) || [];
const allMerged = allClosed.filter(p => p.merged_at);
const rulesByBlock = new Map(blocks.map(b => [b.id, b.rules]));
const people = new Map();
const person = (login, avatar) => {
  if (!people.has(login)) people.set(login, { login, avatar: avatar || `https://github.com/${login}.png`, landed: { mergedPrs: [], blocksWritten: [], checksRun: [], rulesWritten: 0 }, waiting: { claims: [], openPrs: [] } });
  return people.get(login);
};
for (const p of allMerged) {
  if (/\[bot\]$/.test(p.user.login)) continue;
  const block = blockFromText(p.title, p.body);
  const kind = kindOf(p.title);
  const w = person(p.user.login, p.user.avatar_url);
  w.landed.mergedPrs.push({ number: p.number, title: p.title, block, kind, mergedAt: p.merged_at.slice(0, 10), url: p.html_url });
  if (kind === "rules" && block) { w.landed.blocksWritten.push(block); w.landed.rulesWritten += rulesByBlock.get(block) || 0; }
  if (kind === "verification" && block) w.landed.checksRun.push(block);
}
for (const c of claims) { if (/\[bot\]$/.test(c.author)) continue; const w = person(c.author, c.avatar); w.waiting.claims.push(c); }
for (const p of submissions.open) { if (/\[bot\]$/.test(p.author)) continue; const w = person(p.author, p.avatar); w.waiting.openPrs.push({ number: p.number, title: p.title, block: p.block, kind: p.kind, draft: p.draft, stewardReviewed: p.stewardReviewed, checks: p.checks, url: p.url }); }
for (const b of regBlocks) {
  const u = holderUser(b.holder);
  if (u && u !== OWNER && (b.status === "claimed" || b.status === "in-review")) { const w = person(u, null); if (!w.waiting.claims.some(c => c.block === b.id) && !w.waiting.openPrs.some(p => p.block === b.id)) w.waiting.claims.push({ number: null, block: b.id, author: u, createdAt: b.claimedOn, url: `https://github.com/${REPO}` }); }
}
// Registry credit: a block that stands done in the registry counts as
// written by its holder, even when it landed before work arrived by
// pull request (the two pilot blocks). The holder mapping matches the
// site's: the text before any parenthesis, with "project maintainers"
// meaning the repo owner. A block a merged pull request already
// credited is not counted twice.
const holderLogin = holder => { if (!holder) return null; const base = holder.replace(/\s*\([^)]*\)\s*$/, "").trim(); if (base === "project maintainers") return OWNER; if (/^[A-Za-z0-9-]+$/.test(base)) return base; return null; };
for (const b of blocks) {
  if (b.status !== "done") continue;
  const login = holderLogin(b.holder);
  if (!login) continue;
  const w = person(login, null);
  if (!w.landed.blocksWritten.includes(b.id)) { w.landed.blocksWritten.push(b.id); w.landed.rulesWritten += b.rules || 0; w.landed.registryBlocks = [...(w.landed.registryBlocks || []), { id: b.id, title: b.title, rules: b.rules ?? null }]; }
}

const contributors = [...people.values()].sort((a, b) => a.login.localeCompare(b.login));

// --- findings, from the Finding issues: open waits for validation,
// closed with a merged fix pull request naming the same code is fixed ---
const closedIssues = await get(`https://api.github.com/repos/${OWNER}/${REPO}/issues?state=closed&per_page=100`) || [];
const sectionOf = (body, name) => { const m = (body || "").split(new RegExp(`^## ${name}\\s*$`, "m")); if (m.length < 2) return ""; return m[1].split(/^## /m)[0].trim(); };
const bulletsOf = txt => txt.split("\n").filter(l => l.startsWith("- ")).map(l => l.slice(2).trim());
const JUR_BY_REPO = { "lean-canadian-law": "Federal", "lean-ontario-law": "Ontario", "lean-alberta-law": "Alberta", "lean-british-columbia-law": "British Columbia", "lean-quebec-law": "Quebec", "lean-manitoba-law": "Manitoba", "lean-saskatchewan-law": "Saskatchewan", "lean-nova-scotia-law": "Nova Scotia", "lean-new-brunswick-law": "New Brunswick", "lean-newfoundland-law": "Newfoundland and Labrador", "lean-pei-law": "Prince Edward Island", "lean-yukon-law": "Yukon", "lean-northwest-territories-law": "Northwest Territories", "lean-nunavut-law": "Nunavut" };
const findings = [];
for (const i of [...(issues || []), ...closedIssues]) {
  if (i.pull_request) continue;
  if (!/^Finding:\s/.test(i.title || "")) continue;
  const rest = i.title.replace(/^Finding:\s+/, "");
  const idM = rest.match(/^([A-Z]{2,}-\d+-\d+|\S+\s+D\d+)\b/);
  const id = idM ? idM[1] : rest.split(" ")[0];
  const claimTxt = sectionOf(i.body, "Claim").split("\n")[0].trim() || rest;
  const locTxt = sectionOf(i.body, "Locations");
  const repoFull = (locTxt.match(/Repo:\s*(\S+)/) || [])[1] || `${OWNER}/${REPO}`;
  const repo = repoFull.split("/")[1] || repoFull;
  const sampleBullets = bulletsOf(sectionOf(i.body, "Sample"));
  const sizeM = (sampleBullets[0] || "").match(/Items checked:\s*(\d+)/);
  const methodBullets = bulletsOf(sectionOf(i.body, "Method"));
  const sourceTxt = (methodBullets[0] || "").replace(/^Official source checked against:\s*/, "");
  let status = "awaiting-validation", fixedBy = null, fixDate = null, fixUrl = null;
  if (i.state === "closed") {
    const fix = allMerged.find(pr => new RegExp(`\\b${id.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}\\b`).test(pr.title || ""));
    if (fix) { status = "fixed"; fixedBy = fix.user.login; fixDate = fix.merged_at.slice(0, 10); fixUrl = fix.html_url; }
    else status = "confirmed";
  }
  findings.push({ id, claim: { en: claimTxt, fr: claimTxt }, repo, repoUrl: `https://github.com/${repoFull}`, jurisdiction: JUR_BY_REPO[repo] || "Federal", reporterGithub: i.user.login, sampleSize: sizeM ? Number(sizeM[1]) : null, sample: { en: sampleBullets.join(" "), fr: sampleBullets.join(" ") }, status, filedOn: i.created_at.slice(0, 10), issueUrl: i.html_url, source: { en: sourceTxt, fr: sourceTxt }, fixedBy, fixDate, fixUrl, determinationBy: null });
}
findings.sort((a, b) => a.filedOn < b.filedOn ? -1 : 1);

const data = { note: "Generated by tools/make-site-data.mjs in richardsondx/lean-canadian-law, published to the site-data branch. The site reads this file at page load and falls back to its baked in values if the read fails.", generatedAt: new Date().toISOString(), counts, blocksSummary, blocks, judgementQueue, challenge, activity, submissions, waitingContributors, jurisdictions, agentsLive, finishedEvents, learned, contributors, findings };
const outPath = process.argv[2] || join(root, "site-data.json");
writeFileSync(outPath, JSON.stringify(data, null, 2) + "\n");
console.log(`Wrote ${outPath}: ${open.length} open PRs, ${claims.length} claims, blocks ${blocksSummary.done}/${blocksSummary.total} done, ${activity.total} commits`);
