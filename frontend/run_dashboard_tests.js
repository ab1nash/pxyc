#!/usr/bin/env node
/**
 * Test runner for Dashboard Pre-Authorization functionality tests
 */
const { execSync } = require('child_process');
const path = require('path');

function runTests() {
    console.log('🧪 Running Dashboard Pre-Authorization Tests');
    console.log('='.repeat(50));
    
    const testFile = path.join(__dirname, 'src', 'tests', 'dashboard-pre-auth.test.js');
    
    try {
        // Run the test using Jest
        const command = `npx jest ${testFile} --verbose --coverage`;
        console.log(`Running: ${command}`);
        
        execSync(command, { 
            stdio: 'inherit',
            cwd: __dirname
        });
        
        console.log('\n🎉 Dashboard Pre-Authorization tests completed successfully!');
        return 0;
        
    } catch (error) {
        console.error('\n💥 Dashboard Pre-Authorization tests failed!');
        console.error(error.message);
        return 1;
    }
}

// Run tests if this script is executed directly
if (require.main === module) {
    process.exit(runTests());
}

module.exports = { runTests };
