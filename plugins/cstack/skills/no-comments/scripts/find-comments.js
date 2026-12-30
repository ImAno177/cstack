const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const codeExt = /\.(c|cc|cpp|cs|cjs|cts|dart|ex|exs|go|gradle|h|hpp|java|js|jsx|kt|kts|lua|m|mjs|mts|php|ps1|py|rb|rs|scala|sh|svelte|swift|ts|tsx|vue|zig)$/i;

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

if (require.main === module) sweep(process.argv[2]);

module.exports = { comments };
