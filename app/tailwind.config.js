/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        display: ['Outfit', 'sans-serif'],
        body: ['Inter', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'monospace'],
      },
      colors: {
        evo: {
          bg: '#0A0A0A',
          surface: 'rgba(255, 255, 255, 0.03)',
          purple: '#9D7BFF',
          cyan: '#00F0FF',
          coral: '#FF4D4D',
          green: '#00FF9D',
          yellow: '#FFD93D',
          blue: '#3A86FF',
          gray: '#A0A0A0',
          text: '#FFFFFF',
          'text-secondary': '#A1A1AA',
          'text-tertiary': '#71717A',
          border: 'rgba(255, 255, 255, 0.08)',
          glass: 'rgba(255, 255, 255, 0.02)',
        },
      },
      keyframes: {
        "pulse-glow": {
          "0%, 100%": { opacity: "1", filter: "brightness(1)" },
          "50%": { opacity: "0.8", filter: "brightness(1.5)" },
        },
        "float": {
          "0%, 100%": { transform: "translateY(0)" },
          "50%": { transform: "translateY(-10px)" },
        }
      },
      animation: {
        "pulse-glow": "pulse-glow 3s cubic-bezier(0.4, 0, 0.6, 1) infinite",
        "float": "float 6s ease-in-out infinite",
      },
    },
  },
  plugins: [],
}
