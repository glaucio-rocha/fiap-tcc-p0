<script lang="ts">
	import CartaoSerie from './CartaoSerie.svelte';
	import { categoriaSerie } from '../auxiliar';
	import { estado, seriesDisponiveis } from '../estado.svelte';

	const categorias = ['Atendimento', 'Liderança', 'Comunicação'];
	let categoriaAtiva = $state<string | null>(null);

	const termo = $derived(
		normalizar(estado.busca.trim())
	);

	function normalizar(texto: string): string {
		return texto
			.normalize('NFD')
			.replace(/[\u0300-\u036f]/g, '')
			.toLowerCase();
	}

	const filtradas = $derived(
		seriesDisponiveis().filter((s) => {
			if (categoriaAtiva && categoriaSerie(s) !== categoriaAtiva) return false;
			if (termo && !normalizar(s.titulo).includes(termo) && !normalizar(categoriaSerie(s)).includes(termo)) {
				return false;
			}
			return true;
		})
	);

	function alternar(categoria: string) {
		categoriaAtiva = categoriaAtiva === categoria ? null : categoria;
	}
</script>

<section class="largura" style="padding:36px 0 56px">
	<h1 class="secao-titulo">Explorar séries</h1>
	<p class="legenda-suave">Catálogo liberado para o seu grupo, filtrável por título e categoria.</p>

	<div class="filtros" role="group" aria-label="Filtrar por categoria">
		{#each categorias as categoria (categoria)}
			<button type="button" class="filtro" aria-pressed={categoriaAtiva === categoria} onclick={() => alternar(categoria)}>
				{categoria}
			</button>
		{/each}
	</div>

	{#if filtradas.length === 0}
		<div class="caixa" style="padding:36px">
			<h2>Nenhuma série corresponde</h2>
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
