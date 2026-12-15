<script lang="ts">
	import { base } from '$app/paths';
	import { onMount } from 'svelte';
	import type { VideoEtapa } from '../types';
	import Foto from './Foto.svelte';

	let { midia, poster }: { midia: VideoEtapa; poster: { src: string; alt: string } } = $props();
	let video = $state<HTMLVideoElement>();
	let ativo = false;
	let pedido = 0;
	let tocando = $state(false);
	let terminou = $state(false);
	let semSom = $state(false);
	let indisponivel = $state(false);

	function falhar(causa: unknown): void {
		if (!ativo || indisponivel || !video) return;
		console.warn('Entrevozes: vídeo indisponível.', midia.src, causa);
		video.pause();
		indisponivel = true;
	}

	async function reproduzir(reiniciar = false): Promise<void> {
		if (!video) return;
		const atual = ++pedido;
		try {
			if (reiniciar && video.readyState > 0) video.currentTime = 0;
			await video.play();
		} catch (erro) {
			if (!ativo || atual !== pedido) return;
			if (erro instanceof DOMException && (erro.name === 'NotAllowedError' || erro.name === 'AbortError')) {
				tocando = false;
				return;
			}
			falhar(erro);
		}
	}

	export function repetir(): boolean {
		if (indisponivel) return false;
		void reproduzir(true);
		return true;
	}

	function alternarReproducao(): void {
		if (!video) return;
		if (tocando) {
			pedido += 1;
			video.pause();
		} else {
			void reproduzir(terminou);
		}
	}

	onMount(() => {
		const elemento = video;
		if (!elemento) return;
		ativo = true;
		// Na navegação por hash, o clique anterior pode liberar o play com áudio.
		void reproduzir();
		return () => {
			ativo = false;
			elemento.pause();
			elemento.removeAttribute('src');
			elemento.load();
		};
	});
</script>

{#if indisponivel}
	<Foto {...poster} />
	<div class="foto-legenda">{midia.transcricao}</div>
{:else}
	<div class="player">
		<video
			bind:this={video}
			src={base + midia.src}
			poster={base + poster.src}
			preload="auto"
			playsinline
			aria-label="Vídeo da mentora"
			aria-describedby="transcricao-mentora"
			onplaying={() => { tocando = true; terminou = false; }}
			onpause={() => (tocando = false)}
			onended={() => { tocando = false; terminou = true; }}
			onvolumechange={() => (semSom = video?.muted ?? false)}
			onerror={() => falhar(video?.error?.message || video?.error?.code)}
		>
			<track kind="captions" src={base + midia.legendas} srclang="pt-BR" label="Português (Brasil)" default />
		</video>
		<p id="transcricao-mentora" class="transcricao">{midia.transcricao}</p>
		<button type="button" class="reproducao" class:rodape={tocando || terminou} onclick={alternarReproducao}>
			{tocando ? 'Pausar vídeo' : terminou ? 'Repetir vídeo' : 'Reproduzir vídeo'}
		</button>
		<button type="button" class="som" onclick={() => { if (video) video.muted = !video.muted; }}>
			{semSom ? 'Ativar áudio' : 'Desativar áudio'}
		</button>
	</div>
{/if}

<style>
	.player {
		position: absolute;
		inset: 0;
		background: #000;
	}
	video {
		width: 100%;
		height: 100%;
		display: block;
		object-fit: contain;
		object-position: center;
	}
	.player button {
		position: absolute;
		background: rgba(16, 15, 14, 0.86);
		border-color: var(--borda-forte);
		padding: 0.55rem 0.9rem;
		font-size: 0.875rem;
	}
	.reproducao {
		top: 50%;
		left: 50%;
		transform: translate(-50%, -50%);
	}
	.reproducao.rodape {
		inset: auto auto 12px 12px;
		transform: none;
	}
	.som { bottom: 12px; right: 12px; }
	.transcricao {
		position: absolute;
		width: 1px;
		height: 1px;
		clip-path: inset(50%);
		overflow: hidden;
		white-space: nowrap;
	}
</style>
