<script lang="ts">
    import { base } from "$app/paths";
	let { src, alt }: { src?: string; alt: string } = $props();

	let falhou = $state(false);

	$effect(() => {
		const _ = src;
		falhou = false;
	});
</script>

{#if !src || falhou}
	<div class="sem-imagem" role="img" aria-label={alt}>
		<span>Fotografia indisponível no protótipo</span>
	</div>
{:else}
	<img src={base + src} {alt} loading="lazy" onerror={() => (falhou = true)} />
{/if}
