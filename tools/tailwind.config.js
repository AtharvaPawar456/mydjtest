/**
 * Tailwind v3 config for the prebuilt site stylesheet (Task 15).
 * Ported exactly from the old inline `tailwind.config` in base.html.
 * Rebuild with: sh tools/build_css.sh   (or tools\build_css.ps1)
 */
module.exports = {
  darkMode: 'class',
  content: [
    './mainapp/templates/**/*.html',
    './mainapp/static/mainapp/js/**/*.js',
    './mainapp/templatetags/**/*.py',
    './mainapp/views/**/*.py',
    './mainapp/*.py',
    // Classes used in admin-entered HTML stored in the DB (tools/collect_db_classes.py)
    './tools/tailwind.safelist.txt',
  ],
  theme: {
    extend: {
      colors: {
        brand: { 50: '#eef2ff', 100: '#e0e7ff', 200: '#c7d2fe', 300: '#a5b4fc', 400: '#818cf8', 500: '#6366f1', 600: '#4f46e5', 700: '#4338ca', 800: '#3730a3', 900: '#312e81' },
      },
      fontFamily: { sans: ['Inter', 'Inter Fallback', 'system-ui', 'sans-serif'] },
    },
  },
  plugins: [],
};
