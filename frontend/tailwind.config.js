/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#14213A",
        "ink-deep": "#0E1830",
        paper: "#F7F8FA",
        text: "#1B2433",
        muted: "#5B6678",
        border: "#BAC3D0",
        accent: "#2754D6",
        "accent-hover": "#1F44B3",
        "accent-press": "#183894",
        error: "#B42318",
        amber: "#9A6324",
        teal: "#0F6E5A",
        violet: "#5B3FA3",
      },
      fontFamily: {
        serif: ["Fraunces", "Source Serif Pro", "serif"],
        sans: ["Inter", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
