import html from "eslint-plugin-html";
import js from "@eslint/js";

export default [
  js.configs.recommended,
  {
    files: ["**/*.html"],
    plugins: { html },
    languageOptions: {
      ecmaVersion: "latest",
      sourceType: "script",
      globals: {
        window: "readonly",
        document: "readonly",
        localStorage: "readonly",
        crypto: "readonly",
        Intl: "readonly",
        console: "readonly",
        DOMException: "readonly"
      }
    },
    rules: {
      "no-unused-vars": "warn"
    }
  }
];
