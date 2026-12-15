<script lang="ts">
	import { editorial } from '../config/editorial';
	import { normalizar } from '../motor';
	import CartaoSerie from './CartaoSerie.svelte';
	import { categoriaSerie } from '../auxiliar';
	import { estado, seriesDisponiveis } from '../estado.svelte';

	const { rotulos, textos } = editorial;
	const disponiveis = $derived(seriesDisponiveis());
	const categorias = $derived([...new Set(disponiveis.map(categoriaSerie))]);
	const categoriaAtiva = $derived(estado.categoria && categorias.includes(estado.categoria) ? estado.categoria : null);
	const termo = $derived(normalizar(estado.busca));
	const filtradas = $derived(disponiveis.filter((serie) => {
		const categoria = categoriaSerie(serie);
		return (!categoriaAtiva || categoria === categoriaAtiva)
			&& (normalizar(serie.titulo).includes(termo) || normalizar(categoria).includes(termo));
	}));

	function limpar() {
		estado.categoria = null;
		estado.busca = '';
	}

	function alternar(categoria: string) {
		estado.categoria = categoriaAtiva === categoria ? null : categoria;
		estado.busca = '';
	}
</script>

<section class="largura" style="padding:36px 0 56px">
	<h1 class="secao-titulo">{rotulos.explorar}</h1>
	<p class="legenda-suave">Catálogo liberado para o seu grupo, filtrável por título e categoria.</p>

	<div class="filtros" role="group" aria-label="Filtrar por categoria">
		{#each categorias as categoria (categoria)}
			<button type="button" class="filtro" aria-pressed={categoriaAtiva === categoria} onclick={() => alternar(categoria)}>
				{categoria}
			</button>
		{/each}
		{#if categoriaAtiva || estado.busca}
			<button type="button" onclick={limpar}>Limpar filtros e pesquisa</button>
		{/if}
	</div>

	{#if filtradas.length === 0}
		<div class="caixa" style="padding:36px">
			<h2>{textos.semResultados}</h2>
			<p class="legenda-suave">Ajuste o termo buscado ou escolha outra categoria.</p>
		</div>
	{:else}
		<div class="grade">
			{#each filtradas as serie (serie.id)}
				<CartaoSerie {serie} />
			{/each}
		</div>
	{/if}
</section>
