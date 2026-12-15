import adapter from '@sveltejs/adapter-static';

/** @type {import('@sveltejs/kit').Config} */
const config = {
	kit: {
        paths: { base: process.env.BASE_PATH || '', relative: false },
		adapter: adapter({ fallback: 'index.html' })
	}
};

export default config;
