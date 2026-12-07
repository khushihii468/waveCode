import { cpSync, existsSync, mkdirSync, rmSync } from 'node:fs';
import { basename, dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const scriptDirectory = dirname(fileURLToPath(import.meta.url));
const extensionDirectory = resolve(scriptDirectory, '..');
const repositoryDirectory = resolve(extensionDirectory, '..');
const vendorDirectory = resolve(extensionDirectory, 'vendor');
const backendSource = resolve(repositoryDirectory, 'backend');
const modelSource = resolve(repositoryDirectory, 'model');
const backendTarget = resolve(vendorDirectory, 'backend');
const modelTarget = resolve(vendorDirectory, 'model');

const EXCLUDED_NAMES = new Set([
  '.venv',
  '__pycache__',
  '.pytest_cache',
  '.mypy_cache',
  '.DS_Store',
]);

const EXCLUDED_SUFFIXES = ['.pyc', '.pyo'];

rmSync(vendorDirectory, { recursive: true, force: true });
mkdirSync(vendorDirectory, { recursive: true });

if (!existsSync(backendSource)) {
  throw new Error(`Backend directory not found: ${backendSource}`);
}

cpSync(backendSource, backendTarget, {
  recursive: true,
  filter: (sourcePath) => !shouldExclude(sourcePath),
});
if (existsSync(modelSource)) {
  cpSync(modelSource, modelTarget, {
    recursive: true,
    filter: (sourcePath) => !shouldExclude(sourcePath),
  });
}

console.log('Prepared bundled backend in extension/vendor');

function shouldExclude(sourcePath) {
  const name = basename(sourcePath);
  return EXCLUDED_NAMES.has(name) || EXCLUDED_SUFFIXES.some((suffix) => name.endsWith(suffix));
}
