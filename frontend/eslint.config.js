import js from '@eslint/js';
import tseslint from 'typescript-eslint';
import svelte from 'eslint-plugin-svelte';
import prettier from 'eslint-config-prettier';
import eslintPluginImport from 'eslint-plugin-import';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

const typescriptConfigs = tseslint.configs.recommendedTypeChecked.map((config) => ({
	...config,
	languageOptions: {
		...config.languageOptions,
		parserOptions: {
			...config.languageOptions?.parserOptions,
			project: path.join(__dirname, 'tsconfig.json'),
			tsconfigRootDir: __dirname,
			extraFileExtensions: ['.svelte']
		}
	}
}));

export default [
	{
		ignores: ['node_modules', '.svelte-kit', 'build', 'dist']
	},
	...svelte.configs['flat/recommended'],
	...typescriptConfigs,
	js.configs.recommended,
	{
		plugins: {
			import: eslintPluginImport
		},
		rules: {
			'import/order': [
				'warn',
				{
					'newlines-between': 'always',
					alphabetize: { order: 'asc', caseInsensitive: true }
				}
			]
		}
	},
	prettier
];
