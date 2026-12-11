/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ['var(--font-noto-sans-thai)', 'ui-sans-serif', 'system-ui', 'sans-serif'],
      },
      colors: {
        cream: {
          50: '#FDFCF9',
          100: '#FAF7F0',
          200: '#F2ECDF',
          300: '#E5DCC9',
        },
        leaf: {
          50: '#EFF7F1',
          100: '#D9ECE0',
          200: '#B5DBC4',
          500: '#2D6A4F',
          600: '#23533D',
          700: '#1B4332',
          800: '#133124',
          900: '#0C2118',
        },
      },
    },
  },
  plugins: [],
};
