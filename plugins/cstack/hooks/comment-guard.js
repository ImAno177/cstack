const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const { run, sessionState, writeJson, codeExt, projectDir, inProject } = require('./lib');

const slashLang = /\.(c|cc|cpp|cs|cjs|cts|dart|go|gradle|h|hpp|java|js|jsx|kt|kts|m|mjs|mts|php|rs|scala|svelte|swift|ts|tsx|vue|zig)$/i;
const hashLang = /\.(ex|exs|ps1|py|rb|sh)$/i;
const trailingHash = /\.(py|rb)$/i;
const markupLang = /\.(svelte|vue)$/i;

const keep = new RegExp(
  [
    '^#!',
    '-\\*-\\s*coding',
    '\\b(SPDX-License-Identifier|Copyright|@license|@preserve|license)\\b',
    'eslint-(disable|enable)',
    'prettier-ignore',
    'biome-ignore',
    '@ts-(expect-error|ignore|nocheck|check)',
    '\\bnoqa\\b',
    'type:\\s*ignore',
    '\\b(pyright|pylint|mypy|rubocop|swiftlint|cspell|jscpd):',
    'fmt:\\s*(off|on|skip)',
    'isort:',
    '\\bpragma\\b',
    '\\bnolint\\b',
    '^//go:',
    '^//\\s*\\+build',
    '(istanbul|c8|v8) ignore',
    'webpackChunkName',
    '@vite-ignore',
    'frozen_string_literal',
    'shellcheck',
    'NOSONAR',
    '@jsx',
    '@flow',
    'sourceMappingURL',
    '^///\\s*<reference',
    '@generated',
    'DO NOT EDIT',
    'SAFETY:',
    '#(end)?region\\b',
    '@(vitest|jest)-environment'
  ].join('|'),
  'i'
);

function stripStrings(line) {
  return line.replace(/"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|`(?:[^`\\]|\\.)*`/g, '""');
}

function comments(file, lines) {
  const found = [];
  let block = false;
  let triple = false;
  for (const raw of lines) {
    const t = raw.trim();
    if (!t) continue;
    let hit = null;
    if (hashLang.test(file)) {
      const quotes = (t.match(/"""|'''/g) || []).length;
      if (triple || quotes) {
        if (quotes % 2) triple = !triple;
        continue;
      }
      if (t.startsWith('#')) hit = t;
      else if (trailingHash.test(file)) {
        const bare = stripStrings(t);
        const at = bare.search(/\s#(\s|$)/);
        if (at >= 0) hit = bare.slice(at + 1);
      }
    } else if (slashLang.test(file)) {
      if (block) {
        hit = t;
        if (t.includes('*/')) block = false;
      } else if (t.startsWith('//')) hit = t;
      else if (t.startsWith('/*')) {
        hit = t;
        block = !t.includes('*/');
      } else if (markupLang.test(file) && t.startsWith('<!--')) hit = t;
      else {
        const bare = stripStrings(raw);
        const at = bare.search(/[\s;,)}\]]\/\/(\s|$)|[\s;,)}\]]\/\*/);
        if (at >= 0) hit = bare.slice(at + 1).trim();
      }
    } else if (/\.lua$/i.test(file) && t.startsWith('--')) hit = t;
    if (hit && !keep.test(hit)) found.push(t);
  }
  return found;
}

function linesOf(text) {
  return String(text || '').split(/\r?\n/);
}

function minus(after, before) {
  const pool = new Map();
  for (const l of linesOf(before)) pool.set(l, (pool.get(l) || 0) + 1);
  return linesOf(after).filter((l) => {
    const n = pool.get(l) || 0;
    if (n) pool.set(l, n - 1);
    return !n;
  });
}

function fromHunks(hunks) {
  if (!Array.isArray(hunks)) return null;
  const added = [];
  for (const h of hunks) for (const l of h.lines || []) if (typeof l === 'string' && l.startsWith('+')) added.push(l.slice(1));
  return added;
}

function headVersion(file, input) {
  try {
    const root = path.resolve(projectDir(input));
    const rel = path.relative(root, path.resolve(root, file)).split(path.sep).join('/');
    return execFileSync('git', ['-C', root, 'show', `HEAD:${rel}`], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] });
  } catch (e) {
    return '';
  }
}

function additions(input) {
  const ti = input.tool_input || {};
  const tr = input.tool_response || {};
  const out = [];
  const file = String(ti.file_path || ti.path || '');
  const hunked = fromHunks(tr.structuredPatch);
  if (file && hunked && hunked.length) out.push([file, hunked]);
  else if (file && typeof ti.new_string === 'string') out.push([file, minus(ti.new_string, ti.old_string)]);
  else if (file && Array.isArray(ti.edits)) out.push([file, ti.edits.flatMap((e) => minus(e.new_string, e.old_string))]);
  else if (file && typeof ti.content === 'string') {
    const before = typeof tr.originalFile === 'string' ? tr.originalFile : headVersion(file, input);
    out.push([file, minus(ti.content, before)]);
  }
  const patch = String(ti.patch || ti.input || (input.tool_name === 'apply_patch' ? ti.command || '' : ''));
  let current = null;
  for (const line of patch.split(/\r?\n/)) {
    const m = line.match(/^\*\*\* (?:Add|Update) File: (.+)$/);
    if (m) {
      current = [m[1].trim(), []];
      out.push(current);
    } else if (/^\*\*\* /.test(line)) current = null;
    else if (current && line.startsWith('+')) current[1].push(line.slice(1));
  }
  return out.filter(([f]) => codeExt.test(f) && inProject(f, input) && !/(^|[\\/])(node_modules|vendor|third_party|dist|build)[\\/]/.test(f));
}

function rel(file, input) {
  const root = path.resolve(projectDir(input));
  return path.relative(root, path.resolve(root, file)).split(path.sep).join('/');
}

function lineNumber(file, text, input) {
  try {
    const body = fs.readFileSync(path.resolve(projectDir(input), file), 'utf8').split(/\r?\n/);
    const i = body.findIndex((l) => l.trim() === text);
    return i >= 0 ? i + 1 : null;
  } catch (e) {
    return null;
  }
}

function git(args, cwd) {
  return execFileSync('git', ['-c', 'core.quotepath=false', ...args], { cwd, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 64 * 1024 * 1024 });
}

function diffComments(cwd, ref) {
  const findings = [];
  let file = null;
  let lineNo = 0;
  let added = [];
  const flush = () => {
    if (!file || !codeExt.test(file)) return;
    const hits = comments(file, added.map((a) => a[1]));
    let k = 0;
    for (const [n, text] of added) if (k < hits.length && text.trim() === hits[k]) findings.push({ file, line: n, text: hits[k++] });
  };
  for (const line of git(['diff', '--unified=0', '--no-color', '--no-ext-diff', ref, '--'], cwd).split('\n')) {
    if (line.startsWith('+++ ')) {
      flush();
      file = line.startsWith('+++ b/') ? line.slice(6).replace(/\t$/, '') : null;
      added = [];
    } else if (line.startsWith('@@')) {
      const m = line.match(/\+(\d+)/);
      lineNo = m ? Number(m[1]) : 0;
    } else if (line.startsWith('+')) added.push([lineNo++, line.slice(1)]);
  }
  flush();
  for (const f of git(['ls-files', '--others', '--exclude-standard'], cwd).split('\n').filter((f) => codeExt.test(f))) {
    file = f;
    try {
      added = fs.readFileSync(path.join(cwd, f), 'utf8').split(/\r?\n/).map((l, i) => [i + 1, l]);
    } catch (e) {
      added = [];
    }
    flush();
  }
  return findings;
}

function workingTreeComments(input) {
  try {
    const root = git(['rev-parse', '--show-toplevel'], projectDir(input)).trim();
    git(['rev-parse', '--verify', 'HEAD'], root);
    return diffComments(root, 'HEAD').map((f) => ({ ...f, file: rel(path.join(root, f.file), input) }));
  } catch (e) {
    return [];
  }
}

const advice =
  'Delete each one, and say what it said with a name, a type, an extracted function, or a test instead. ' +
  'Keep one only if it is a license header, a tool directive, a public API contract, or a constraint from code you cannot change (a vendor, platform, or protocol); then leave it and go on.';

function hook(input) {
  const { file, state } = sessionState(input, 'comments');
  const seen = new Set(state.seen || []);
  const save = () => writeJson(file, { seen: [...seen].slice(-5000) });
  if (input.hook_event_name === 'SessionStart' || input.hook_event_name === 'SubagentStart') {
    for (const f of workingTreeComments(input)) seen.add(`${f.file}\n${f.text}`);
    save();
    return null;
  }
  const found = /^(Bash|PowerShell)$/.test(input.tool_name || '')
    ? workingTreeComments(input).filter((f) => inProject(f.file, input))
    : additions(input).flatMap(([f, lines]) => comments(f, lines).map((text) => ({ file: rel(f, input), line: null, text })));
  const fresh = [];
  for (const f of found) {
    const key = `${f.file}\n${f.text}`;
    if (seen.has(key)) continue;
    seen.add(key);
    fresh.push(f);
  }
  if (!fresh.length) return null;
  save();
  const shown = fresh.slice(0, 10).map((f) => {
    const n = f.line || lineNumber(f.file, f.text, input);
    return `  ${f.file}${n ? `:${n}` : ''}  ${f.text.slice(0, 120)}`;
  });
  const more = fresh.length > 10 ? `\n  …and ${fresh.length - 10} more` : '';
  return {
    block: `you added ${fresh.length} code comment${fresh.length > 1 ? 's' : ''}:\n${shown.join('\n')}${more}\n${advice} This hook flags each comment once.`
  };
}

function sweep(base) {
  const cwd = process.cwd();
  let ref = base;
  if (!ref) {
    try {
      ref = git(['merge-base', 'HEAD', 'origin/main'], cwd).trim();
    } catch (e) {
      ref = 'HEAD';
    }
  }
  const findings = diffComments(cwd, ref);
  for (const f of findings) process.stdout.write(`${f.file}:${f.line}: ${f.text}\n`);
  process.stdout.write(`${findings.length} comment${findings.length === 1 ? '' : 's'} added since ${ref}\n`);
  process.exit(findings.length ? 1 : 0);
}

if (require.main === module && process.argv[2] === '--diff') sweep(process.argv[3]);
else if (require.main === module) run('comment-guard', hook);

module.exports = { comments };
