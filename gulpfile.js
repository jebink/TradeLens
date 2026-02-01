const { spawn } = require('child_process');
const gulp = require('gulp');

// Colors for console output
const colors = {
  api: '\x1b[36m',    // Cyan
  web: '\x1b[35m',    // Magenta
  reset: '\x1b[0m'
};

/**
 * Start the API server
 */
function startApi(cb) {
  const api = spawn('npm', ['run', 'dev'], {
    cwd: './apps/api',
    shell: true,
    stdio: 'pipe'
  });

  api.stdout.on('data', (data) => {
    process.stdout.write(`${colors.api}[API]${colors.reset} ${data}`);
  });

  api.stderr.on('data', (data) => {
    process.stderr.write(`${colors.api}[API]${colors.reset} ${data}`);
  });

  api.on('error', (err) => {
    console.error(`${colors.api}[API]${colors.reset} Failed to start: ${err.message}`);
  });

  api.on('close', (code) => {
    if (code !== 0) {
      console.log(`${colors.api}[API]${colors.reset} Process exited with code ${code}`);
    }
  });

  // Don't wait for the process to end
  cb();
}

/**
 * Start the Web dev server
 */
function startWeb(cb) {
  const web = spawn('npm', ['run', 'dev'], {
    cwd: './apps/web',
    shell: true,
    stdio: 'pipe'
  });

  web.stdout.on('data', (data) => {
    process.stdout.write(`${colors.web}[WEB]${colors.reset} ${data}`);
  });

  web.stderr.on('data', (data) => {
    process.stderr.write(`${colors.web}[WEB]${colors.reset} ${data}`);
  });

  web.on('error', (err) => {
    console.error(`${colors.web}[WEB]${colors.reset} Failed to start: ${err.message}`);
  });

  web.on('close', (code) => {
    if (code !== 0) {
      console.log(`${colors.web}[WEB]${colors.reset} Process exited with code ${code}`);
    }
  });

  // Don't wait for the process to end
  cb();
}

/**
 * Start both API and Web servers concurrently
 */
const start = gulp.parallel(startApi, startWeb);

// Export tasks
exports.api = startApi;
exports.web = startWeb;
exports.start = start;
exports.default = start;
