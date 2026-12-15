<script lang="ts">
	import Foto from './Foto.svelte';
	import { concluidosNaSerie } from '../estado.svelte';
	import { categoriaSerie, sinopseSerie } from '../auxiliar';
	import type { Serie } from '../types';

	let { serie }: { serie: Serie } = $props();

	const feitos = $derived(concluidosNaSerie(serie.id));
	const total = $derived(serie.episodios.length);
	const percentual = $derived(total === 0 ? 0 : Math.round((feitos.length / total) * 100));
</script>

<a class="capa" href="#/serie/{serie.id}" aria-label="Série {serie.titulo}, {feitos.length} de {total} episódios">
	<div class="capa-imagem">
		<Foto src={serie.capa} alt="Capa da série {serie.titulo}" />
	<div class="barra-progresso" role="img" aria-label="{percentual}% concluído">
			<span style="width:{percentual}%"></span>
		</div>
		</div><div class="capa-corpo"><strong>{serie.titulo}</strong><span class="legenda-suave">{feitos.length} de {total} episódios</span>
	</div>
</a>
