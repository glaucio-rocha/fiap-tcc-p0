<script lang="ts">
	import { editorial } from '../config/editorial';
	import Foto from './Foto.svelte';
	import { seriePorId, sinopseSerie, temRoteiro } from '../auxiliar';
	import {
		concluidosNaSerie,
		destinoNaSerie,
		episodioLiberado,
		pendenteNaSerie,
		progresso,
		serieLiberada
	} from '../estado.svelte';

	let { id }: { id: string } = $props();

	const serie = $derived(seriePorId(id));
	const liberada = $derived(serie ? serieLiberada(serie.id) : false);
	const feitos = $derived(serie ? concluidosNaSerie(serie.id) : []);
	const { rotulos, textos, mensagens } = editorial;
	const pendente = $derived(serie ? pendenteNaSerie(serie.id) : null);
	const destino = $derived(serie ? destinoNaSerie(serie.id) : null);
	const rascunho = $derived(destino ? progresso().rascunho[destino] : null);

	function acao(episodioId: string): string {
		if (!temRoteiro(episodioId)) return rotulos.verFicha;
		if (progresso().rascunho[episodioId]) return rotulos.continuar;
		return feitos.includes(episodioId) ? rotulos.repetir : rotulos.iniciar;
	}

	const etiquetasEtapa: Record<string, string> = {
		Apresentacao: 'Apresentação',
		Cena: 'Cena',
		Resposta: 'Sua resposta',
		Devolutiva: 'Devolutiva',
		Fechamento: 'Fechamento'
	};
</script>

{#if !serie}
	<section class="largura" style="padding:48px 0">
		<h1>{textos.temaAusente}</h1>
		<a href="#/explorar">Voltar ao catálogo</a>
	</section>
{:else if !liberada}
	<section class="largura" style="padding:48px 0">
		<h1>{serie.titulo}</h1>
		<p class="legenda-suave">{textos.semAcesso} Veja o catálogo em <a href="#/explorar">Explorar</a>.</p>
	</section>
{:else}
	<section class="hero" style="min-height:34vh">
		<div class="hero-imagem">
			<Foto src={serie.capa} alt={mensagens.capa(serie.titulo)} />
		</div>
		<div class="hero-veladura"></div>
		<div class="hero-texto largura">
			<span class="selo">{serie.origem}</span>
			<h1>{serie.titulo}</h1>
			<p style="max-width:560px">{sinopseSerie(serie)}</p>
			<p class="legenda-suave">{mensagens.progresso(feitos.length, serie.episodios.length)} · ordem {serie.ordem}</p>
			<p>
				{#if destino}
					<a class="botao-solido" href="#/episodio/{destino}">
						{acao(destino)} · {serie.episodios.find((e) => e.id === destino)?.titulo}
					</a>
				{:else}
					<button class="botao-marfim" type="button" onclick={() => {
						document.getElementById('t-lista')?.focus();
					}}>{rotulos.lista}</button>
				{/if}
			</p>
			{#if rascunho}
				<p class="legenda-suave" style="margin:0">
					Você parou na etapa {etiquetasEtapa[rascunho.etapa] ?? rascunho.etapa} e pode continuar desse ponto.
				</p>
			{/if}
		</div>
	</section>

	<section class="largura" style="padding:30px 0 56px" aria-labelledby="t-lista">
		<h2 id="t-lista" tabindex="-1" class="secao-titulo">{rotulos.praticas}</h2>
		<ol style="list-style:none;padding:0;margin:16px 0 0">
			{#each serie.episodios as episodio, indice (episodio.id)}
				{@const podeAbrir = episodioLiberado(serie.id, episodio.id)}
				<li class="lista-linha" style="gap:18px">
					<span aria-hidden="true" style="font-size:22px;width:34px;text-align:center;color:var(--ambar)">{indice + 1}</span>
					<span class="miniatura"><Foto src={serie.capa} alt="" /></span>
					<div style="flex:1">
						<strong>{episodio.titulo}</strong>
						<p class="legenda-suave" style="margin:2px 0 0">{episodio.minutos} min · {feitos.includes(episodio.id) ? rotulos.concluida : !podeAbrir ? rotulos.bloqueada : temRoteiro(episodio.id) ? 'Disponível' : 'Prévia'}{#if serie.ordem === 'sequencial' && episodio.id === pendente} · {rotulos.proxima}{/if}</p>
					</div>
					{#if podeAbrir}
						<a class="botao-solido" href="#/episodio/{episodio.id}">
						{acao(episodio.id)}
						</a>
					{:else}
						<span class="chave legenda-suave" role="img" aria-label={rotulos.bloqueada}>🔒</span>
					{/if}
				</li>
			{/each}
		</ol>
	</section>
{/if}
