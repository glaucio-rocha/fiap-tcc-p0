<script lang="ts">
	import { rota } from '../lib/rota.svelte';
	import { estado } from '../lib/estado.svelte';
	import Inicio from '../lib/telas/Inicio.svelte';
	import Explorar from '../lib/telas/Explorar.svelte';
	import Serie from '../lib/telas/Serie.svelte';
	import Episodio from '../lib/telas/Episodio.svelte';
	import Jornada from '../lib/telas/Jornada.svelte';
	import Administracao from '../lib/telas/Administracao.svelte';

	const primeiro = $derived(rota.segmentos[0]);
	const segundo = $derived(rota.segmentos[1]);
	const adminForcado = $derived(
		estado.perfil === 'Patrícia' && primeiro !== 'administracao'
	);
	const tela = $derived(adminForcado ? 'administracao' : primeiro ?? 'inicio');
</script>

{#if tela === 'inicio'}
	<Inicio />
{:else if tela === 'explorar'}
	<Explorar />
{:else if tela === 'serie' && segundo}
	<Serie id={segundo} />
{:else if tela === 'episodio' && segundo}
	<Episodio id={segundo} />
{:else if tela === 'jornada'}
	<Jornada />
{:else if tela === 'administracao'}
	<Administracao />
{:else}
	<section class="largura" style="padding: 60px 0">
		<h1>Página não encontrada</h1>
		<p class="legenda-suave">O endereço “{rota.caminho}” não corresponde a uma tela deste protótipo.</p>
		<a class="botao-solido" style="display:inline-block;padding:10px 18px;border-radius:10px" href="#/inicio">Voltar ao início</a>
	</section>
{/if}
