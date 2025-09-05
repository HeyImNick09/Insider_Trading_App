const { execSync } = require('child_process');
const path = require('path');
const fs = require('fs');

// Ensure build directory exists
console.log('Building production bundle with source maps...');
try {
  execSync('npm run build -- --stats', { stdio: 'inherit' });
} catch (error) {
  console.error('Error building the application:', error);
  process.exit(1);
}

// Run webpack-bundle-analyzer
console.log('Analyzing bundle...');
try {
  execSync('npx webpack-bundle-analyzer build/bundle-stats.json -m static -r build/bundle-report.html', { stdio: 'inherit' });
  console.log('Bundle analysis complete! Open build/bundle-report.html to view the report');
} catch (error) {
  console.error('Error analyzing bundle:', error);
  process.exit(1);
}
