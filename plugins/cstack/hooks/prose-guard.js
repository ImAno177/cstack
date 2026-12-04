const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const { pluginRoot, run, sessionState, writeJson, projectDir } = require('./lib');

const agentText = /(^|[\\/])(AGENTS|CLAUDE|GEMINI)\.md$|(^|[\\/])SKILL\.md$|copilot-instructions\.md$|\.prompt\.md$|\.mdc$|(^|[\\/])\.claude[\\/](agents|commands|rules)[\\/][^\\/]+\.md$|(^|[\\/])\.github[\\/]instructions[\\/][^\\/]+\.md$/i;

function size(file, input) {
  try {
    return fs.statSync(path.resolve(projectDir(input), file)).size;
  } catch (e) {
    return 0;
  }
}

function growth(input) {
  const ti = input.tool_input || {};
  const tr = input.tool_response || {};
  const out = [];
  const file = String(ti.file_path || ti.path || '');
  if (file && agentText.test(file)) {
    let delta = 0;
    if (typeof ti.new_string === 'string') delta = ti.new_string.length - String(ti.old_string || '').length;
    else if (Array.isArray(ti.edits)) delta = ti.edits.reduce((n, e) => n + String(e.new_string || '').length - String(e.old_string || '').length, 0);
    else if (typeof ti.content === 'string') delta = ti.content.length - (typeof tr.originalFile === 'string' ? tr.originalFile.length : 0);
    out.push([file, delta, 'chars']);
  }
  const patch = String(ti.patch || ti.input || (input.tool_name === 'apply_patch' ? ti.command || '' : ''));
  let current = null;
  for (const line of patch.split(/\r?\n/)) {
    const m = line.match(/^\*\*\* (?:Add|Update) File: (.+)$/);
    if (m) {
      current = agentText.test(m[1].trim()) ? [m[1].trim(), 0, 'chars'] : null;
      if (current) out.push(current);
    } else if (/^\*\*\* /.test(line)) current = null;
    else if (current && line.startsWith('+')) current[1] += line.length;
    else if (current && line.startsWith('-')) current[1] -= line.length;
  }
  return out.filter(([, delta]) => delta > 0);
}

function git(args, cwd) {
  return execFileSync('git', ['-c', 'core.quotepath=false', ...args], { cwd, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 64 * 1024 * 1024 });
}

function shellGrowth(input) {
  try {
    const cwd = projectDir(input);
    const root = git(['rev-parse', '--show-toplevel'], cwd).trim();
    const out = [];
    for (const line of git(['diff', '--numstat', 'HEAD', '--'], root).split('\n')) {
      const [add, del, file] = line.split('\t');
      if (file && agentText.test(file) && Number(add) > Number(del)) out.push([path.join(root, file), Number(add) - Number(del), 'lines']);
    }
    for (const file of git(['ls-files', '--others', '--exclude-standard'], root).split('\n')) {
      if (!file || !agentText.test(file)) continue;
      const body = fs.readFileSync(path.join(root, file), 'utf8');
      const lines = body.split('\n').length - (body.endsWith('\n') ? 1 : 0);
      if (lines > 0) out.push([path.join(root, file), lines, 'lines']);
    }
    return out;
  } catch (e) {
    return [];
  }
}

run('prose-guard', (input) => {
  const grown = /^(Bash|PowerShell)$/.test(input.tool_name || '') ? shellGrowth(input) : growth(input);
  if (!grown.length) return null;
  const { file, state } = sessionState(input, 'prose');
  const seen = new Set(state.seen || []);
  const key = (f) => path.resolve(projectDir(input), f);
  const fresh = grown.filter(([f]) => !seen.has(key(f)));
  if (!fresh.length) return null;
  for (const [f] of fresh) seen.add(key(f));
  writeJson(file, { seen: [...seen] });
  const names = fresh.map(([f, d, unit]) => `${path.basename(path.dirname(f))}/${path.basename(f)} (+${d} ${unit}, now ${size(f, input)} bytes)`).join(', ');
  const skill = path.join(pluginRoot, 'skills', 'no-prose', 'SKILL.md');
  return {
    context:
      `cstack prose-guard: you added agent-facing text to ${names}. Before you keep it: ` +
      'delete lines that restate code, types, scripts, or a check that already exists; ' +
      'turn every rule a machine can check into a test, lint, type, or hook whose error names the fix, verify it fails on a real violation, and delete the prose; ' +
      'keep only judgment calls a check cannot catch, in the fewest words, in an on-demand skill rather than an always-on root file. ' +
      `To prune existing text by blinded ablation, follow ${skill}. This note appears once per file.`
  };
});
