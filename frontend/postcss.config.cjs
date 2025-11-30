module.exports = {
  plugins: {
    // Tailwind CSS and its base styles
    'tailwindcss': {},
    
    // Autoprefixer for browser compatibility
    'autoprefixer': {},
    
    // CSS nano for minification in production
    ...(process.env.NODE_ENV === 'production' ? {
      'cssnano': {
        preset: ['default', {
          discardComments: {
            removeAll: true,
          },
          normalizeWhitespace: false,
        }]
      }
    } : {}),
    
    // PostCSS custom properties for CSS variables
    'postcss-custom-properties': {},
    
    // PostCSS nested for Sass-like nesting
    'postcss-nested': {},
    
    // PostCSS import for @import handling
    'postcss-import': {},
    
    // PostCSS mixins for reusable CSS
    'postcss-mixins': {},
    
    // PostCSS simple vars for variable support
    'postcss-simple-vars': {},
  },
}
