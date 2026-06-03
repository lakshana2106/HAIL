import type { Config } from 'tailwindcss';

const config: Config = {
  content: ['./app/**/*.{ts,tsx}', './components/**/*.{ts,tsx}', './lib/**/*.{ts,tsx}'],
  darkMode: ['class', '[data-theme="dark"]'],
  theme: {
    extend: {
      colors: {
        bg: 'var(--bg)',
        surface: 'var(--surface)',
        page: 'var(--page)',
        border: 'var(--border)',
        text: {
          primary: 'var(--text-primary)',
          secondary: 'var(--text-secondary)',
          muted: 'var(--text-muted)',
        },
        info: { DEFAULT: 'var(--info)', fill: 'var(--info-fill)' },
        success: { DEFAULT: 'var(--success)', fill: 'var(--success-fill)' },
        warning: { DEFAULT: 'var(--warning)', fill: 'var(--warning-fill)' },
        danger: { DEFAULT: 'var(--danger)', fill: 'var(--danger-fill)' },
        brand: { DEFAULT: 'var(--brand)', fill: 'var(--brand-fill)' },
      },
      fontFamily: {
        sans: ['var(--font-inter)', 'sans-serif'],
      },
      boxShadow: {
        focus: '0 0 0 3px rgba(55,138,221,0.2)',
      },
      borderRadius: {
        sm: '6px',
        md: '8px',
        lg: '12px',
        xl: '16px',
        full: '999px',
      },
      spacing: {
        '1': '4px',
        '2': '8px',
        '3': '12px',
        '4': '16px',
        '5': '20px',
        '6': '24px',
        '8': '32px',
      }
    },
  },
  plugins: [],
};

export default config;
