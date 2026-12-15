// ESLint flat config for the OCR frontend (Vue 3 + Vite).
// Baseline is lenient on purpose: the codebase predates the linter, so
// rules that would flood on existing components start as "off" or "warn".
// Tighten individual rules as the violations get cleaned up.
// CommonJS on purpose: package.json has no "type": "module".

const js = require('@eslint/js');
const pluginVue = require('eslint-plugin-vue');
const pluginVueA11y = require('eslint-plugin-vuejs-accessibility');
const globals = require('globals');

// Accessibility rules start as warnings for the same reason as the i18n
// baseline: the codebase predates the plugin. Only the four rule families with
// a large existing backlog are downgraded here; every other recommended rule
// is an error, and scripts/check-a11y-baseline.mjs fails CI when the four
// backlog counts grow.
const a11yBacklogRules = [
  'vuejs-accessibility/label-has-for',
  'vuejs-accessibility/form-control-has-label',
  'vuejs-accessibility/no-static-element-interactions',
  'vuejs-accessibility/click-events-have-key-events',
];
const a11yBaseline = Object.fromEntries(a11yBacklogRules.map((rule) => [rule, 'warn']));

module.exports = [
  {
    ignores: [
      'dist/**',
      'node_modules/**',
      'wiki/**',
      'binaries/**',
      'public/**',
    ],
  },

  js.configs.recommended,

  // vue/essential catches real errors (bad v-for keys, duplicate attrs,
  // unused components) without the stylistic churn of flat/recommended.
  ...pluginVue.configs['flat/essential'],

  // Accessibility template rules (clickable divs, missing labels, ARIA roles).
  ...pluginVueA11y.configs['flat/recommended'],
  {
    files: ['**/*.vue'],
    rules: a11yBaseline,
  },

  {
    files: ['**/*.js', '**/*.vue'],
    languageOptions: {
      ecmaVersion: 'latest',
      sourceType: 'module',
      globals: {
        ...globals.browser,
      },
    },
    rules: {
      // View components use single-word route names (Course.vue, Labs.vue).
      'vue/multi-word-component-names': 'off',
      // Legacy code keeps some vars around for readability; warn, do not fail.
      'no-unused-vars': ['warn', { args: 'none' }],
      'vue/no-unused-vars': 'warn',
      // console.* is used for operator-facing diagnostics in the SPA.
      'no-console': 'off',
      // Legacy code swallows errors with empty catch blocks in 16 places;
      // allow that pattern, still flag other empty blocks.
      'no-empty': ['error', { allowEmptyCatch: true }],
      // New raw HTML must go through utils/markdown.js (marked + DOMPurify).
      'vue/no-v-html': 'error',
      // Localization groundwork: flag new bare user-visible strings in Vue
      // templates. Existing strings are baselined; the CI gate fails only when
      // a file grows beyond its baseline. Move strings to the locale catalogue
      // as a file is touched.
      'vue/no-bare-strings-in-template': ['warn', {
        allowlist: ['&', '(', ')', ',', '.', ':', ';', '!', '?', '-', '—', '/', '+', '#', '%', '*', '=', '@', '|', '·', '×', '→', '…', '•'],
      }],
    },
  },

  // The only sanctioned raw-HTML sites: both sanitize with DOMPurify. Keep this
  // list exact (no globs); a new file must be reviewed and added explicitly.
  {
    files: [
      'src/components/ExerciseBrief.vue',
      'src/components/TicketPanel.vue',
      'src/views/TrackDetail.vue',
    ],
    rules: {
      'vue/no-v-html': 'off',
    },
  },

  // Build tooling runs in Node, not the browser. Vite pre-bundles its
  // config as ESM; this file itself is CommonJS.
  {
    files: ['vite.config.js'],
    languageOptions: {
      globals: {
        ...globals.node,
      },
    },
  },
  {
    files: ['eslint.config.js'],
    languageOptions: {
      sourceType: 'commonjs',
      globals: {
        ...globals.node,
      },
    },
  },
];
