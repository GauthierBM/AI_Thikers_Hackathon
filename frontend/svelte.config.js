import adapter from '@sveltejs/adapter-auto';
import preprocess from 'svelte-preprocess';

/** @type {import('@sveltejs/kit').Config} */
const config = {
	kit: {
		adapter: adapter()
	},
	preprocess: [
		preprocess({
			scss: {
				// Sass options here
			},
			postcss: true, // Let PostCSS find its config automatically
			pug: {
				// Pug options here
			}
		})
	]
};

export default config;
