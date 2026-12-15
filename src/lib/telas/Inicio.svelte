<script lang="ts">
	import Foto from './Foto.svelte';
	import CartaoSerie from './CartaoSerie.svelte';
	import { categoriaSerie, sinopseSerie } from '../auxiliar';
	import { fotosMentora } from '../config/fotografias';
	import { editorial } from '../config/editorial';
	import {
		concluidosNaSerie, estado, navegar, progresso,
		roteirosLiberados, seriesDisponiveis, seriesEmAndamento
	} from '../estado.svelte';
	import { roteiros } from '../types';

	const { rotulos, textos, mensagens } = editorial;
	const disponiveis = $derived(seriesDisponiveis());
	const categorias = $derived([...new Set(disponiveis.map(categoriaSerie))]);
	const emAndamento = $derived(seriesEmAndamento().slice(0, 4));
	const recomendacoes: Record<string, string> = { Marina: 'a3', Rafael: 'l2' };

	const destaqueInfo = $derived.by(() => {
		const opcoes = disponiveis.flatMap((serie) => roteirosLiberados(serie.id).map((episodio) => ({
			serie, episodio,
			salva: !!progresso().rascunho[episodio.id],
			concluida: concluidosNaSerie(serie.id).includes(episodio.id)
		})));
		const pendentes = opcoes.filter((opcao) => !opcao.concluida);
		const elegiveis = pendentes.length ? pendentes : opcoes;
		const destaque = opcoes.find((opcao) => opcao.salva)
			?? elegiveis.find((opcao) => opcao.episodio.id === recomendacoes[estado.perfil])
			?? elegiveis[0];
		if (destaque) {
			const { serie, episodio, salva, concluida } = destaque;
			return {
				serie, episodio, roteiro: roteiros[episodio.id],
				indice: serie.episodios.indexOf(episodio) + 1,
				foto: fotosMentora.Apresentacao.src, alt: fotosMentora.Apresentacao.alt,
				acao: salva ? rotulos.continuar : concluida ? rotulos.repetir : rotulos.iniciar
			};
		}
		const serie = disponiveis[0];
		return serie ? { serie, foto: serie.capa, alt: mensagens.capa(serie.titulo) } : null;
	});

	function explorarCategoria(categoria: string): void {
		estado.busca = '';
		estado.categoria = categoria;
		navegar('/explorar');
	}
</script>

{#if destaqueInfo}
	<section class="hero" aria-label="Sugestão da mentora">
		<div class="hero-imagem">
			<Foto src={destaqueInfo.foto} alt={destaqueInfo.alt} />
		</div>
		<div class="hero-veladura"></div>
		<div class="hero-texto largura">
			<span class="selo">Sugestão da mentora</span>
			<h1>{destaqueInfo.episodio?.titulo ?? destaqueInfo.serie.titulo}</h1>
			{#if destaqueInfo.roteiro}
				<p style="max-width:560px">{destaqueInfo.roteiro.intro}</p>
			{:else}
				<p style="max-width:560px" class="legenda-suave">{sinopseSerie(destaqueInfo.serie)}</p>
			{/if}
			<p class="legenda-suave">
				{mensagens.tema(destaqueInfo.serie.titulo)}
				{#if destaqueInfo.episodio} · {mensagens.posicao(destaqueInfo.indice, destaqueInfo.serie.episodios.length)} · {destaqueInfo.episodio.minutos} min{/if}
			</p>
			<p style="display:flex;gap:12px;flex-wrap:wrap">
				{#if destaqueInfo.episodio}
					<a class="botao-solido" href="#/episodio/{destaqueInfo.episodio.id}">
						<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><path fill="currentColor" d="M3 1L19 10L3 19Z"/></svg>{destaqueInfo.acao}
					</a>
				{/if}
				<a class={destaqueInfo.episodio ? 'botao-marfim' : 'botao-solido'} href="#/serie/{destaqueInfo.serie.id}">{rotulos.conhecer}</a>
			</p>
		</div>
	</section>
{:else}
	<section class="largura" style="padding:48px 0">
		<h1>{textos.semTemas}</h1>
		<p class="legenda-suave">Os conteúdos liberados para o seu grupo aparecem aqui.</p>
	</section>
{/if}

{#if emAndamento.length > 0}
	<section class="largura" style="padding:40px 0 8px" aria-labelledby="t-jornada">
		<h2 id="t-jornada" class="secao-titulo">{rotulos.continuidades}</h2>
		<div class="grade" style="margin-top:18px">
			{#each emAndamento as serie (serie.id)}
				<CartaoSerie {serie} />
			{/each}
		</div>
	</section>
{/if}

{#if categorias.length > 0}
<section class="largura" style="padding:32px 0 56px" aria-labelledby="t-temas">
	<h2 id="t-temas" class="secao-titulo">{rotulos.outros}</h2>
	<div class="filtros" role="group" aria-label="Categorias">
		{#each categorias as categoria (categoria)}
			<button type="button" class="filtro" onclick={() => explorarCategoria(categoria)}>
				Explorar {categoria}
			</button>
		{/each}
	</div>
</section>
{/if}
