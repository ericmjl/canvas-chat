import { defineConfig } from 'eslint/config';
import jsdoc from 'eslint-plugin-jsdoc';
import globals from 'globals';

/**
 * Flat ESLint config migrated from `.eslintrc.json` for ESLint 10.
 * Rule names, severities, and options are unchanged.
 * Imports resolve from the project node_modules (npm ci / npm install).
 */
export default defineConfig([
    {
        plugins: {
            jsdoc,
        },
        languageOptions: {
            ecmaVersion: 2022,
            sourceType: 'module',
            globals: {
                ...globals.browser,
                ...globals.es2022,
                marked: 'readonly',
                katex: 'readonly',
                markedKatex: 'readonly',
                Y: 'readonly',
                IndexeddbPersistence: 'readonly',
                WebrtcProvider: 'readonly',
                pyodideRunner: 'readonly',
            },
        },
        rules: {
            'no-undef': 'error',
            'no-unused-vars': ['warn', { argsIgnorePattern: '^_', varsIgnorePattern: '^_' }],
            'no-dupe-keys': 'error',
            'no-duplicate-case': 'error',
            'no-empty': 'warn',
            'no-unreachable': 'error',
            eqeqeq: ['warn', 'smart'],
            'no-var': 'warn',
            'jsdoc/require-jsdoc': [
                'warn',
                {
                    require: {
                        FunctionDeclaration: true,
                        MethodDefinition: true,
                        ClassDeclaration: true,
                    },
                },
            ],
            'jsdoc/check-param-names': 'error',
            'jsdoc/require-param': 'warn',
            'jsdoc/require-returns': 'warn',
        },
    },
]);
