/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        earth: {
          50: '#f4f7f4',
          100: '#e5ebe6',
          200: '#ccdcd0',
          300: '#a3c3ac',
          400: '#73a180',
          500: '#528360',
          600: '#3f674a',
          700: '#34523c',
          800: '#2b4231',
          900: '#24372a',
          950: '#131e17',
        },
      },
    },
  },
  plugins: [],
}
