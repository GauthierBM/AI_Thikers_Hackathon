import './app.css';

// Wrap everything in error handling
try {
  console.log('=== WEBPACK ENTRY LOADED ===');

  // Load the full Svelte app
  import('./WebpackApp.svelte').then(module => {
    console.log('Svelte component loaded successfully');
    const WebpackApp = module.default;
    
    const appElement = document.getElementById('app');
    if (appElement) {
      try {
        app = new WebpackApp({
          target: appElement,
          props: { name: 'world' }
        });
        console.log('✅ SVELTE APP INITIALIZED SUCCESSFULLY!');
      } catch (svelteError) {
        console.error('Svelte app initialization error:', svelteError);
        appElement.innerHTML = '<div style="padding: 20px; background: orange; color: white; font-size: 24px;">⚠️ SVELTE INIT ERROR: ' + svelteError.message + '</div>';
      }
    } else {
      console.error('App element not found for Svelte');
    }
  }).catch(error => {
    console.error('Error loading Svelte component:', error);
    document.getElementById('app').innerHTML = '<div style="padding: 20px; background: red; color: white; font-size: 24px;">❌ SVELTE LOAD ERROR: ' + error.message + '</div>';
  });

} catch (error) {
  console.error('Webpack entry error:', error);
  // Try to show error on page
  try {
    document.body.innerHTML = '<div style="padding: 20px; background: red; color: white; font-size: 24px;">❌ WEBPACK ERROR: ' + error.message + '</div>';
  } catch (e) {
    console.error('Could not show error on page:', e);
  }
}
