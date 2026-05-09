import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./lib/**/*.{js,ts,jsx,tsx,mdx}"
  ],
  theme: {
    extend: {
      colors: {
        ink: "#050712",
        panel: "rgba(13, 18, 34, 0.72)",
        line: "rgba(148, 163, 184, 0.2)",
        radar: "#38e8ff",
        mint: "#7cf7b2",
        warning: "#f8c76b",
        danger: "#ff7a90"
      },
      boxShadow: {
        glow: "0 0 60px rgba(56, 232, 255, 0.16)"
      }
    }
  },
  plugins: []
};

export default config;
