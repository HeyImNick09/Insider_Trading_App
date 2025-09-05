const { execSync } = require('child_process');
const chalk = require('chalk');

console.log(chalk.blue('🚀 Starting production build process...'));

try {
  // Clean any existing build
  console.log(chalk.yellow('🧹 Cleaning previous build...'));
  execSync('rimraf build', { stdio: 'inherit' });

  // Run the production build
  console.log(chalk.yellow('🔨 Building optimized production bundle...'));
  execSync('webpack --config webpack.prod.js', { stdio: 'inherit' });

  console.log(chalk.green('✅ Production build completed successfully!'));
  console.log(chalk.blue('📊 Bundle size information:'));
  
  // Get bundle size information
  const sizeInfo = execSync('du -sh build').toString().trim();
  console.log(chalk.cyan(`Total bundle size: ${sizeInfo}`));
  
  console.log(chalk.yellow('\n📝 To analyze the bundle in detail, run:'));
  console.log(chalk.white('  npm run analyze'));
  
} catch (error) {
  console.error(chalk.red('❌ Build failed:'), error.message);
  process.exit(1);
}
