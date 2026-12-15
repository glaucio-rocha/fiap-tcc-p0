<script lang="ts">
	import Foto from './Foto.svelte';
	import CartaoSerie from './CartaoSerie.svelte';
	import { episodioPorId, temRoteiro, recencia, sinopseSerie } from '../auxiliar';
	import {
		concluidosNaSerie,
		estado,
		navegar,
		pendenteNaSerie,
		seriesDisponiveis
	} from '../estado.svelte';
	import { roteiros, type Roteiro } from '../types';

	const fotoHero: Record<string, string> = { Marina: '/fotos/mentora.png', Rafael: '/fotos/gestor.png' };

	const categorias = ['Atendimento', 'Liderança', 'Comunicação'];

	function ordenaPorRecencia(ids: string[]): string[] {
		const mapa = recencia[estado.perfil] ?? {};
		return [...ids].sort((x, y) => (mapa[x] ?? 99) - (mapa[y] ?? 99));
	}

	const disponiveis = $derived(seriesDisponiveis());

	const destaque = $derived(idDestaqueDoPerfil());

	function idDestaqueDoPerfil(): string {
		const mapa: Record<string, string> = { Marina: 'a3', Rafael: 'l2' };
		const id = mapa[estado.perfil];
		if (id) {
			const alvo = episodioPorId(id);
			if (alvo && disponiveis.some((s) => s.id === alvo.serie.id)) return id;
		}
		for (const serie of disponiveis) {
			const pendente = pendenteNaSerie(serie.id);
			if (pendente && temRoteiro(pendente)) return pendente;
		}
		for (const serie of disponiveis) {
			const pendente = pendenteNaSerie(serie.id);
			if (pendente) return pendente;
		}
		return '';
	}

	const emAndamento = $derived.by(() => {
		const comProgresso = disponiveis.filter((s) => concluidosNaSerie(s.id).length > 0);
		const ordenadas = ordenaPorRecencia(comProgresso.map((s) => s.id)).map(
			(id) => disponiveis.find((s) => s.id === id)!
		);
		const resto = disponiveis.filter((s) => !ordenadas.includes(s));
		return [...ordenadas, ...resto].slice(0, 4);
	});

	function explorarCategoria(categoria: string): void {
		estado.busca = categoria;
		estado.menuAberto = false;
		navegar('/explorar');
	}

	const destaqueInfo = $derived.by(() => {
		const id = destaque;
		if (!id) return null;
		const alvo = episodioPorId(id);
		if (!alvo) return null;
		const roteiro: Roteiro | undefined = roteiros[id];
		const indice = alvo.serie.episodios.findIndex((e) => e.id === id) + 1;
		return { ...alvo, roteiro, indice };
	});
</script>

{#if destaqueInfo}
	<section class="hero" aria-label="Sugestão da mentora">
		<div class="hero-imagem">
			<Foto src={fotoHero[estado.perfil]} alt="Fotografia da mentora" />
		</div>
		<div class="hero-veladura"></div>
		<div class="hero-texto largura">
			<span class="selo">Sugestão da mentora</span>
			<h1>{destaqueInfo.episodio.titulo}</h1>
			{#if destaqueInfo.roteiro}
				<p style="max-width:560px">{destaqueInfo.roteiro.intro}</p>
			{:else}
				<p style="max-width:560px" class="legenda-suave">{sinopseSerie(destaqueInfo.serie)}</p>
			{/if}
			<p class="legenda-suave">
				Série {destaqueInfo.serie.titulo} · Episódio {destaqueInfo.indice} · {destaqueInfo.episodio.minutos} min
			</p>
			<p style="display:flex;gap:12px;flex-wrap:wrap">
				<a class="botao-solido" href="#/episodio/{destaqueInfo.episodio.id}"><svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><path fill="currentColor" d="M3 1L19 10L3 19Z"/></svg>Começar episódio</a>
				<a class="botao-marfim" href="#/serie/{destaqueInfo.serie.id}">Ver série</a>
			</p>
		</div>
	</section>
{:else}
	<section class="largura" style="padding:48px 0">
		<h1>Nenhuma série disponível no momento</h1>
		<p class="legenda-suave">Quando a administração liberar conteúdos para o seu grupo, eles aparecem aqui.</p>
	</section>
{/if}

{#if emAndamento.length > 0}
	<section class="largura" style="padding:40px 0 8px" aria-labelledby="t-jornada">
		<h2 id="t-jornada" class="secao-titulo">Continue sua jornada</h2>
		<div class="grade" style="margin-top:18px">
			{#each emAndamento as serie (serie.id)}
				<CartaoSerie {serie} />
			{/each}
		</div>
	</section>
{/if}

<section class="largura" style="padding:32px 0 56px" aria-labelledby="t-temas">
	<h2 id="t-temas" class="secao-titulo">Explore outros temas</h2>
	<div class="filtros" role="group" aria-label="Categorias">
		{#each categorias as categoria (categoria)}
			<button type="button" class="filtro" onclick={() => explorarCategoria(categoria)}>
				Explorar {categoria}
			</button>
		{/each}
	</div>
</section>