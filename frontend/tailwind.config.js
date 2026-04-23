/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#f6faf5",
          100: "#e8f4e5",
          500: "#4d8f5d",
          700: "#2d5938",
          900: "#152a1b",
        },
        accent: "#e8b949",
        surface: "#f7f4ec",
        ink: "#1d2a23",
      },
      boxShadow: {
        panel: "0 20px 45px rgba(16, 24, 40, 0.08)",
      },
    },
  },
  plugins: [],
};

